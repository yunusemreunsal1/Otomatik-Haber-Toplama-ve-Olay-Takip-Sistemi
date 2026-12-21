const form = document.getElementById("filtre");
const liste = document.getElementById("liste");
const sayac = document.getElementById("sayac");
const dahaFazla = document.getElementById("daha-fazla");
let sayfa = 1;

// yeniSayfa true ise liste temizlenmez, gelen haberler altına eklenir
async function haberleriGetir(yeniSayfa) {
    if (!yeniSayfa) {
        sayfa = 1;
        liste.innerHTML = "";
    }

    const parametreler = new URLSearchParams(new FormData(form));
    parametreler.set("sayfa", sayfa);
    const cevap = await fetch("/api/haberler?" + parametreler);
    const haberler = await cevap.json();

    // Sunucu filtreye uyan toplam haber sayısını X-Toplam başlığında gönderiyor
    const toplam = Number(cevap.headers.get("X-Toplam"));
    sayac.textContent = toplam + " haber bulundu";

    for (const haber of haberler) {
        const li = document.createElement("li");

        const baslik = document.createElement("a");
        baslik.href = haber.link;
        baslik.target = "_blank";
        baslik.textContent = haber.baslik;

        // Kategori renkli bir etiket olarak gösterilir, rengi style.css'te
        const etiket = document.createElement("span");
        etiket.className = "etiket";
        etiket.dataset.kategori = haber.kategori;
        etiket.textContent = haber.kategori;

        const bilgi = document.createElement("small");
        bilgi.textContent = haber.kaynak + " | " + haber.tarih;
        if (haber.sehir) {
            bilgi.textContent += " | " + haber.sehir.charAt(0).toLocaleUpperCase("tr") + haber.sehir.slice(1);
        }

        li.append(baslik, etiket, bilgi);
        liste.append(li);
    }

    // Gösterilmeyen haber kaldıysa buton görünsün
    dahaFazla.hidden = liste.children.length >= toplam;
}

form.addEventListener("submit", function (olay) {
    olay.preventDefault();
    haberleriGetir(false);
});

dahaFazla.addEventListener("click", function () {
    sayfa++;
    haberleriGetir(true);
});

// Seçilen tarih aralığının raporunu indirir, tarih seçilmediyse tüm haberler
document.getElementById("rapor").addEventListener("click", function () {
    const parametreler = new URLSearchParams();
    if (form.baslangic.value) {
        parametreler.set("baslangic", form.baslangic.value);
    }
    if (form.bitis.value) {
        parametreler.set("bitis", form.bitis.value);
    }
    window.location.href = "/api/rapor?" + parametreler;
});

async function baslat() {
    await menuDoldur("kategori", "/api/kategoriler");
    await menuDoldur("sehir", "/api/sehirler");
    await menuDoldur("kaynak", "/api/kaynaklar");

    // Haritadan "index.html?sehir=ankara" gibi gelindiyse o şehir seçili gelsin
    const adresParametreleri = new URLSearchParams(window.location.search);
    if (adresParametreleri.get("sehir")) {
        form.sehir.value = adresParametreleri.get("sehir");
    }

    haberleriGetir(false);
}

baslat();
