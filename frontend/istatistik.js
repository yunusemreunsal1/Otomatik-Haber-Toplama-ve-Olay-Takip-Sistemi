// "istanbul" -> "İstanbul"
function buyukHarfle(metin) {
    return metin.charAt(0).toLocaleUpperCase("tr") + metin.slice(1);
}

// { "spor": 8, "ekonomi": 4 } gibi bir veriyi yatay çubuklarla gösterir
function cubukCiz(id, veri, enFazla) {
    const kutu = document.getElementById(id);
    const enBuyuk = Math.max(...Object.values(veri));
    let satirlar = Object.entries(veri);
    if (enFazla) {
        satirlar = satirlar.slice(0, enFazla);
    }

    for (const [ad, sayi] of satirlar) {
        const satir = document.createElement("div");
        satir.className = "cubuk-satir";

        const etiket = document.createElement("span");
        etiket.className = "cubuk-etiket";
        etiket.textContent = buyukHarfle(ad);

        const cubuk = document.createElement("div");
        cubuk.className = "cubuk";
        cubuk.style.width = (sayi / enBuyuk) * 100 + "%";

        const deger = document.createElement("span");
        deger.className = "cubuk-deger";
        deger.textContent = sayi;

        const alan = document.createElement("div");
        alan.className = "cubuk-alan";
        alan.append(cubuk);

        satir.append(etiket, alan, deger);
        kutu.append(satir);
    }
}

async function istatistikleriGoster() {
    const cevap = await fetch("/api/istatistik");
    const veri = await cevap.json();

    const konumlu = Object.values(veri.sehirler).reduce((toplam, sayi) => toplam + sayi, 0);
    document.getElementById("toplam").textContent = veri.toplam;
    document.getElementById("kaynak-sayisi").textContent = Object.keys(veri.kaynaklar).length;
    document.getElementById("konumlu").textContent = konumlu;

    cubukCiz("kategoriler", veri.kategoriler);
    cubukCiz("kaynaklar", veri.kaynaklar);
    cubukCiz("sehirler", veri.sehirler, 10);
    cubukCiz("gunler", veri.gunler);
}

istatistikleriGoster();
