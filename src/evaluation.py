"""d3 ek çıktısı: yakalanan sahte <-> yanlış alarm tablosu.

Skor yönü: YÜKSEK skor = DAHA ŞÜPHELİ. (IsolationForest/LOF'un
score_samples çıktısı tersidir; onları -1 ile çarpıp verin.)
Eşik etiketle değil alarm bütçesiyle seçilir: en şüpheli %x incelenir.
"""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, f1_score, make_scorer,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_validate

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

# ======================================================================
# B) Etiketli modellerin değerlendirmesi
# ======================================================================
METRIC_ORDER = ["PR_AUC", "ROC_AUC", "kesinlik", "duyarlilik", "F1", "dogruluk"]

_SCORERS = {
    "PR_AUC": "average_precision",
    "ROC_AUC": "roc_auc",
    # "Hepsi gerçek" modeli hiç sahte demez -> kesinlik 0/0 = tanımsız (H9).
    # Hata vermesin diye 0 yazılır; raporda bunun "tanımsız" olduğu söylenir.
    "kesinlik": make_scorer(precision_score, zero_division=0),
    "duyarlilik": make_scorer(recall_score, zero_division=0),
    "F1": make_scorer(f1_score, zero_division=0),
    "dogruluk": "accuracy",
}
def cv_folds(seed: int = C.SEED) -> StratifiedKFold:
    """Tabakalı k-kat: her katta sahte oranı (%13) korunur.

    Neden tabakalı? Dengesiz veride düz bölmede bir katta çok az sahte
    kalabilir; skor şansa bağlanır (H9: "dengesiz veride şart").
    Neden shuffle + sabit seed? Bölme dosyası review_id'ye göre sıralı;
    karıştırmadan katlar sıralı parçalar olurdu. Seed sonucu tekrarlanabilir kılar.
    """
    return StratifiedKFold(n_splits=C.CV_FOLDS, shuffle=True, random_state=seed)

def cv_evaluate(model, X, y, name: str, note: str = "",
                seed: int = C.SEED) -> pd.DataFrame:
    """Modeli EĞİTİM kümesi içinde tabakalı k-kat çapraz doğrulamayla ölçer.

    Parametreler
    ------------
    model : sklearn Pipeline ya da tahminci. Her katta sıfırdan fit edilir;
            TF-IDF / ölçekleyici yalnız o katın eğitim kısmını görür.
    X, y  : YALNIZ eğitim kümesi (train[C.TEXT_COL], y_train). Test buraya girmez.
    name  : tablodaki model adı.
    note  : kısa açıklama (ör. "TF-IDF + LogReg, C=1").

    Dönüş: tek satırlık DataFrame. Her ölçüt için
      <ölçüt>          -> doğrulama katlarının ortalaması
      <ölçüt>_std      -> doğrulama katlarının standart sapması
      <ölçüt>_egitim   -> eğitim katlarının ortalaması
    ve PR_AUC_fark = eğitim − doğrulama (büyükse aşırı öğrenme, H9 teşhisi).
    """
    r = cross_validate(model, X, y, cv=cv_folds(seed), scoring=_SCORERS,
                       return_train_score=True, n_jobs=-1)
    row = {"model": name, "not": note}
    for m in METRIC_ORDER:
        row[m] = r[f"test_{m}"].mean()
        row[f"{m}_std"] = r[f"test_{m}"].std()
        row[f"{m}_egitim"] = r[f"train_{m}"].mean()
    row["PR_AUC_fark"] = row["PR_AUC_egitim"] - row["PR_AUC"]
    row["sure_sn"] = (r["fit_time"] + r["score_time"]).mean()
    return pd.DataFrame([row])


def baselines(X, y, seed: int = C.SEED) -> pd.DataFrame:
    """İki taban model; her gerçek model bunlarla karşılaştırılır (H1, H9).

    - "Hepsi gerçek": herkese çoğunluk sınıfını (OR) söyler. %13 oranda
      doğruluğu ≈ %87 çıkar ama tek bir sahte bulmaz. Doğruluğun neden
      ana ölçüt olamayacağının kanıtı.
    - "Rastgele": sınıf oranına göre rastgele tahmin. PR-AUC beklentisi ≈
      sahte oranı. "Model rastgeleyi geçiyor mu?" sorusunun tabanı (Karar 3).
    """
    dummies = {
        "Taban: hepsi gerçek": DummyClassifier(strategy="most_frequent"),
        "Taban: rastgele": DummyClassifier(strategy="stratified", random_state=seed),
    }
    return pd.concat([cv_evaluate(m, X, y, ad, note="öğrenmeyen model", seed=seed)
                      for ad, m in dummies.items()], ignore_index=True)


def results_table(rows, filename: str = "model_karsilastirma_cv.csv",
                  save: bool = True) -> pd.DataFrame:
    """cv_evaluate / baselines satırlarını tek tabloda birleştirir.

    Tablo PR_AUC'ye göre sıralanır ve results/tables/ altına kaydedilir.
    Bu CSV hem rapora hem Power BI'a gider; böylece bütün modeller tek
    kaynaktan, aynı katlarla ölçülmüş olur.
    """
    df = pd.concat(rows, ignore_index=True)
    df = df.sort_values("PR_AUC", ascending=False).reset_index(drop=True)
    if save:
        df.to_csv(C.RESULTS_TABLES / filename, index=False)
    return df


def pretty_table(df: pd.DataFrame, digits: int = 3) -> pd.DataFrame:
    """Rapor için kısa görünüm: her ölçüt "ortalama ± sapma" metni.

    PR_AUC için eğitim skoru ve fark da gösterilir (eğitim ↔ doğrulama
    birlikte; H6). Kaydedilen CSV'de sayılar ayrı sütunlarda kalır.
    """
    out = df[["model"]].copy()
    for m in METRIC_ORDER:
        out[m] = [f"{a:.{digits}f} ± {s:.{digits}f}"
                  for a, s in zip(df[m], df[f"{m}_std"])]
    out["PR_AUC (eğitim)"] = df["PR_AUC_egitim"].round(digits)
    out["fark"] = df["PR_AUC_fark"].round(digits)
    return out


def test_evaluate(y_true, scores, name: str, threshold: float = 0.5,
                  budget: float | None = None):
    """SEÇİLEN modeli test kümesinde BİR KEZ ölçer.

    Bu fonksiyon model seçimi ve ayarlar bittikten sonra, rapora girecek
    son modeller için çağrılır. Sonucuna bakıp model/ayar değiştirilmez;
    değiştirilirse test "görülmemiş veri" olmaktan çıkar (H9, slayt 27).

    Eşik iki yoldan verilir:
      threshold : olasılık eşiği (varsayılan 0,5 = "iki hata eşit pahalı"
                  varsayımı; H9).
      budget    : alarm bütçesi (ör. 0.13). Verilirse eşik, en şüpheli %x
                  yorum "sahte" sayılacak biçimde skorlardan belirlenir;
                  etiketsiz yöntemlerle aynı koşul (Karar 2).

    Dönüş: (ölçüt satırı DataFrame, karışıklık matrisi DataFrame)
    Matris düzeni derstekiyle aynı: satır = gerçek, sütun = tahmin,
    sol üst = DP (sahte, sahte denmiş). (sklearn'ün varsayılanı tersidir; H9.)
    """
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, dtype=float)
    if budget is not None:
        k = max(1, int(round(budget * len(s))))
        pred = np.zeros(len(s), dtype=int)
        pred[np.argsort(-s, kind="stable")[:k]] = 1
        esik = f"bütçe %{budget * 100:g}"
    else:
        pred = (s >= threshold).astype(int)
        esik = f"olasılık ≥ {threshold}"

    cm = confusion_matrix(y, pred, labels=[1, 0])
    cm_df = pd.DataFrame(cm, index=["Gerçek: sahte (CG)", "Gerçek: gerçek (OR)"],
                         columns=["Tahmin: sahte", "Tahmin: gerçek"])
    (dp, yn), (yp, dn) = cm
    row = pd.DataFrame([{
        "model": name, "esik": esik,
        "PR_AUC": average_precision_score(y, s),
        "ROC_AUC": roc_auc_score(y, s),
        "kesinlik": precision_score(y, pred, zero_division=0),
        "duyarlilik": recall_score(y, pred, zero_division=0),
        "F1": f1_score(y, pred, zero_division=0),
        "dogruluk": accuracy_score(y, pred),
        "DP": dp, "YN_kacan_sahte": yn, "YP_yanlis_alarm": yp, "DN": dn,
    }])
    return row, cm_df
