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
from sklearn.preprocessing import FunctionTransformer, Normalizer, StandardScaler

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


def _scale(X, w):
    return X * w


def surface_pipeline(weight: float = 1.0) -> Pipeline:
    """Yüzeysel ölçüler için ölçekleyici (train'e fit edilir).

    weight: standartlaştırmadan sonra her sütun bu sayıyla çarpılır.
    """
    steps = [("scale", StandardScaler())]
    if weight != 1.0:
        steps.append(("weight", FunctionTransformer(_scale, kw_args={"w": weight})))
    return Pipeline(steps)


# Yüzeysel bloğun toplam varyansını 1'e indiren katsayı (report/kararlar.md,
# Karar 9.2). Standartlaştırılmış 8 sütunun toplam varyansı 8; her sütunu c'ye
# bölünce toplam 8 / c^2 olur. 1 olması için c = sqrt(8). 1, L2 normalize
# edilmiş metin bloğunun toplam varyans tavanıdır. Veriden öğrenilmez.
SURFACE_WEIGHT = 1.0 / np.sqrt(len(SURFACE_COLS))


def combined_matrix(train: pd.DataFrame, test: pd.DataFrame,
                    n_components: int = 100, seed: int = C.SEED,
                    blocks: str = "ikisi"):
    """Anomali yöntemleri için temsil; dönüştürücüler yalnız train'e fit edilir.

    blocks:
      "ikisi"    -> metin-SVD + yüzeysel/sqrt(8): iki blok yaklaşık eşit ağırlıkta (ana)
      "metin"    -> yalnız metin-SVD
      "yuzeysel" -> yalnız standartlaştırılmış yüzeysel ölçüler

    Not: ilk sürümde yüzeysel blok ağırlıksız eklenmişti; uzaklığın %91'i
    yüzeysel bloktan geliyordu (H10 ölçek tuzağı, Karar 9.2).
    Dönüş: X_train, X_test (numpy) ve fit edilmiş dönüştürücüler.
    """
    if blocks not in ("ikisi", "metin", "yuzeysel"):
        raise ValueError(f"blocks: {blocks!r}")
    Xtr, Xte, fitted = [], [], {}
    if blocks in ("ikisi", "metin"):
        txt = text_svd_pipeline(n_components, seed)
        Xtr.append(txt.fit_transform(train[C.TEXT_COL]))
        Xte.append(txt.transform(test[C.TEXT_COL]))
        fitted["text"] = txt
    if blocks in ("ikisi", "yuzeysel"):
        srf = surface_pipeline(SURFACE_WEIGHT if blocks == "ikisi" else 1.0)
        Xtr.append(srf.fit_transform(surface_features(train[C.TEXT_COL])))
        Xte.append(srf.transform(surface_features(test[C.TEXT_COL])))
        fitted["surface"] = srf
    return np.hstack(Xtr), np.hstack(Xte), fitted


def common_word_share(train_texts: pd.Series, texts: pd.Series, top: int = 500) -> pd.Series:
    """Dil sadeliği (dolaylı ölçü, Karar 10.1): yorumdaki kelimelerin, EĞİTİMDE
    en sık geçen `top` kelimeden olma payı. Sözlük yalnız train'den öğrenilir.

    Kelime çeşitliliği (TTR) yerine bu: TTR uzunlukla ρ = −0,87, bu ölçü −0,21.
    Anadili bilgisi değildir; "sade kelimelerle yazılmış" demektir.
    """
    from collections import Counter
    tok = lambda s: s.fillna("").str.lower().str.findall(r"[a-z']+")
    cnt = Counter(w for t in tok(train_texts) for w in t)
    vocab = {w for w, _ in cnt.most_common(top)}
    return tok(texts).apply(lambda t: np.mean([w in vocab for w in t]) if t else np.nan)
