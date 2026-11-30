"""d3 ek çıktısı: yakalanan sahte <-> yanlış alarm tablosu.

Skor yönü: YÜKSEK skor = DAHA ŞÜPHELİ. (IsolationForest/LOF'un
score_samples çıktısı tersidir; onları -1 ile çarpıp verin.)
Eşik etiketle değil alarm bütçesiyle seçilir: en şüpheli %x incelenir.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src import config as C


def alarm_table(y_true, scores, method: str, uses_label: bool,
                budgets=C.ALARM_BUDGETS) -> pd.DataFrame:
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, dtype=float)
    n, pos = len(y), int(y.sum())
    order = np.argsort(-s, kind="stable")
    rows = []
    for b in budgets:
        k = max(1, int(round(b * n)))
        caught = int(y[order[:k]].sum())
        expected_random = k * pos / n
        rows.append({
            "yontem": method,
            "etiket_kullanir": "Evet" if uses_label else "Hayır",
            "alarm_butcesi": f"%{b * 100:g}",
            "alarm_N": k,
            "yakalanan_sahte": caught,
            "yanlis_alarm": k - caught,
            "precision": round(caught / k, 4),
            "recall": round(caught / pos, 4) if pos else np.nan,
            "rastgele_beklenen": round(expected_random, 1),
            "rastgeleye_gore_kat": round(caught / expected_random, 2) if expected_random else np.nan,
            "PR_AUC": round(average_precision_score(y, s), 4),
        })
    return pd.DataFrame(rows)


def random_baseline(y_true, seed: int = C.SEED) -> pd.DataFrame:
    """Rastgele skor taban çizgisi (beklenen değer sütunu zaten tabloda)."""
    rng = np.random.default_rng(seed)
    return alarm_table(y_true, rng.random(len(y_true)), "Rastgele", False)
