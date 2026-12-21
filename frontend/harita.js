// Türkiye'nin ortası ve yakınlaştırma seviyesi
const harita = L.map("harita").setView([39.0, 35.0], 6);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18,
    attribution: "&copy; OpenStreetMap",
}).addTo(harita);

// Daireler bu katmanda tutulur, filtre değişince hepsi birden silinir
const daireler = L.layerGroup().addTo(harita);
const haritaFiltre = document.getElementById("harita-filtre");
const ozet = document.getElementById("harita-ozet");

async function sehirleriGoster() {
    daireler.clearLayers();

    const parametreler = new URLSearchParams(new FormData(haritaFiltre));
    const cevap = await fetch("/api/harita?" + parametreler);
    const sehirler = await cevap.json();

    let toplam = 0;
    for (const sehir of sehirler) {
        toplam += sehir.sayi;

        // Haber sayısı arttıkça daire büyüsün ama çok da büyümesin
        const yaricap = Math.min(8 + sehir.sayi * 3, 40);

        const daire = L.circleMarker([sehir.enlem, sehir.boylam], {
            radius: yaricap,
            color: "#b71c1c",
            fillColor: "#e53935",
            fillOpacity: 0.6,
        }).addTo(daireler);

        const ad = sehir.sehir.charAt(0).toLocaleUpperCase("tr") + sehir.sehir.slice(1);
        const link = "index.html?sehir=" + encodeURIComponent(sehir.sehir);
        daire.bindPopup("<b>" + ad + "</b><br>" + sehir.sayi + " haber<br><a href='" + link + "'>Haberleri gör</a>");
    }

    ozet.textContent = sehirler.length + " şehirde toplam " + toplam + " haber";
}

haritaFiltre.addEventListener("submit", function (olay) {
    olay.preventDefault();
    sehirleriGoster();
});

async function baslat() {
    await menuDoldur("kategori", "/api/kategoriler");
    await menuDoldur("kaynak", "/api/kaynaklar");
    sehirleriGoster();
}

baslat();
