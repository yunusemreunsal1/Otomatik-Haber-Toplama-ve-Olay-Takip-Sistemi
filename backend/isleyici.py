import re
from difflib import SequenceMatcher

from sehirler import SEHIRLER

# Başlıkta geçen kelimelere göre haberin kategorisi belirlenecek.
# Sıra önemli: ilk eşleşen kategori seçilir ("orman yangını" doğa olsun diye doğa asayişten önce)
KATEGORILER = {
    "spor": [
        "maç", "gol", "lig", "takım", "teknik direktör", "transfer", "futbol",
        "basketbol", "voleybol", "galatasaray", "fenerbahçe", "beşiktaş",
        "trabzonspor", "milli takım", "derbi", "şampiyon", "olimpiyat", "hakem",
    ],
    "ekonomi": [
        "dolar", "euro", "faiz", "enflasyon", "borsa", "altın fiyat", "asgari ücret",
        "emekli", "maaş", "vergi", "ihracat", "ithalat", "merkez bankası",
        "ekonomi", "piyasa", "kredi", "akaryakıt", "benzin", "motorin", "tüik",
    ],
    "doğa": [
        "deprem", "sel felaketi", "fırtına", "yağmur", "yağış", "kar yağışı", "sağanak",
        "meteoroloji", "hava durumu", "orman yangını", "afad", "heyelan", "iklim",
    ],
    "sağlık": [
        "hastane", "doktor", "salgın", "aşısı", "aşılama", "hastalık", "kanser",
        "virüs", "grip", "ilaç", "tedavi", "ameliyat", "sağlık",
    ],
    "eğitim": [
        "okul", "öğrenci", "öğretmen", "üniversite", "sınav", "yks", "lgs", "meb", "eğitim",
    ],
    "siyaset": [
        "meclis", "tbmm", "bakan", "seçim", "parti", "cumhurbaşkanı", "erdoğan",
        "milletvekili", "chp", "ak parti", "mhp", "belediye başkanı", "kanun teklifi",
    ],
    "asayiş": [
        "kazası", "kazada", "kazaya", "yangın", "gözaltı", "operasyon", "saldırı",
        "tutuklandı", "tutuklama", "cinayet", "öldürüldü", "silahlı", "uyuşturucu",
        "polis", "jandarma", "yaralandı", "hayatını kaybetti", "dolandırıc", "soruşturma",
        "yaralı", "çarptı", "ölü bulundu", "kurşun",
    ],
    "teknoloji": [
        "yapay zeka", "telefon", "internet", "uygulama", "yazılım", "teknoloji",
        "siber", "robot", "uzay", "uydu", "iphone",
    ],
    "dünya": [
        "abd", "rusya", "ukrayna", "israil", "gazze", "avrupa", "çin", "iran",
        "nato", "trump", "putin", "ingiltere", "almanya", "fransa",
    ],
}


# Python'ın lower() fonksiyonu Türkçe I ve İ harflerini yanlış çevirir
def kucult(metin):
    return metin.replace("I", "ı").replace("İ", "i").lower()


def kelime_var_mi(kelime, metin):
    return re.search(r"\b" + re.escape(kelime), metin) is not None


def kategori_bul(baslik):
    baslik = kucult(baslik)
    for kategori, kelimeler in KATEGORILER.items():
        for kelime in kelimeler:
            if kelime_var_mi(kelime, baslik):
                return kategori
    return "genel"


# "Ordu'da" eşleşir ama "ordusu" eşleşmez
def sehir_bul(baslik):
    baslik = kucult(baslik)
    for sehir in SEHIRLER:
        if re.search(r"\b" + sehir + r"(?!\w)", baslik):
            return sehir
    return None


# Farklı sitelerden gelen aynı haberi yakalamak için başlıkları karşılaştırır
def benzer_var_mi(baslik, basliklar, oran=0.85):
    baslik = kucult(baslik)
    for diger in basliklar:
        karsilastir = SequenceMatcher(None, baslik, kucult(diger))
        if karsilastir.quick_ratio() >= oran and karsilastir.ratio() >= oran:
            return True
    return False
