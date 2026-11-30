"""Veri indirme, yükleme, eksik envanteri, seyreltme ve sabit bölme.

Altın kural: seyreltme ve bölme YALNIZCA burada yapılır ve sonuç
data/splits/ altına kaydedilir. Diğer defterler bölmeyi yeniden üretmez,
kaydedilmiş dosyayı okur. Böylece bütün yöntemler "aynı bölme"de ölçülür.
"""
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
# d3: gerçekçi dengesizlik + sabit bölme
# ----------------------------------------------------------------------
def make_realistic(df: pd.DataFrame, cg_ratio: float, seed: int) -> pd.DataFrame:
    """Bütün OR'ları tutar, CG'yi hedef orana inecek kadar rastgele örnekler."""
    orig = df[df[C.LABEL_COL] == C.NEGATIVE_LABEL]
    cg = df[df[C.LABEL_COL] == C.POSITIVE_LABEL]
    n_cg = int(round(cg_ratio * len(orig) / (1 - cg_ratio)))
    cg_sample = cg.sample(n=n_cg, random_state=seed)
    out = pd.concat([orig, cg_sample]).sort_values("review_id")
    return out.reset_index(drop=True)


def split_path(cg_ratio: float, seed: int) -> Path:
    return C.DATA_SPLITS / f"split_ratio{int(cg_ratio * 100):02d}_seed{seed}.csv"


def create_split(df: pd.DataFrame, cg_ratio: float = C.CG_RATIO,
                 seed: int = C.SEED, overwrite: bool = False) -> Path:
    """Seyreltir, stratified böler ve review_id + set bilgisini kaydeder.

    Bu fonksiyonu yalnızca 02 numaralı defter çalıştırır; çıkan CSV
    GitHub'a gönderilir.
    """
    path = split_path(cg_ratio, seed)
    if path.exists() and not overwrite:
        print(f"Zaten var, dokunulmadı: {path.name}")
        return path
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
    """Kaydedilmiş bölmeyi okur: (train_df, test_df, y_train, y_test)."""
    split = pd.read_csv(split_path(cg_ratio, seed))
    merged = df.merge(split, on="review_id", how="inner")
    train = merged[merged["set"] == "train"].drop(columns="set").reset_index(drop=True)
    test = merged[merged["set"] == "test"].drop(columns="set").reset_index(drop=True)
    to_y = lambda d: (d[C.LABEL_COL] == C.POSITIVE_LABEL).astype(int).to_numpy()
    return train, test, to_y(train), to_y(test)
