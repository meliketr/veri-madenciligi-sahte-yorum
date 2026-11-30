"""Projenin tek ayar dosyası.

Bütün defterler sabitleri buradan okur. Bir değeri değiştirmeniz gerekirse
yalnızca burayı değiştirin ve gruba haber verin; böylece herkes aynı
seyreltme oranını, aynı seed'leri ve aynı bölmeyi kullanır.
"""
from pathlib import Path

# --- Yollar -------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_SPLITS = ROOT / "data" / "splits"
RESULTS_TABLES = ROOT / "results" / "tables"
RESULTS_FIGURES = ROOT / "results" / "figures"

# --- Veri kümesi --------------------------------------------------------
KAGGLE_DATASET = "mexwell/fake-reviews-dataset"
TEXT_COL = "text_"
LABEL_COL = "label"
POSITIVE_LABEL = "CG"   # bilgisayar üretimi (GPT-2) = "sahte"
NEGATIVE_LABEL = "OR"   # insan yazımı orijinal yorum

# --- d3: gerçekçi dengesizlik -----------------------------------------
# Seyreltilmiş verideki CG (sahte) oranı. Gerekçesi raporun 3. adımında.
CG_RATIO = 0.05
# Hassasiyet kontrolü için ikinci oran (opsiyonel)
CG_RATIO_ALT = 0.10

# --- Bölme ve tekrarlanabilirlik --------------------------------------
SEED = 42                      # ana deney
SEEDS = [42, 7, 123, 2024, 99] # seyreltmenin tekrarları (oynaklık ölçümü)
TEST_SIZE = 0.25
CV_FOLDS = 5

# --- Anomali tespiti: alarm bütçeleri ---------------------------------
# "En şüpheli %x'i incele" -> eşik etiketle değil, bütçeyle belirlenir.
ALARM_BUDGETS = [0.01, 0.02, 0.05, 0.10]

for _p in (DATA_RAW, DATA_SPLITS, RESULTS_TABLES, RESULTS_FIGURES):
    _p.mkdir(parents=True, exist_ok=True)
