# Otomatik Haber Toplama ve Olay Takip Sistemi

## Proje Amacı

Haber kaynaklarından güncel verileri otomatik olarak toplayan, haberleri düzenleyip analiz eden ve önemli olayları kullanıcıya anlaşılır bir şekilde sunan Python tabanlı bir haber takip sistemi geliştirmek.

Projenin temel amacı, farklı kaynaklardan gelen haber verilerinin manuel olarak takip edilmesi yerine bu sürecin otomatikleştirilmesi ve elde edilen veriler üzerinden anlamlı analizler oluşturulmasıdır.

## Temel Özellikler

- Farklı haber kaynaklarından otomatik veri toplanması.
- Haber başlığı, kaynak, tarih, bağlantı ve ilgili diğer bilgilerin kaydedilmesi.
- Yinelenen haberlerin tespit edilerek temizlenmesi.
- Haberlerin belirli kategorilere ayrılması.
- Haberlerin tarih, kategori ve konuma göre filtrelenebilmesi.
- Konumu belirlenebilen olayların harita üzerinde gösterilmesi.
- Haber yoğunluğu ve kategori dağılımı gibi istatistiklerin oluşturulması.
- Belirli tarih aralıkları için otomatik raporlar hazırlanması.
- Toplanan haberlerin, olayların ve analiz sonuçlarının web arayüzü üzerinden görüntülenebilmesi.

## Ekran Görüntüleri

### Haber Listesi

Haberler kategori, şehir, kaynak ve tarihe göre filtrelenebilir, başlıkta arama yapılabilir.

![Haber listesi](ekran_goruntuleri/anasayfa.png)

### Olay Haritası

Haberlerde geçen şehirler haritada gösterilir. Haber sayısı arttıkça daire büyür.

![Olay haritası](ekran_goruntuleri/harita.png)

### İstatistikler

![İstatistikler](ekran_goruntuleri/istatistik.png)

### Telefon Görünümü

<img src="ekran_goruntuleri/telefon.png" alt="Telefon görünümü" width="300">

## Çalışma Mantığı

Sistem belirlenen haber kaynaklarını düzenli olarak kontrol eder ve yeni haberleri otomatik olarak toplar. Toplanan veriler temizlenerek standart bir yapıya dönüştürülür ve kayıt altına alınır.

Ardından haberler kategorilerine ve mümkün olduğunda konumlarına göre işlenir. Kullanıcı web arayüzü üzerinden haberleri filtreleyebilir, olayları harita üzerinde inceleyebilir ve haber verileri üzerinden oluşturulan istatistikleri görüntüleyebilir.

Sistem ayrıca belirlenen tarih aralıklarındaki verileri analiz ederek haber yoğunluğu, kategori dağılımı ve bölgesel yoğunluk gibi bilgileri raporlayabilir.

## Kurulum ve Çalıştırma

Python tarafında harici bir kütüphane kullanılmamıştır, sadece Python 3 yeterlidir. Harita için Leaflet internet üzerinden yüklenir, bu yüzden harita sayfası internet bağlantısı ister.

    python backend/main.py

Ardından tarayıcıda http://localhost:8000 adresi açılır. Sunucu açık kaldığı sürece haberler 15 dakikada bir otomatik olarak toplanır.

Belirli bir tarih aralığı için rapor almak:

    python backend/rapor.py 2026-12-01 2026-12-06

Testleri çalıştırmak:

    python backend/test_isleyici.py

## Haber Kaynakları

NTV, Hürriyet, CNN Türk, TRT Haber, Sözcü, Habertürk, Milliyet, Sabah ve BBC Türkçe RSS akışlarından haberler toplanır.

## Klasör Yapısı

    backend/
        main.py         web sunucusu ve API
        toplayici.py    RSS kaynaklarından haber çekme
        isleyici.py     kategori, şehir ve benzer haber tespiti
        veritabani.py   SQLite veritabanı işlemleri
        sehirler.py     81 il ve koordinatları
        rapor.py        CSV rapor oluşturma
        test_isleyici.py testler
    frontend/
        index.html      haber listesi ve filtreler
        harita.html     olay haritası
        istatistik.html istatistikler
        app.js          haber listesi, filtreler ve rapor indirme
        harita.js       harita ve harita filtreleri
        istatistik.js   istatistik grafikleri
        ortak.js        sayfaların ortak fonksiyonları
        style.css       sayfa tasarımı
    ekran_goruntuleri/  README'deki ekran görüntüleri

## API Adresleri

    /api/haberler     haber listesi, sayfa başına 50 haber
                      (kategori, sehir, kaynak, baslangic, bitis, ara, sayfa)
                      toplam haber sayısı X-Toplam başlığında döner
    /api/sehirler     şehir listesi
    /api/kategoriler  kategori listesi
    /api/kaynaklar    kaynak listesi
    /api/harita       şehirlere göre haber sayısı ve koordinatlar
                      (kategori, kaynak, baslangic, bitis)
    /api/durum        son toplama zamanı ve toplam haber sayısı
    /api/istatistik   kategori, kaynak, şehir ve günlük dağılım
    /api/rapor        tarih aralığına göre CSV rapor (baslangic, bitis)
