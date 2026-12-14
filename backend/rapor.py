import csv
import io
import sys

from veritabani import baglan


# Verilen tarih aralığı için özet ve haber listesini CSV metni olarak hazırlar
def rapor_olustur(baslangic, bitis):
    with baglan() as db:
        haberler = db.execute(
            """SELECT tarih, kaynak, kategori, sehir, baslik, link FROM haberler
               WHERE tarih BETWEEN ? AND ? ORDER BY tarih""",
            (baslangic, bitis + " 23:59"),
        ).fetchall()

    kategoriler = {}
    sehirler = {}
    for haber in haberler:
        kategoriler[haber[2]] = kategoriler.get(haber[2], 0) + 1
        if haber[3]:
            sehirler[haber[3]] = sehirler.get(haber[3], 0) + 1

    cikti = io.StringIO()
    yazici = csv.writer(cikti, delimiter=";")
    yazici.writerow(["Haber Raporu", baslangic, bitis])
    yazici.writerow(["Toplam haber", len(haberler)])
    yazici.writerow([])

    yazici.writerow(["Kategori", "Haber sayısı"])
    for kategori, sayi in sorted(kategoriler.items(), key=lambda x: -x[1]):
        yazici.writerow([kategori, sayi])
    yazici.writerow([])

    yazici.writerow(["Şehir", "Haber sayısı"])
    for sehir, sayi in sorted(sehirler.items(), key=lambda x: -x[1]):
        yazici.writerow([sehir, sayi])
    yazici.writerow([])

    yazici.writerow(["Tarih", "Kaynak", "Kategori", "Şehir", "Başlık", "Link"])
    yazici.writerows(haberler)
    return cikti.getvalue()


# Kullanım: python rapor.py 2026-12-01 2026-12-06
if __name__ == "__main__":
    baslangic, bitis = sys.argv[1], sys.argv[2]
    dosya_adi = f"rapor_{baslangic}_{bitis}.csv"
    # utf-8-sig: Excel'de Türkçe karakterler düzgün görünsün diye
    with open(dosya_adi, "w", encoding="utf-8-sig", newline="") as dosya:
        dosya.write(rapor_olustur(baslangic, bitis))
    print(dosya_adi, "oluşturuldu")
