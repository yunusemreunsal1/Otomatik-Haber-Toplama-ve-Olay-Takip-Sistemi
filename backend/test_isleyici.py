# Çalıştırmak için: python backend/test_isleyici.py
from isleyici import benzer_var_mi, kategori_bul, kucult, sehir_bul
from toplayici import tarih_duzenle


def test_kucult():
    assert kucult("İSTANBUL") == "istanbul"
    assert kucult("ISPARTA") == "ısparta"


def test_kategori():
    assert kategori_bul("Galatasaray derbide 3 gol attı") == "spor"
    assert kategori_bul("Dolar güne yükselişle başladı") == "ekonomi"
    assert kategori_bul("Marmara'da 4.2 büyüklüğünde deprem") == "doğa"
    assert kategori_bul("Orman yangını kontrol altına alındı") == "doğa"
    assert kategori_bul("Trafik kazasında 2 kişi yaralandı") == "asayiş"
    # "karar" kelimesi "kar" yüzünden doğa sayılmamalı
    assert kategori_bul("Mahkeme kararını açıkladı") == "genel"


def test_sehir():
    assert sehir_bul("Ankara'da toplantı yapıldı") == "ankara"
    assert sehir_bul("İZMİR'DE yağmur") == "izmir"
    assert sehir_bul("Iğdır'da kar yağışı") == "ığdır"
    # "ordusu" kelimesi Ordu şehri sayılmamalı
    assert sehir_bul("Rus ordusu ilerledi") is None
    assert sehir_bul("Hava bugün güzel") is None


def test_benzer():
    assert benzer_var_mi("Ankara'da trafik kazası: 3 yaralı", ["ANKARA'DA TRAFİK KAZASI: 3 YARALI"])
    assert not benzer_var_mi("Dolar güne yükselişle başladı", ["Galatasaray derbiyi kazandı"])


def test_tarih():
    assert tarih_duzenle("Thu, 05 Nov 2026 10:29:00 +0300") == "2026-11-05 10:29"
    assert tarih_duzenle("2026-11-05T04:00:00+03:00") == "2026-11-05 04:00"
    assert tarih_duzenle("bozuk tarih") == ""


if __name__ == "__main__":
    testler = [test_kucult, test_kategori, test_sehir, test_benzer, test_tarih]
    for test in testler:
        test()
        print("geçti:", test.__name__)
    print("Tüm testler geçti")
