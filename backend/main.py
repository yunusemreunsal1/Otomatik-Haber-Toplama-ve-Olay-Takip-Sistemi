import json
import os
import re
import threading
import time
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from isleyici import KATEGORILER, kucult
from rapor import rapor_olustur
from sehirler import SEHIRLER
from toplayici import KAYNAKLAR, bilgileri_guncelle, haberleri_topla
from veritabani import baglan, tablo_olustur

FRONTEND = os.path.join(os.path.dirname(__file__), "..", "frontend")
ALANLAR = ["baslik", "link", "kaynak", "tarih", "kategori", "sehir"]
TARIH = re.compile(r"\d{4}-\d{2}-\d{2}")
SAYFA_BOYUTU = 50
TOPLAMA_ARALIGI = 15  # dakika
son_toplama = None


# Haber listesi ve harita aynı filtreleri kullanır, WHERE kısmı burada hazırlanır
def filtre_kosullari(filtre):
    kosul = " WHERE 1=1"
    degerler = []
    for alan in ["kategori", "sehir", "kaynak"]:
        if filtre.get(alan):
            kosul += f" AND {alan} = ?"
            degerler.append(filtre[alan])
    if filtre.get("baslangic"):
        kosul += " AND tarih >= ?"
        degerler.append(filtre["baslangic"])
    if filtre.get("bitis"):
        kosul += " AND tarih <= ?"
        degerler.append(filtre["bitis"] + " 23:59")
    if filtre.get("ara"):
        # Büyük/küçük harf farkı olmasın diye iki taraf da Türkçe kurala göre küçültülür
        kosul += " AND instr(kucult(baslik), ?) > 0"
        degerler.append(kucult(filtre["ara"].strip()))
    return kosul, degerler


# Sayfa numarası yanlış gelirse (harf, eksi sayı) 1. sayfa gösterilir
def sayfa_numarasi(filtre):
    try:
        return max(1, int(filtre.get("sayfa", 1)))
    except ValueError:
        return 1


def haberleri_getir(filtre):
    kosul, degerler = filtre_kosullari(filtre)
    sorgu = "SELECT baslik, link, kaynak, tarih, kategori, sehir FROM haberler" + kosul
    sorgu += " ORDER BY tarih DESC LIMIT ? OFFSET ?"
    atla = (sayfa_numarasi(filtre) - 1) * SAYFA_BOYUTU

    with baglan() as db:
        db.create_function("kucult", 1, kucult)
        satirlar = db.execute(sorgu, degerler + [SAYFA_BOYUTU, atla]).fetchall()
    return [dict(zip(ALANLAR, satir)) for satir in satirlar]


# Filtreye uyan toplam haber sayısı (sayfalamadan bağımsız)
def haber_sayisi(filtre):
    kosul, degerler = filtre_kosullari(filtre)
    with baglan() as db:
        db.create_function("kucult", 1, kucult)
        return db.execute("SELECT COUNT(*) FROM haberler" + kosul, degerler).fetchone()[0]


# "istanbul" -> "İstanbul", "ığdır" -> "Iğdır"
def buyuk_harfle(kelime):
    ilk = {"i": "İ", "ı": "I"}.get(kelime[0], kelime[0].upper())
    return ilk + kelime[1:]


# Sayfadaki açılır menüler bu listelerle doldurulur
def liste_verisi(degerler):
    return [{"deger": deger, "ad": buyuk_harfle(deger)} for deger in degerler]


# Haritada gösterilecek şehirler ve her şehirdeki haber sayısı (filtrelere göre)
def harita_verisi(filtre):
    kosul, degerler = filtre_kosullari(filtre)
    sorgu = "SELECT sehir, COUNT(*) FROM haberler" + kosul + " AND sehir IS NOT NULL GROUP BY sehir"
    with baglan() as db:
        db.create_function("kucult", 1, kucult)
        satirlar = db.execute(sorgu, degerler).fetchall()
    sonuc = []
    for sehir, sayi in satirlar:
        enlem, boylam = SEHIRLER[sehir]
        sonuc.append({"sehir": sehir, "sayi": sayi, "enlem": enlem, "boylam": boylam})
    return sonuc


def say(db, sutun):
    satirlar = db.execute(
        f"SELECT {sutun}, COUNT(*) FROM haberler GROUP BY {sutun} ORDER BY COUNT(*) DESC"
    ).fetchall()
    return {deger: sayi for deger, sayi in satirlar if deger}


# Kategori, kaynak ve şehir dağılımı ile son 14 günün haber sayıları
def istatistik_verisi():
    with baglan() as db:
        toplam = db.execute("SELECT COUNT(*) FROM haberler").fetchone()[0]
        gunler = db.execute(
            """SELECT substr(tarih, 1, 10) AS gun, COUNT(*) FROM haberler
               WHERE tarih != '' GROUP BY gun ORDER BY gun DESC LIMIT 14"""
        ).fetchall()
        return {
            "toplam": toplam,
            "kategoriler": say(db, "kategori"),
            "kaynaklar": say(db, "kaynak"),
            "sehirler": say(db, "sehir"),
            "gunler": dict(reversed(gunler)),
        }


class Sunucu(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND, **kwargs)

    # Tarayıcı eski js/css dosyalarını önbellekten kullanmasın, her seferinde kontrol etsin
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        adres = urlparse(self.path)
        filtre = {anahtar: deger[0] for anahtar, deger in parse_qs(adres.query).items()}
        if adres.path == "/api/haberler":
            # Liste aynı kalsın diye toplam sayı ayrı bir başlıkta gönderilir
            self.json_gonder(haberleri_getir(filtre), {"X-Toplam": str(haber_sayisi(filtre))})
        elif adres.path == "/api/sehirler":
            self.json_gonder(liste_verisi(SEHIRLER))
        elif adres.path == "/api/kaynaklar":
            self.json_gonder(liste_verisi(KAYNAKLAR))
        elif adres.path == "/api/kategoriler":
            self.json_gonder(liste_verisi(list(KATEGORILER) + ["genel"]))
        elif adres.path == "/api/harita":
            self.json_gonder(harita_verisi(filtre))
        elif adres.path == "/api/durum":
            self.json_gonder(durum_verisi())
        elif adres.path == "/api/istatistik":
            self.json_gonder(istatistik_verisi())
        elif adres.path == "/api/rapor":
            baslangic = filtre.get("baslangic") or "2000-01-01"
            bitis = filtre.get("bitis") or "2100-01-01"
            if not (TARIH.fullmatch(baslangic) and TARIH.fullmatch(bitis)):
                # Durum satırında Türkçe karakter olamaz, açıklama sayfanın içinde
                self.send_error(400, "Gecersiz tarih", "Tarih YYYY-AA-GG biçiminde olmalı")
                return
            self.csv_gonder(rapor_olustur(baslangic, bitis), f"rapor_{baslangic}_{bitis}.csv")
        else:
            super().do_GET()

    def csv_gonder(self, metin, dosya_adi):
        govde = metin.encode("utf-8-sig")
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{dosya_adi}"')
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def json_gonder(self, veri, ek_basliklar={}):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        for ad, deger in ek_basliklar.items():
            self.send_header(ad, deger)
        self.end_headers()
        self.wfile.write(govde)


# Sunucu açıkken haberleri belirli aralıklarla yeniden toplar
def otomatik_topla():
    global son_toplama
    while True:
        try:
            haberleri_topla()
            son_toplama = datetime.now().strftime("%Y-%m-%d %H:%M")
        except Exception as hata:
            print("Toplama hatası:", hata)
        time.sleep(TOPLAMA_ARALIGI * 60)


# Sayfada "son güncelleme" bilgisini göstermek için
def durum_verisi():
    with baglan() as db:
        toplam = db.execute("SELECT COUNT(*) FROM haberler").fetchone()[0]
    return {
        "son_toplama": son_toplama,
        "toplama_araligi": TOPLAMA_ARALIGI,
        "kaynak_sayisi": len(KAYNAKLAR),
        "toplam_haber": toplam,
    }


if __name__ == "__main__":
    tablo_olustur()
    bilgileri_guncelle()
    threading.Thread(target=otomatik_topla, daemon=True).start()
    print("Sunucu çalışıyor: http://localhost:8000")
    ThreadingHTTPServer(("localhost", 8000), Sunucu).serve_forever()
