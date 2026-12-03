"""Adım 4: OLAP küpü — yıldız şeması (olgu + boyut tabloları).

Tane (grain): olgu tablosunda bir satır = bir yorum.
Küp temizlenmiş, DENGELİ verinin tamamından kurulur (betimleyici analiz;
modele hiçbir parametre gitmez). Gerekçe: report/kararlar.md, Karar 7.

Power BI bu fonksiyonun yazdığı CSV'leri okur (results/tables/powerbi/).
Metin sütunu tablolara girmez: Power BI'ın ihtiyacı yok, dosyayı büyütür.
"""
import pandas as pd

from src import config as C
from src import features as F

# Kategori -> ürün ailesi (roll-up hiyerarşisi)
URUN_AILESI = {
    "Books_5": "Medya", "Kindle_Store_5": "Medya", "Movies_and_TV_5": "Medya",
    "Home_and_Kitchen_5": "Ev ve yapı", "Tools_and_Home_Improvement_5": "Ev ve yapı",
    "Electronics_5": "Elektronik",
    "Clothing_Shoes_and_Jewelry_5": "Yaşam", "Sports_and_Outdoors_5": "Yaşam",
    "Toys_and_Games_5": "Yaşam", "Pet_Supplies_5": "Yaşam",
}
# Puan -> puan grubu (roll-up hiyerarşisi)
PUAN_GRUBU = {1: "olumsuz", 2: "olumsuz", 3: "nötr", 4: "olumlu", 5: "olumlu"}
PUAN_GRUBU_SIRA = {"olumsuz": 1, "nötr": 2, "olumlu": 3}
UZUNLUK_ADLARI = ["kısa", "orta", "uzun", "çok uzun"]

POWERBI_DIR = C.RESULTS_TABLES / "powerbi"


def build_star_schema(df_clean: pd.DataFrame) -> dict:
    """Temizlenmiş veriden olgu ve boyut tablolarını üretir.

    Uzunluk dilimleri kelime sayısının çeyrekleridir (eşit sıklıklı
    ayrıklaştırma): her dilimde yorumların yaklaşık %25'i bulunur.
    """
    s = F.surface_features(df_clean[C.TEXT_COL])
    n_word = s["n_word"].astype(int)
    q1, q2, q3 = n_word.quantile([.25, .5, .75]).astype(int).tolist()
    sinirlar = [int(n_word.min()), q1, q2, q3, int(n_word.max())]
    uzunluk_id = pd.cut(n_word, bins=sinirlar, labels=False, include_lowest=True) + 1

    boyut_kategori = (pd.DataFrame({"kategori": sorted(URUN_AILESI)})
                      .assign(kategori_kisa=lambda d: d["kategori"].str.removesuffix("_5")
                              .str.replace("_", " "),
                              urun_ailesi=lambda d: d["kategori"].map(URUN_AILESI)))
    boyut_kategori.insert(0, "kategori_id", range(1, len(boyut_kategori) + 1))

    boyut_puan = pd.DataFrame({"puan": [1, 2, 3, 4, 5]})
    boyut_puan["puan_grubu"] = boyut_puan["puan"].map(PUAN_GRUBU)
    boyut_puan["puan_grubu_sira"] = boyut_puan["puan_grubu"].map(PUAN_GRUBU_SIRA)

    boyut_uzunluk = pd.DataFrame({
        "uzunluk_id": [1, 2, 3, 4],
        "uzunluk_dilimi": UZUNLUK_ADLARI,
        "kelime_alt": [sinirlar[0]] + [b + 1 for b in sinirlar[1:4]],
        "kelime_ust": sinirlar[1:],
    })
    boyut_uzunluk["aralik"] = (boyut_uzunluk["kelime_alt"].astype(str) + "–"
                               + boyut_uzunluk["kelime_ust"].astype(str) + " kelime")

    boyut_etiket = pd.DataFrame({
        "etiket": [C.POSITIVE_LABEL, C.NEGATIVE_LABEL],
        "etiket_aciklama": ["Sahte (GPT-2 üretimi)", "Gerçek (insan yazımı)"],
    })

    kat_id = dict(zip(boyut_kategori["kategori"], boyut_kategori["kategori_id"]))
    olgu = pd.DataFrame({
        "review_id": df_clean["review_id"].to_numpy(),
        "kategori_id": df_clean["category"].map(kat_id).to_numpy(),
        "puan": df_clean["rating"].astype(int).to_numpy(),
        "uzunluk_id": uzunluk_id.to_numpy(),
        "etiket": df_clean[C.LABEL_COL].to_numpy(),
        "sahte_mi": (df_clean[C.LABEL_COL] == C.POSITIVE_LABEL).astype(int).to_numpy(),
        "kelime_sayisi": n_word.to_numpy(),
        "unlem_sayisi": s["unlem_sayisi"].astype(int).to_numpy(),
    })
    olgu["unlem_var"] = (olgu["unlem_sayisi"] > 0).map({True: "var", False: "yok"})

    return {"olgu_yorum": olgu, "boyut_kategori": boyut_kategori,
            "boyut_puan": boyut_puan, "boyut_uzunluk": boyut_uzunluk,
            "boyut_etiket": boyut_etiket}


def flat_cube(tables: dict) -> pd.DataFrame:
    """Olgu + bütün boyutlar tek tabloda (defterde pivot almak için)."""
    t = tables
    return (t["olgu_yorum"]
            .merge(t["boyut_kategori"], on="kategori_id")
            .merge(t["boyut_puan"], on="puan")
            .merge(t["boyut_uzunluk"], on="uzunluk_id")
            .merge(t["boyut_etiket"], on="etiket"))


def export_powerbi(tables: dict) -> list:
    """Tabloları results/tables/powerbi/ altına CSV (UTF-8 BOM) olarak yazar.

    BOM, Power BI ve Excel'in Türkçe karakterleri doğru okuması için.
    """
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    yollar = []
    for ad, tablo in tables.items():
        yol = POWERBI_DIR / f"{ad}.csv"
        tablo.to_csv(yol, index=False, encoding="utf-8-sig")
        yollar.append(yol)
    return yollar
