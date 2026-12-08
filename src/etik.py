"""9. adım (etik): yanlış alarm kime düşüyor? (report/kararlar.md, Karar 10)

Ayrı modül: src/evaluation.py'ye B bölümü de ekleme yapıyor; birleştirmede
çakışma olmasın diye bu fonksiyon burada.
"""
import numpy as np
import pandas as pd

from src import config as C

DISPARITY_RATIO = 1.25   # beşte dört kuralının tersi (1 / 0,8), Karar 10.3
MIN_REAL_IN_GROUP = 100


def yanlis_alarm_gruplara_gore(y_true, scores, groups, budget: float = C.CG_RATIO) -> pd.DataFrame:
    """Bütçe kadar alarm verilir; GERÇEK yorumlar arasında her grubun yanlış
    alarm oranı ve genel orana göre katı hesaplanır.

    y_true : 1 = sahte, 0 = gerçek    scores : yüksek = şüpheli
    groups : her test yorumunun grubu (aynı uzunlukta dizi)
    Dönüş sütunları: grup, gercek_N, yanlis_alarm, yanlis_alarm_orani,
    genel_orana_kat, az_ornek (gercek_N < 100).
    """
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, dtype=float)
    g = np.asarray(groups)
    k = max(1, int(round(budget * len(y))))
    alarm = np.zeros(len(y), bool)
    alarm[np.argsort(-s, kind="stable")[:k]] = True
    real = y == 0
    overall = alarm[real].mean()
    rows = []
    for grp in pd.unique(g[real]):
        m = real & (g == grp)
        rate = alarm[m].mean()
        rows.append({"grup": grp, "gercek_N": int(m.sum()),
                     "yanlis_alarm": int(alarm[m].sum()),
                     "yanlis_alarm_orani": round(rate, 4),
                     "genel_orana_kat": round(rate / overall, 2) if overall else np.nan,
                     "az_ornek": bool(m.sum() < MIN_REAL_IN_GROUP)})
    return pd.DataFrame(rows).sort_values("grup").reset_index(drop=True)
