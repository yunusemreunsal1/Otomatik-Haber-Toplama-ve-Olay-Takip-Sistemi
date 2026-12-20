import json
import os
import re
import threading
import time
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


def haberleri_getir(filtre):
    kosul, degerler = filtre_kosullari(filtre)
    sorgu = "SELECT baslik, link, kaynak, tarih, kategori, sehir FROM haberler" + kosul
    sorgu += " ORDER BY tarih DESC LIMIT 200"

    with baglan() as db:
        db.create_function("kucult", 1, kucult)
        satirlar = db.execute(sorgu, degerler).fetchall()
    return [dict(zip(ALANLAR, satir)) for satir in satirlar]


# "istanbul" -> "İstanbul", "ığdır" -> "Iğdır"
def buyuk_harfle(kelime):
    ilk = {"i": "İ", "ı": "I"}.get(kelime[0], kelime[0].upper())
    return ilk + kelime[1:]


# Sayfadaki açılır menüler bu listelerle doldurulur
def liste_verisi(degerler):
    return [{"deger": deger, "ad": buyuk_harfle(deger)} for deger in degerler]


# Haritada gösterilecek şehirler ve her şehirdeki haber sayısı
def harita_verisi():
    with baglan() as db:
        satirlar = db.execute(
            "SELECT sehir, COUNT(*) FROM haberler WHERE sehir IS NOT NULL GROUP BY sehir"
        ).fetchall()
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

    def do_GET(self):
        adres = urlparse(self.path)
        filtre = {anahtar: deger[0] for anahtar, deger in parse_qs(adres.query).items()}
        if adres.path == "/api/haberler":
            self.json_gonder(haberleri_getir(filtre))
        elif adres.path == "/api/sehirler":
            self.json_gonder(liste_verisi(SEHIRLER))
        elif adres.path == "/api/kaynaklar":
            self.json_gonder(liste_verisi(KAYNAKLAR))
        elif adres.path == "/api/kategoriler":
            self.json_gonder(liste_verisi(list(KATEGORILER) + ["genel"]))
        elif adres.path == "/api/harita":
            self.json_gonder(harita_verisi())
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

    def json_gonder(self, veri):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)


# Sunucu açıkken haberleri 15 dakikada bir yeniden toplar
def otomatik_topla():
    while True:
        try:
            haberleri_topla()
        except Exception as hata:
            print("Toplama hatası:", hata)
        time.sleep(15 * 60)


if __name__ == "__main__":
    tablo_olustur()
    bilgileri_guncelle()
    threading.Thread(target=otomatik_topla, daemon=True).start()
    print("Sunucu çalışıyor: http://localhost:8000")
    ThreadingHTTPServer(("localhost", 8000), Sunucu).serve_forever()
