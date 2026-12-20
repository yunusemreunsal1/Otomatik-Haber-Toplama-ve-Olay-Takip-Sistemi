import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen

from isleyici import benzer_var_mi, kategori_bul, sehir_bul
from veritabani import baglan, haber_kaydet, son_basliklar, tablo_olustur

# Haberlerin çekileceği RSS kaynakları
KAYNAKLAR = {
    "NTV": "https://www.ntv.com.tr/gundem.rss",
    "Hürriyet": "https://www.hurriyet.com.tr/rss/anasayfa",
    "CNN Türk": "https://www.cnnturk.com/feed/rss/all/news",
    "TRT Haber": "https://www.trthaber.com/manset_articles.rss",
    "Sözcü": "https://www.sozcu.com.tr/feeds-rss-category-gundem",
    "Habertürk": "https://www.haberturk.com/rss",
    "Milliyet": "https://www.milliyet.com.tr/rss/rssnew/gundemrss.xml",
    "Sabah": "https://www.sabah.com.tr/rss/anasayfa.xml",
    "BBC Türkçe": "https://feeds.bbci.co.uk/turkce/rss.xml",
}


ATOM = "{http://www.w3.org/2005/Atom}"


# Kaynaklardan gelen farklı tarih biçimlerini tek biçime çevirir
def tarih_duzenle(metin):
    try:
        tarih = parsedate_to_datetime(metin)
    except ValueError:
        try:
            tarih = datetime.fromisoformat(metin)
        except ValueError:
            return ""
    return tarih.strftime("%Y-%m-%d %H:%M")


def haber_olustur(kaynak, baslik, link, tarih):
    return {
        "baslik": baslik,
        "link": link,
        "kaynak": kaynak,
        "tarih": tarih_duzenle(tarih),
        "kategori": kategori_bul(baslik),
        "sehir": sehir_bul(baslik),
    }


def rss_oku(kaynak, adres):
    istek = Request(adres, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(istek, timeout=15) as cevap:
        kok = ET.fromstring(cevap.read())

    haberler = []
    # Çoğu kaynak RSS biçiminde
    for item in kok.iter("item"):
        baslik = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        # Milliyet gibi bazı kaynaklar linki atom:link etiketinde verir
        if not link and item.find(ATOM + "link") is not None:
            link = item.find(ATOM + "link").get("href", "")
        if baslik and link:
            haberler.append(haber_olustur(kaynak, baslik, link, item.findtext("pubDate", "").strip()))

    # NTV gibi bazı kaynaklar Atom biçiminde
    for entry in kok.iter(ATOM + "entry"):
        baslik = entry.findtext(ATOM + "title", "").strip()
        link = entry.find(ATOM + "link")
        if baslik and link is not None:
            haberler.append(haber_olustur(kaynak, baslik, link.get("href"), entry.findtext(ATOM + "published", "").strip()))
    return haberler


def haberleri_topla():
    tablo_olustur()
    basliklar = son_basliklar()
    for kaynak, adres in KAYNAKLAR.items():
        try:
            haberler = rss_oku(kaynak, adres)
        except Exception as hata:
            print(kaynak, "okunamadı:", hata)
            continue

        yeni = 0
        for haber in haberler:
            if benzer_var_mi(haber["baslik"], basliklar):
                continue
            if haber_kaydet(haber):
                yeni += 1
                basliklar.append(haber["baslik"])
        print(f"{kaynak}: {len(haberler)} haber, {yeni} yeni")


# Kategori kelimeleri veya şehir listesi değişince eski haberler de güncellensin diye
# kayıtlı tüm haberlerin kategori ve şehir bilgisini yeniden hesaplar
def bilgileri_guncelle():
    with baglan() as db:
        haberler = db.execute("SELECT id, baslik, kategori, sehir FROM haberler").fetchall()
        degisen = 0
        for id_, baslik, kategori, sehir in haberler:
            yeni_kategori = kategori_bul(baslik)
            yeni_sehir = sehir_bul(baslik)
            if (yeni_kategori, yeni_sehir) != (kategori, sehir):
                db.execute(
                    "UPDATE haberler SET kategori = ?, sehir = ? WHERE id = ?",
                    (yeni_kategori, yeni_sehir, id_),
                )
                degisen += 1
    print(degisen, "haberin bilgisi güncellendi")


if __name__ == "__main__":
    haberleri_topla()
