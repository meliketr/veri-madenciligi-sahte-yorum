"""Veri indirme, yükleme, eksik envanteri, seyreltme ve sabit bölme.

Altın kural: seyreltme ve bölme YALNIZCA burada yapılır ve sonuç
data/splits/ altına kaydedilir. Diğer defterler bölmeyi yeniden üretmez,
kaydedilmiş dosyayı okur. Böylece bütün yöntemler "aynı bölme"de ölçülür.
"""
import html
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src import config as C


# ----------------------------------------------------------------------
# İndirme ve yükleme
# ----------------------------------------------------------------------
def download_raw() -> Path:
    """Kaggle'dan indirir ve CSV yolunu döndürür (Colab'da çalışır)."""
    import kagglehub  # yalnızca gerektiğinde içe aktar

    folder = Path(kagglehub.dataset_download(C.KAGGLE_DATASET))
    csvs = sorted(folder.rglob("*.csv"))
    if not csvs:
        raise FileNotFoundError(f"{folder} içinde CSV bulunamadı")
    return csvs[0]


def load_raw(path: str | Path | None = None) -> pd.DataFrame:
    """Ham veriyi yükler ve her satıra kalıcı bir `review_id` verir.

    review_id = ham dosyadaki satır numarası. Bölme dosyaları bu kimliği
    saklar; böylece herkes aynı satırları görür.
    """
    if path is None:
        local = sorted(C.DATA_RAW.glob("*.csv"))
        path = local[0] if local else download_raw()
    df = pd.read_csv(path)
    df.insert(0, "review_id", np.arange(len(df)))
    return df


# ----------------------------------------------------------------------
# Adım 3: eksik değer envanteri
# ----------------------------------------------------------------------
def missing_inventory(df: pd.DataFrame) -> pd.DataFrame:
    """Her sütun için eksik sayısı/oranı ve eksiğin hangi biçimde olduğu."""
    rows = []
    n = len(df)
    for col in df.columns:
        s = df[col]
        nan = int(s.isna().sum())
        empty = blank = 0
        if s.dtype == object:
            st = s.dropna().astype(str)
            empty = int((st == "").sum())
            blank = int((st.str.strip() == "").sum()) - empty
        rows.append({
            "sutun": col,
            "NaN": nan,
            "bos_string": empty,
            "yalniz_bosluk": blank,
            "toplam_eksik": nan + empty + blank,
            "oran_%": round(100 * (nan + empty + blank) / n, 3),
        })
    return pd.DataFrame(rows)


def duplicate_report(df: pd.DataFrame) -> dict:
    t = df[C.TEXT_COL].astype(str).str.strip()
    return {
        "ayni_metin_satir": int(t.duplicated(keep=False).sum()),
        "ayni_metin_farkli_etiket": int(
            df.assign(_t=t).groupby("_t")[C.LABEL_COL].nunique().gt(1).sum()
        ),
    }


# ----------------------------------------------------------------------
# Adım 3: metin temizliği ve satır eleme (bölmeden ÖNCE, satır bazlı)
# ----------------------------------------------------------------------
# Üç işlem de yalnız o satırın metnine bakar, sütun istatistiği kullanmaz
# ve etiketi kullanmaz. Bu yüzden bölmeden önce yapılması güvenlidir (H03).
# Gerekçeler: report/kararlar.md, Karar 4.
_HTML_TAG = r"<[^>]*(?:>|$)"   # kapanmamış (kesik) etiketleri de yakalar


def clean_text(texts: pd.Series) -> pd.Series:
    """HTML etiketlerini ve kodlarını (&nbsp; vb.) çıkarır, boşlukları teke indirir."""
    t = texts.fillna("").astype(str).str.replace(_HTML_TAG, " ", regex=True)
    t = t.map(html.unescape)
    return t.str.replace(r"\s+", " ", regex=True).str.strip()


def alpha_word_count(texts: pd.Series) -> pd.Series:
    """Harf içeren kelime sayısı (yalnız noktalama/rakam olan parçalar sayılmaz)."""
    return texts.str.findall(r"[A-Za-z]+").str.len()


def clean_rows(df: pd.DataFrame, verbose: bool = False):
    """1) HTML temizliği  2) 'yorum değil' satırları silme  3) mükerrer silme.

    Sıra önemli: HTML çıkınca yeni mükerrerler ortaya çıkar, bu yüzden
    mükerrer kontrolü en sonda yapılır. Aynı veriye ikinci kez uygulanırsa
    hiçbir şey değişmez (idempotent).

    Dönüş: (temiz_df, rapor_df). rapor_df her adımda kaç satırın, hangi
    etiketten gittiğini gösterir (raporun 3. adımı için).
    """
    out = df.copy()
    is_cg = lambda d: d[C.LABEL_COL] == C.POSITIVE_LABEL
    before = out[C.TEXT_COL].astype(str)
    out[C.TEXT_COL] = clean_text(out[C.TEXT_COL])
    rows = [{"adim": "1 · HTML temizliği (satır silinmez)",
             "etkilenen": int((before.str.replace(r"\s+", " ", regex=True).str.strip()
                               != out[C.TEXT_COL]).sum()),
             "silinen": 0, "silinen_CG": 0, "silinen_OR": 0}]

    drop = alpha_word_count(out[C.TEXT_COL]) < C.MIN_ALPHA_WORDS
    rows.append({"adim": f"2 · Yorum değil (< {C.MIN_ALPHA_WORDS} harfli kelime)",
                 "etkilenen": int(drop.sum()), "silinen": int(drop.sum()),
                 "silinen_CG": int((drop & is_cg(out)).sum()),
                 "silinen_OR": int((drop & ~is_cg(out)).sum())})
    out = out[~drop]

    dup = out[C.TEXT_COL].duplicated(keep="first")
    rows.append({"adim": "3 · Mükerrer metin (ilki tutulur)",
                 "etkilenen": int(out[C.TEXT_COL].duplicated(keep=False).sum()),
                 "silinen": int(dup.sum()),
                 "silinen_CG": int((dup & is_cg(out)).sum()),
                 "silinen_OR": int((dup & ~is_cg(out)).sum())})
    out = out[~dup].reset_index(drop=True)

    report = pd.DataFrame(rows)
    if verbose:
        print(f"{len(df)} -> {len(out)} satır "
              f"(CG {int(is_cg(out).sum())}, OR {int((~is_cg(out)).sum())})")
    return out, report


# ----------------------------------------------------------------------
# d3: gerçekçi dengesizlik + sabit bölme
# ----------------------------------------------------------------------
def make_realistic(df: pd.DataFrame, cg_ratio: float, seed: int) -> pd.DataFrame:
    """Bütün OR'ları tutar, CG'yi hedef orana inecek kadar örnekler.

    Örnekleme kategori × puan katmanlarına göre yapılır (50 katman): her
    katmandan, CG'nin kendi dağılımıyla orantılı sayıda yorum seçilir.
    Böylece her bölmede puan ve kategori dağılımı CG ile OR'da aynı kalır;
    örnekleme yapay bir "puan/kategori -> sahte" sinyali üretemez.
    Gerekçe: report/kararlar.md, Karar 6.
    """
    orig = df[df[C.LABEL_COL] == C.NEGATIVE_LABEL]
    cg = df[df[C.LABEL_COL] == C.POSITIVE_LABEL]
    n_cg = int(round(cg_ratio * len(orig) / (1 - cg_ratio)))
    strata = cg[C.STRATA_COLS].astype(str).agg("|".join, axis=1)
    cg_sample, _ = train_test_split(cg, train_size=n_cg, stratify=strata,
                                    random_state=seed)
    out = pd.concat([orig, cg_sample]).sort_values("review_id")
    return out.reset_index(drop=True)


def split_path(cg_ratio: float, seed: int) -> Path:
    return C.DATA_SPLITS / f"split_ratio{int(cg_ratio * 100):02d}_seed{seed}.csv"


def create_split(df: pd.DataFrame, cg_ratio: float = C.CG_RATIO,
                 seed: int = C.SEED, overwrite: bool = False) -> Path:
    """Seyreltir, stratified böler ve review_id + set bilgisini kaydeder.

    Bu fonksiyonu yalnızca 02 numaralı defter çalıştırır; çıkan CSV
    GitHub'a gönderilir. Seyreltmeden önce clean_rows uygulanır (ham veri
    verilse de temiz veri verilse de sonuç aynıdır).
    """
    path = split_path(cg_ratio, seed)
    if path.exists() and not overwrite:
        print(f"Zaten var, dokunulmadı: {path.name}")
        return path
    df, _ = clean_rows(df)
    real = make_realistic(df, cg_ratio, seed)
    y = (real[C.LABEL_COL] == C.POSITIVE_LABEL).astype(int)
    tr_ids, te_ids = train_test_split(
        real["review_id"], test_size=C.TEST_SIZE, stratify=y, random_state=seed
    )
    split = pd.concat([
        pd.DataFrame({"review_id": tr_ids, "set": "train"}),
        pd.DataFrame({"review_id": te_ids, "set": "test"}),
    ]).sort_values("review_id")
    split.to_csv(path, index=False)
    print(f"Kaydedildi: {path.name} | train={len(tr_ids)} test={len(te_ids)} "
          f"| CG oranı={y.mean():.3%}")
    return path


def load_split(df: pd.DataFrame, cg_ratio: float = C.CG_RATIO,
               seed: int = C.SEED):
    """Kaydedilmiş bölmeyi okur: (train_df, test_df, y_train, y_test).

    Metin sütunu temizlenmiş hâliyle döner (clean_text); silinen satırlar
    bölme dosyasında olmadığı için zaten gelmez. Defterler ham veriyi
    verebilir, herkes aynı temiz metni görür.
    """
    split = pd.read_csv(split_path(cg_ratio, seed))
    merged = df.merge(split, on="review_id", how="inner")
    merged[C.TEXT_COL] = clean_text(merged[C.TEXT_COL])
    train = merged[merged["set"] == "train"].drop(columns="set").reset_index(drop=True)
    test = merged[merged["set"] == "test"].drop(columns="set").reset_index(drop=True)
    to_y = lambda d: (d[C.LABEL_COL] == C.POSITIVE_LABEL).astype(int).to_numpy()
    return train, test, to_y(train), to_y(test)
