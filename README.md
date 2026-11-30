# BSM 429 · d3 — Gerçekçi dengesizlikte etiketsiz sahte yorum tespiti

Veri: [Fake Reviews Dataset (Kaggle, mexwell)](https://www.kaggle.com/datasets/mexwell/fake-reviews-dataset)
— 40.432 yorum, `CG` (GPT-2 üretimi) / `OR` (insan yazımı), %50/%50.

## Klasör düzeni

```
bsm429-d3-sahte-yorum/
├── README.md
├── requirements.txt
├── .gitignore
├── src/                        # ORTAK kod — defterler buradan import eder
│   ├── config.py               # tüm sabitler: oran, seed'ler, alarm bütçeleri
│   ├── data.py                 # yükleme, eksik envanteri, seyreltme, SABİT bölme
│   ├── features.py             # yüzeysel ölçüler + sızıntısız Pipeline'lar
│   └── evaluation.py           # yakalanan ↔ yanlış alarm tablosu (ek çıktı)
├── notebooks/                  # her adım ayrı defter → her üye kendi defterinde
│   ├── 01_veri_anlayisi_eda.ipynb            Adım 2
│   ├── 02_on_isleme_ve_bolme.ipynb           Adım 3 (+ bölmeyi BİR KEZ üretir)
│   ├── 03_pivot_olap.ipynb                   Adım 4 (+ Power BI kaynağı)
│   ├── 04_siniflandirma_degerlendirme.ipynb  Adım 5, 6, 8b
│   ├── 05_kumeleme.ipynb                     Adım 7
│   ├── 06_anomali_tespiti.ipynb              Adım 8 (d3 vitrini)
│   └── 99_teslim_tam_akis.ipynb              TESLİM — Run all ile baştan sona
├── data/
│   ├── raw/                    # ham CSV — git'e GİRMEZ
│   └── splits/                 # review_id + train/test — git'e GİRER
├── results/
│   ├── tables/                 # ek çıktı tablosu, Power BI kaynağı
│   └── figures/                # rapora girecek grafikler
├── powerbi/                    # .pbix
├── report/                     # PDF rapor
└── presentation/               # sunum
```

## Üç kural

1. **Bölme bir kez üretilir.** `02` defteri seyreltip böler ve `data/splits/` altına
   kaydeder. Diğer bütün defterler `D.load_split(df)` ile aynı dosyayı okur.
   Böylece IF, LOF ve etiketli model **aynı test kümesinde** ölçülür.
2. **Fit yalnızca train'de.** TF-IDF / SVD / ölçekleyici `src/features.py` içindeki
   Pipeline'larla train'e fit edilir, test'e yalnız `transform` uygulanır.
3. **Herkes kendi defterinde çalışır.** Aynı `.ipynb`'yi iki kişi aynı anda düzenlemez
   (defter çakışmaları elle çözülemez). Ortak fonksiyon gerekiyorsa `src/` içine eklenir.

## Colab ile çalışma

**Kurulum (bir kez, grup lideri):**
1. Repo: `meliketr/veri-madenciligi-sahte-yorum` — diğer üyeleri
   *Settings → Collaborators* ile ekleyin.
2. Defterlerin ilk hücresindeki `REPO_URL` bu repoya ayarlı (`meliketr/veri-madenciligi-sahte-yorum`).
   Repo **private** ise klonlamak için token gerekir; en kolayı repoyu public yapmak.

**Defter açmak:** Colab → *Dosya → Not defteri aç → GitHub* → repo → defter.
İlk hücre repoyu klonlar, `requirements.txt`'i kurar, `src`'yi içe aktarır.
Veri ilk seferde `kagglehub` ile otomatik iner.

**Defteri kaydetmek:** Colab → *Dosya → GitHub'a kopya kaydet* → aynı repo,
aynı yol, açıklayıcı bir commit mesajı.

**Defter dışı dosyaları göndermek** (`data/splits/*.csv`, `results/tables/*.csv`):
Colab'ın sol panelinden indirip GitHub web arayüzünde *Add file → Upload files*
ile ilgili klasöre yükleyin.

## Adım → dosya eşlemesi

| Adım | Nerede |
|---|---|
| 1 İş problemi | `report/` |
| 2 Veri anlayışı | `01` |
| 3 Ön işleme, seyreltme, bölme | `02` |
| 4 Pivot / OLAP | `03` + `powerbi/` |
| 5 Sınıflandırma · 6 Değerlendirme · 8b Metin | `04` |
| 7 Kümeleme | `05` |
| 8 Anomali (d3) + ek çıktı | `06` → `results/tables/ek_cikti_alarm_tablosu.csv` |
| 9 Etik · 10 Sunum | `report/`, `presentation/` |
| Teslim defteri | `99` |

## İş bölümü

| Üye | Adımlar |
|---|---|
| … | 1, 2, 4, Power BI |
| … | 3, 5, 6 |
| … | 7, 8, 8b |
| Ortak | 9, 10 |
