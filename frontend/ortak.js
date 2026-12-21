// Bütün sayfalarda kullanılan fonksiyonlar

// Açılır menüyü sunucudan gelen listeyle doldurur
async function menuDoldur(id, adres) {
    const cevap = await fetch(adres);
    const secenekler = await cevap.json();
    const menu = document.getElementById(id);

    for (const secenek of secenekler) {
        const option = document.createElement("option");
        option.value = secenek.deger;
        option.textContent = secenek.ad;
        menu.append(option);
    }
}

// Sayfanın altında son güncelleme zamanını gösterir
async function durumGoster() {
    const cevap = await fetch("/api/durum");
    const durum = await cevap.json();
    const alan = document.getElementById("durum");

    if (durum.son_toplama) {
        alan.textContent = "Son güncelleme: " + durum.son_toplama
            + " | " + durum.kaynak_sayisi + " kaynak"
            + " | " + durum.toplam_haber + " haber"
            + " | Her " + durum.toplama_araligi + " dakikada bir yenilenir";
    } else {
        alan.textContent = "Haberler toplanıyor, birkaç saniye sonra sayfayı yenileyin...";
    }
}

durumGoster();
