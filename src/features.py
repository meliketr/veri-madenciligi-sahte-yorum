"""Öznitelikler ve sızıntısız boru hatları.

Kural: TF-IDF, SVD ve ölçekleyiciler yalnızca TRAIN'e fit edilir.
Bu yüzden hepsi sklearn Pipeline içinde döner. Pipeline'ı train'de
.fit(), test'te yalnızca .transform() / .predict() ile kullanın.
"""
import re
import string

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import Normalizer, StandardScaler

from src import config as C

_PUNCT = set(string.punctuation)
SURFACE_COLS = [
    "n_char", "n_word", "ort_kelime_uz", "noktalama_orani",
    "buyuk_harf_orani", "unlem_sayisi", "rakam_orani", "cumle_sayisi",
]


def surface_features(texts: pd.Series) -> pd.DataFrame:
    """İçeriğe bakmayan yüzeysel ölçüler (satır bazlı, sızıntı riski yok)."""
    t = texts.fillna("").astype(str)
    n_char = t.str.len()
    words = t.str.split()
    n_word = words.str.len()
    letters = t.str.count(r"[A-Za-z]")
    safe = lambda a, b: np.where(b > 0, a / np.maximum(b, 1), 0.0)
    return pd.DataFrame({
        "n_char": n_char,
        "n_word": n_word,
        "ort_kelime_uz": safe(t.str.replace(r"\s+", "", regex=True).str.len(), n_word),
        "noktalama_orani": safe(t.apply(lambda s: sum(ch in _PUNCT for ch in s)), n_char),
        "buyuk_harf_orani": safe(t.str.count(r"[A-Z]"), letters),
        "unlem_sayisi": t.str.count("!"),
        "rakam_orani": safe(t.str.count(r"\d"), n_char),
        "cumle_sayisi": t.apply(lambda s: max(1, len(re.findall(r"[.!?]+", s)))),
    }, index=texts.index)


def tfidf(**kw) -> TfidfVectorizer:
    """TF-IDF ayarları. Durak kelimeler (stop words) SİLİNMEZ.

    Görev konu değil üslup ayrımı (makine mi insan mı yazdı?); "very", "is",
    "even", "or" gibi işlev kelimeleri en güçlü sinyallerden. Çok sık
    kelimeleri hazır liste yerine max_df=0.95 (veriye göre) ve sublinear_tf
    bastırır. Gerekçe ve ölçüm: report/kararlar.md, Karar 5.
    """
    params = dict(ngram_range=(1, 2), min_df=3, max_df=0.95,
                  sublinear_tf=True, stop_words=None)
    params.update(kw)
    return TfidfVectorizer(**params)


def text_svd_pipeline(n_components: int = 100, seed: int = C.SEED, **tfidf_kw) -> Pipeline:
    """Metin -> TF-IDF -> SVD (yoğun, düşük boyut) -> L2 normalize.

    Anomali yöntemleri (IF, LOF) ve kümeleme için: seyrek binlerce
    boyutta mesafe anlamını yitirir, bu yüzden boyut indiriyoruz.
    """
    return Pipeline([
        ("tfidf", tfidf(**tfidf_kw)),
        ("svd", TruncatedSVD(n_components=n_components, random_state=seed)),
        ("norm", Normalizer()),
    ])


def surface_pipeline() -> Pipeline:
    """Yüzeysel ölçüler için ölçekleyici (train'e fit edilir)."""
    return Pipeline([("scale", StandardScaler())])


def combined_matrix(train: pd.DataFrame, test: pd.DataFrame,
                    n_components: int = 100, seed: int = C.SEED):
    """Metin-SVD + ölçeklenmiş yüzeysel ölçüler; yalnız train'e fit edilir.

    Dönüş: X_train, X_test (numpy) ve fit edilmiş dönüştürücüler.
    """
    txt = text_svd_pipeline(n_components, seed)
    srf = surface_pipeline()
    Xtr_t = txt.fit_transform(train[C.TEXT_COL])
    Xte_t = txt.transform(test[C.TEXT_COL])
    Xtr_s = srf.fit_transform(surface_features(train[C.TEXT_COL]))
    Xte_s = srf.transform(surface_features(test[C.TEXT_COL]))
    return (np.hstack([Xtr_t, Xtr_s]), np.hstack([Xte_t, Xte_s]),
            {"text": txt, "surface": srf})
