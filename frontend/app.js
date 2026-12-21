const form = document.getElementById("filtre");
const liste = document.getElementById("liste");
const sayac = document.getElementById("sayac");
const dahaFazla = document.getElementById("daha-fazla");
let sayfa = 1;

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

        const bilgi = document.createElement("small");
        bilgi.textContent = haber.kaynak + " | " + haber.tarih + " | " + haber.kategori;
        if (haber.sehir) {
            bilgi.textContent += " | " + haber.sehir;
        }

        li.append(baslik, bilgi);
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
