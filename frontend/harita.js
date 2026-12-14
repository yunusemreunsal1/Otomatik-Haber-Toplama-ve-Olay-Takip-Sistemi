// Türkiye'nin ortası ve yakınlaştırma seviyesi
const harita = L.map("harita").setView([39.0, 35.0], 6);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18,
    attribution: "&copy; OpenStreetMap",
}).addTo(harita);

async function sehirleriGoster() {
    const cevap = await fetch("/api/harita");
    const sehirler = await cevap.json();

    for (const sehir of sehirler) {
        // Haber sayısı arttıkça daire büyüsün ama çok da büyümesin
        const yaricap = Math.min(8 + sehir.sayi * 3, 40);

        const daire = L.circleMarker([sehir.enlem, sehir.boylam], {
            radius: yaricap,
            color: "#b71c1c",
            fillColor: "#e53935",
            fillOpacity: 0.6,
        }).addTo(harita);

        const ad = sehir.sehir.charAt(0).toLocaleUpperCase("tr") + sehir.sehir.slice(1);
        const link = "index.html?sehir=" + encodeURIComponent(sehir.sehir);
        daire.bindPopup("<b>" + ad + "</b><br>" + sehir.sayi + " haber<br><a href='" + link + "'>Haberleri gör</a>");
    }
}

sehirleriGoster();
