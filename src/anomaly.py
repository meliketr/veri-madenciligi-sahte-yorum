"""Etiketsiz şüphe skorları (8. adım, d3). Etiket hiçbir fonksiyona girmez.

Her fonksiyon: X_train ile fit eder, X_test'e skor verir.
Skor yönü: YÜKSEK = DAHA ŞÜPHELİ (src/evaluation.alarm_table ile aynı).
Ayarlar önceden sabit (report/kararlar.md, Karar 9.3); etiketle seçilmez.
"""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors

from src import config as C

N_NEIGHBORS = 20      # LOF ve tipiklik (sklearn varsayılanı; Breunig vd. 10–50)
IF_TREES = 300


def isolation_forest(X_train, X_test, seed: int = C.SEED):
    """Varsayım: sahte kalabalıktan uzakta; az bölmeyle yalnız kalır."""
    m = IsolationForest(n_estimators=IF_TREES, random_state=seed, n_jobs=-1)
    m.fit(X_train)
    return -m.score_samples(X_test)


def lof(X_train, X_test, k: int = N_NEIGHBORS):
    """Varsayım: sahte, komşularına göre seyrek bir bölgede."""
    m = LocalOutlierFactor(n_neighbors=k, novelty=True, n_jobs=-1)
    m.fit(X_train)
    return -m.score_samples(X_test)


def typicality(X_train, X_test, k: int = N_NEIGHBORS):
    """Varsayım (GLTR, Gehrmann vd. 2019): makine metni sıradan, kalabalığın
    ortasında. Skor = eğitimdeki en yakın k komşuya ortalama uzaklığın eksisi;
    yakın = şüpheli. Yön sonuçlardan önce sabitlendi (Karar 9.1)."""
    nn = NearestNeighbors(n_neighbors=k, n_jobs=-1).fit(X_train)
    dist, _ = nn.kneighbors(X_test)
    return -dist.mean(axis=1)


METHODS = {
    "Isolation Forest": isolation_forest,
    "LOF": lof,
    "Tipiklik (k-komşu)": typicality,
}


# ----------------------------------------------------------------------
# SONRADAN, KEŞİF AMAÇLI (Karar 9 · Sonuçlar). Ana tabloya girmez.
# Tanı: tipiklik uzun yorumları da "herkese yakın" buluyor (uzun metnin
# vektörü ortalamaya yakın düşer). Bu varyant skoru uzunluk çeyreğinin
# içinde standartlaştırır. Sonuçlar görüldükten sonra eklendi.
# ----------------------------------------------------------------------
def typicality_length_adjusted(X_train, X_test, n_words_train, n_words_test,
                               k: int = N_NEIGHBORS):
    """Tipiklik skoru, aynı uzunluk çeyreğindeki eğitim yorumlarına göre z-skoru.

    Çeyrek sınırları ve her çeyreğin ortalama/sapması yalnız TRAIN'den
    öğrenilir (eğitimde her yorumun kendisi komşu sayılmaz). Etiket girmez.
    """
    nn = NearestNeighbors(n_neighbors=k + 1, n_jobs=-1).fit(X_train)
    d_tr, _ = nn.kneighbors(X_train)
    s_tr = -d_tr[:, 1:].mean(axis=1)           # kendisi hariç k komşu
    d_te, _ = nn.kneighbors(X_test, n_neighbors=k)
    s_te = -d_te.mean(axis=1)
    edges = np.quantile(np.asarray(n_words_train), [0.25, 0.5, 0.75])
    q_tr = np.searchsorted(edges, np.asarray(n_words_train), side="right")
    q_te = np.searchsorted(edges, np.asarray(n_words_test), side="right")
    out = np.empty_like(s_te)
    for q in range(4):
        mu, sd = s_tr[q_tr == q].mean(), s_tr[q_tr == q].std()
        out[q_te == q] = (s_te[q_te == q] - mu) / sd
    return out
