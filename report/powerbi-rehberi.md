# Power BI rehberi · Adım 4 (OLAP küpü)

Bu rehber, `03` defterinin ürettiği yıldız şemasını Power BI Desktop'ta küpe çevirir. Sonuç: `powerbi/bsm429_d3_olap.pbix`.
Tasarımın gerekçeleri: `report/kararlar.md`, Karar 7.

> **Power BI Desktop yalnız Windows'ta çalışır.** Ücretsizdir, Microsoft Store'dan kurulur.

---

## 0. Hazırlık

1. Repoyu Windows bilgisayara indir (GitHub → *Code → Download ZIP* ya da `git clone`) ve `sena/a-bolumu` branch'ine geç.
2. Gerekli dosyalar `results/tables/powerbi/` klasöründe:

| Dosya | Satır | Ne? |
|---|---|---|
| `olgu_yorum.csv` | 40.375 | Olgu tablosu: bir satır = bir yorum |
| `boyut_kategori.csv` | 10 | Kategori → ürün ailesi |
| `boyut_puan.csv` | 5 | Puan → puan grubu |
| `boyut_uzunluk.csv` | 4 | Uzunluk dilimleri (kısa · orta · uzun · çok uzun) |
| `boyut_etiket.csv` | 2 | CG / OR |

Dosyalar yoksa ya da eskiyse `03` defterini baştan çalıştır; son hücre bu dosyaları yeniden yazar.

---

## 1. Verileri yükle

1. *Giriş → Veri al → Metin/CSV.* Beş dosyayı tek tek seç.
2. Her önizlemede **Dosya Kaynağı: 65001: Unicode (UTF-8)** olduğundan emin ol. Türkçe karakterler (ı, ş, ü) bozuk görünüyorsa bu ayar yanlıştır.
3. *Yükle*'ye bas (*Verileri dönüştür*'e gerek yok).
4. Veri türlerini kontrol et (*Tablo görünümü*):
   - `olgu_yorum`: `review_id`, `kategori_id`, `puan`, `uzunluk_id`, `sahte_mi`, `kelime_sayisi`, `unlem_sayisi` → **Tam sayı**; `etiket`, `unlem_var` → **Metin**.
   - Boyutlarda anahtar sütunlar (`kategori_id`, `puan`, `uzunluk_id`) **Tam sayı**, `etiket` **Metin**.

**Neden metin sütunu yok?** Power BI'ın yorum metnine ihtiyacı yok; 15 MB'lık metin dosyayı şişirir, hiçbir görsel onu kullanmaz.

---

## 2. Yıldız şemasını bağla (Model görünümü)

Sol kenardaki *Model görünümü*'ne geç. Power BI ilişkileri kendisi önerebilir; aşağıdakilerle birebir aynı olduğunu kontrol et, değilse elle kur (sütunu sürükleyip diğerinin üstüne bırak):

| Olgu sütunu | → | Boyut sütunu | Kardinalite | Filtre yönü |
|---|---|---|---|---|
| `olgu_yorum[kategori_id]` | → | `boyut_kategori[kategori_id]` | Çok-bir (*:1) | Tek |
| `olgu_yorum[puan]` | → | `boyut_puan[puan]` | Çok-bir (*:1) | Tek |
| `olgu_yorum[uzunluk_id]` | → | `boyut_uzunluk[uzunluk_id]` | Çok-bir (*:1) | Tek |
| `olgu_yorum[etiket]` | → | `boyut_etiket[etiket]` | Çok-bir (*:1) | Tek |

**Kontrol:** Ortada `olgu_yorum`, çevresinde dört boyut; boyutlar birbirine bağlı değil. Bu bir **yıldız şeması** (H04): her boyut olguya tek adımda bağlanıyor.

**Neden filtre yönü tek?** Filtre boyuttan olguya akar ("yalnız Medya" → Medya yorumları). Çift yön, boyutlar arasında beklenmedik filtreler yaratır; yıldız şemasında gerek yok.

---

## 3. Sıralama ve hiyerarşiler

### Sıralama
Power BI metinleri alfabetik sıralar ("çok uzun, kısa, orta, uzun"). Doğal sırayı ver:
- `boyut_uzunluk[uzunluk_dilimi]` seç → *Sütun araçları → Sütuna göre sırala → `uzunluk_id`*.
- `boyut_puan[puan_grubu]` seç → *Sütuna göre sırala → `puan_grubu_sira`*.

### Hiyerarşiler (roll-up / drill-down için)
- **Kategori hiyerarşisi:** *Veri* bölmesinde `boyut_kategori[urun_ailesi]` → sağ tık → *Hiyerarşi oluştur*. Oluşan hiyerarşiye `kategori_kisa` sütununu sürükle. Ad: **Ürün hiyerarşisi** (ürün ailesi → kategori).
- **Puan hiyerarşisi:** `boyut_puan[puan_grubu]` → *Hiyerarşi oluştur* → `puan`'ı ekle. Ad: **Puan hiyerarşisi** (puan grubu → puan).

---

## 4. Ölçüler (DAX)

`olgu_yorum` tablosunu seç → *Giriş → Yeni ölçü*. Dört ölçü:

```DAX
Yorum Sayısı = COUNTROWS ( olgu_yorum )

Sahte Sayısı = SUM ( olgu_yorum[sahte_mi] )

Sahte Payı = DIVIDE ( [Sahte Sayısı], [Yorum Sayısı] )

Ortalama Kelime = AVERAGE ( olgu_yorum[kelime_sayisi] )
```

- `Sahte Payı`'nı seç → *Ölçü araçları → Biçim: Yüzde*, 1 ondalık.
- **Neden ölçü, neden sütun değil?** Sahte payı toplanamaz (iki %50 toplamı %100 değildir). Her görselde, o hücredeki yorumlardan yeniden hesaplanmalı. Ölçü tam olarak bunu yapar.

---

## 5. Rapor sayfaları

### Sayfa 1 · Genel bakış
1. **Kartlar:** `Yorum Sayısı` (40.375) ve `Sahte Payı` (%49,9).
2. **Kümelenmiş sütun grafiği:** X ekseni `boyut_uzunluk[uzunluk_dilimi]`, Y ekseni `Sahte Payı`, gösterge `olgu_yorum[unlem_var]`.
   - *Analiz* bölmesi → *Sabit çizgi* → değer **0,5**, ad "taban %50", kesikli gri.
   - Bu grafik defterdeki `03_uzunluk_unlem.png` ile aynı olmalı.
3. **Dilimleyiciler** (üstte tek satır): `urun_ailesi`, `puan_grubu`.

### Sayfa 2 · Roll-up ve drill-down
1. **Matris:** Satırlar **Ürün hiyerarşisi**, sütunlar `uzunluk_dilimi`, değer `Sahte Payı`.
2. *Koşullu biçimlendirme → Arka plan rengi → Renk ölçeği:* **Iraksak**: en düşük mavi, **orta değer 0,5 gri**, en yüksek turuncu. Merkez %50 olmalı, çünkü taban çizgisi o.
3. **Roll-up:** matris ürün ailesi düzeyinde açılır (4 satır).
4. **Drill-down:** matrisin üstündeki çift ok (*Hiyerarşide bir sonraki düzeye genişlet*) ya da satır başındaki **+** ile kategoriye in.
5. Sunumda göstereceğin hikâye: *roll-up'ta "kısa" sütunu turuncu (anormallik) → drill-down'da Kindle Store en koyu (%64,4).*

### Sayfa 3 · Slice ve dice
1. Sayfa 2'deki matrisi kopyala.
2. **Slice:** `unlem_var` dilimleyicisi ekle, yalnız **var** seç. Seçim tek boyutta → slice. Bütün hücreler %50'nin altına düşmeli.
3. **Dice:** `urun_ailesi` = **Medya** ve `uzunluk_dilimi` = **kısa** seç. Seçim iki boyutta → dice (H04).

---

## 6. Kontrol: defterle aynı sayılar çıkmalı

Power BI'daki sayılar `03` defteriyle birebir aynı olmalı. Farklıysa ilişkiler ya da veri türleri yanlıştır.

| Görünüm | Beklenen |
|---|---|
| Bütün veri | 40.375 yorum, sahte payı %49,9 |
| Ürün ailesi (roll-up) | Elektronik %49,9 · Ev ve yapı %50,0 · Medya %50,0 · Yaşam %49,9 |
| Puan grubu | olumsuz %49,1 · nötr %51,5 · olumlu %49,9 |
| Uzunluk | kısa %58,3 · orta %47,8 · uzun %47,7 · çok uzun %45,2 |
| Ünlem | var %39,0 · yok %52,6 |
| Drill-down, kısa × kategori | Kindle Store %64,4 (en yüksek) · Toys and Games %56,5 (en düşük) |
| Slice, ünlem = var | kısa %48,0 · orta %33,1 · uzun %35,4 · çok uzun %39,6 |
| Dice, Medya × kısa | Books %60,2 (859) · Kindle Store %64,4 (702) · Movies and TV %58,7 (986) |

---

## 7. Kaydet

*Dosya → Farklı kaydet →* `powerbi/bsm429_d3_olap.pbix`. Dosyayı repoya ekle (GitHub web arayüzünde *Add file → Upload files*, `powerbi/` klasörüne) ya da `git` ile commit et.
