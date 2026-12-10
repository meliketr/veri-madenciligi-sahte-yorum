# d3 karar kaydı

BSM 429 Veri Madenciliği · Dönem projesi d3. Jüri ve sunum için: her kararın nedeni ve nasıl verildiği.

Her karar şu düzenle yazıldı: **ne karar verdik · neden · nasıl karar verdik · neyi seçmedik · jüri sorarsa.**
Kararların hepsi **sonuçlar görülmeden önce** verildi (2026-12-02/03). Bu önemli: sonuca bakıp eşik ya da oran seçmek, testte ayar yapmanın gizli hâlidir.

---

## Karar 1 · Seyreltilmiş verideki sahte oranı: ana oran %13, duyarlılık %5

**Ne karar verdik?**
- Gerçek (OR) yorumların hepsi kalır, sahteler (CG) örneklenir.
- Ana deneyde sahte oranı **%13** (20.216 · 0,13 / 0,87 ≈ **3.021 sahte**).
- Duyarlılık analizi olarak **%5** (≈ 1.064 sahte), "zor senaryo".

**Neden?**
- Veri %50/%50 dengeli, ama gerçek hayatta sahte yorumlar azınlıktır. d3, oranı bizim seçip gerekçelendirmemizi istiyor.
- Ciddi kaynakların çoğu **%11–16** aralığında:

| Kaynak | Tahmin | Not |
|---|---|---|
| İngiltere Ticaret Bakanlığı (DBT / Alma Economics, 2023) | %11–15 | Ev-mutfak, elektronik, spor ürünleri. Kategoriler bizim veriye çok benziyor. Model tahmini. |
| YelpChi (Mukherjee vd. 2013) | %13,23 filtrelenmiş | Literatürün standart veri kümelerinden biri |
| Luca & Zervas (Harvard) | %16 filtrelenmiş | Yazarlara göre alt sınır; restoran yorumları |
| CHEQ (2021) | %4 | Zayıf: bir firmanın, platform beyanlarına dayanan tahmini |

- %13, DBT aralığının ortası ve YelpChi'ye çok yakın. En iyi kaynaklı sayı bu.

**Nasıl karar verdik?**
1. Repoda oran %5 olarak hazırdı ama gerekçesi yazılmamıştı. Bunu fark ettik.
2. Literatürü taradık, ciddi kaynakların %11–16'da toplandığını gördük.
3. %5'in gerçekçi değil fazla düşük kaldığına karar verdik. Ana oranı %13'e çektik.
4. %5'i atmadık. Daha zor koşulda yöntemlerin ne yaptığını göstermek için duyarlılık analizi olarak tuttuk.

**Neyi seçmedik, neden?**
- **%5'i ana oran yapmak:** Dayanağı yalnız zayıf bir firma tahmini (%4).
- **%30 gibi yüksek oranlar:** Yöntemi belirsiz tahminlere dayanıyor. Ayrıca bu kadar yüksek bir oranda sahteler artık "azınlık" değil, d3'ün sorusu zayıflar.
- **Tek oran kullanmak:** Gerçek oranı kimse kesin bilmiyor. İki oranla sonucun orana ne kadar duyarlı olduğunu gösteriyoruz.

**Jüri sorarsa:**
- *"Gerçek oran %13 mü?"* Bilinmiyor. %13, en güvenilir tahminlerin ortası. %5 duyarlılık analiziyle sonucun orana bağlılığını gösteriyoruz.
- *"Bu kaynaklar bizim veriye uyuyor mu?"* Tam uymuyor. O tahminler çoğunlukla insanların yazdığı ücretli sahte yorumlar için. Bizim verideki sahteler GPT-2 üretimi. Makine üretimi yorumların gerçek oranı için kaynak bulamadık. Bu "neye güvenmiyoruz" bölümünde.
- *"Seyreltmede etiketi kullandınız, bu sızıntı değil mi?"* Değil. Etiket yalnız hangi satırların deneyde kalacağını seçmek için kullanılıyor; modele girdi olarak verilmiyor. Gerçek dünyayı taklit eden bir veri kurulumu bu.
- *"Hangi sahteleri seçtiğiniz sonucu değiştirmez mi?"* Değiştirebilir. Bu yüzden seyreltmeyi 5 farklı seed ile tekrarlayıp ortalama ± standart sapma veriyoruz.

- **Uygulama (2026-12-03):** İki oran da aynı 5 seed ile (`C.SEEDS` = 42, 7, 123, 2024, 99) seyreltilip bölünür; sonuçlar ortalama ± standart sapma verilir. Neden: %5'te testte yalnız ≈266 sahte var (%13'te ≈755); tek seed'in sonucu şanstan etkilenebilirdi ve iki oran aynı koşulda karşılaştırılamazdı.

---

## Karar 2 · Alarm bütçesi: ana bütçe %13 (sahte oranına eşit)

**Ne karar verdik?**
- Etiketsiz yöntemler her yoruma bir şüphe skoru verir. En şüpheli **%13** yorum "alarm" olarak işaretlenir.
- Repodaki %1, %2, %5 ve %10 bütçeleri de tabloda kalır: "Moderasyon kapasitesi daha düşük olsaydı ne olurdu?"

**Neden?**
- Bütçe sahte oranına eşit olunca kusursuz bir model bütün sahteleri yakalayabilir. Yöntemleri adil bir koşulda karşılaştırmış oluruz.
- Aykırı değer tespitinde yaygın değerlendirme de böyle yapılıyor: gerçek aykırı sayısı kadar kayıt seçilip bu kayıtlarda kesinliğe bakılıyor.
- Gerçek bir platformda bu sayıyı moderasyon kapasitesi belirler. Biz kapasiteyi bilmediğimiz için bunu bir varsayım olarak yazıyoruz.

**Nasıl karar verdik?**
- Eşik için iki yol vardı:
  1. Etiketlere bakarak en iyi eşiği seçmek.
  2. Eşiği etiketten bağımsız bir bütçeyle belirlemek.
- Birinci yol etiketi dolaylı kullanır. O zaman yöntem artık "etiketsiz" sayılmaz. İkinci yolu seçtik.

**Neyi seçmedik, neden?**
- **`contamination` değerini gerçek orana eşitlemek:** Bu, etiket bilgisini modele sızdırmak olur. Gerçek hayatta oranı bilmiyoruz.
- **Eşiği test sonuçlarına bakarak ayarlamak:** Sızıntı.

**Jüri sorarsa:**
- *"%13 bütçe de etiketten gelmiyor mu?"* Bütçe, literatürden seçtiğimiz oranla aynı sayı; veriden okunmadı. Gerçek uygulamada bu sayıyı moderasyon kapasitesi belirlerdi. Kapasite farklı olsaydı ne olacağını diğer bütçelerle gösteriyoruz.

---

## Karar 3 · Başarı ölçütü

**Ne karar verdik?**
%13 alarm bütçesinde:
1. **En az:** Etiketsiz yöntem **bütün seed'lerde rastgele seçimi geçmeli** (lift > 1).
2. **Hedef:** Etiketsiz yöntem, **etiketli modelin yakaladığı sahtelerin en az yarısını** yakalamalı.

**Neden?**
- d3'ün kendi sorusu şu: "Etiketsiz yöntem etiketliye ne kadar yaklaşabiliyor?" Ölçütümüz bu soruya doğrudan bir sayı veriyor.
- Taban rastgele seçim. Rastgeleyi geçemeyen yöntem hiçbir işe yaramaz.
- "Yarısı" bir iş kararı. Gerekçesi: etiket toplamanın maliyetine girmeden, etiketli çözümün faydasının yarısını almak.

**Nasıl karar verdik?**
1. İlk taslakta "lift ≥ 3" vardı. Bu sayı H01'deki telekom örneğinden gelmişti; sahte yorum için ayarlanmış değildi. Kaynağı yoktu.
2. Literatürde bu veriyle dengesiz ve etiketsiz bir kurulum yapan, kullanabileceğimiz bir eşik veren çalışma bulamadık.
3. Sabit bir lift sayısının oranlar arasında aynı zorlukta olmadığını gördük. Ulaşılabilecek en yüksek lift 1/p:
   - %13'te ≈ **7,7 kat**
   - %5'te **20 kat**
   Yani "3 kat" %13'te zor bir hedefken %5'te kolay olur.
4. Bu yüzden sabit bir sayı yerine iki göreli referans seçtik: rastgele (taban) ve etiketli model (tavana yakın).

**Neyi seçmedik, neden?**
- **Sabit "lift ≥ 3":** Kaynaksız ve orana göre zorluğu değişiyor.
- **Doğruluk (accuracy):** %13 oranda "hepsi gerçek" diyen model %87 doğruluk alır. Dengesiz veride anlamsız.

**Jüri sorarsa:**
- *"Neden yarısı, neden %40 ya da %70 değil?"* Bu bir iş kararı, veriden çıkmadı. Sonuçları görmeden önce yazdık. Tabloda gerçek oranı da veriyoruz; okuyan başka bir eşikle de yorumlayabilir.
- *"Ölçüt tutmazsa?"* Bunu dürüstçe bir bulgu olarak raporlarız. Yönerge de dürüst düşük sonucun şişirilmiş yüksek sonuçtan daha çok puan aldığını söylüyor.

---

## Karar 4 · Metin temizliği ve satır eleme (bölmeden önce)

**Ne karar verdik?** Sırasıyla:
1. **HTML temizliği:** HTML etiketleri ve `&nbsp;` gibi kodlar çıkarılır, satır silinmez (228 metin değişti).
2. **"Yorum değil" silme:** Temizlenmiş metinde harf içeren kelime sayısı 3'ten azsa satır silinir (30 satır, hepsi CG).
3. **Mükerrer silme:** Temizlenmiş metin birebir aynıysa ilk satır tutulur (27 satır: 26 CG, 1 OR).

Sonuç: 40.432 → 40.375 satır.

**Neden?**
- HTML'li 200 metnin çoğu gerçek yorum: etiket çıkınca medyan 136 kelime kalıyor. Bu yüzden silmedik, temizledik.
- HTML'in 151'i OR, 49'u CG. Bırakılsaydı model "HTML varsa gerçektir" kuralını, yani sahteyi değil sayfa kazıma izini öğrenirdi.
- 28 CG metin yalnız HTML'den oluşuyordu (GPT-2 yorum yerine sayfa kodu üretmiş). "Well……" ve ". ." da yorum değil.
- Aynı metin hem eğitime hem teste düşerse model cevabı ezberler: sızıntı.

**Nasıl karar verdik?**
- 3'ten az harfli kelimesi olan 30 metnin hepsine tek tek baktık; hiçbiri yorum değil.
- 3 kelimelik en kısa metin "Nice elegant watch" gerçek bir yorum, tutulur. Eşik 5 olsaydı "I replaced an older" ve "Nice elegant watch" da giderdi.
- HTML çıkınca yeni mükerrerler ortaya çıktığı için mükerrer kontrolünü en sona koyduk.

**Neyi seçmedik, neden?**
- **HTML'li metinleri silmek:** Çoğu gerçek yorum, bilgi kaybı olurdu.
- **HTML'i bırakmak:** Sahteyi değil platform izini öğreten bir sinyal.
- **Uzun yorumları (1,5·ÇAA aykırıları) silmek:** Hata değil, gerçek bir uç. d3'te aykırılık aranan sinyal olabilir.

**Jüri sorarsa:**
- *"Bölmeden önce yapmak sızıntı değil mi?"* Değil. Üç işlem de satır bazlı, sütun istatistiği kullanmıyor (H03).
- *"Etiketi kullandınız mı?"* Hayır, kural yalnız metne bakıyor. Silinenlerin neredeyse hepsinin CG çıkması bir sonuç.
- *"Kolay sahteleri silip işi zorlaştırmadınız mı?"* Biraz, evet; bunu bir sınır olarak yazıyoruz. Ama bu 30 metinde yorum yok, yalnız üretim kalıntısı var.

---

## Karar 5 · Durak kelimeler (stop words) silinmiyor

**Ne karar verdik?** TF-IDF'te `stop_words="english"` kaldırıldı (`stop_words=None`). Durak kelimeler modele girer. Bu temsil hem etiketli modellerde hem etiketsiz yöntemlerde (SVD → IF / LOF) kullanılıyor.

**Stop words nedir, neden genelde silinir?**
- Çok sık geçen ama tek başına az anlam taşıyan kelimeler: *the, is, very, not, it, my…* (sklearn listesinde 318 kelime).
- Genelde iki gerekçeyle silinir:
  1. **Gürültüyü azaltmak.** Görev konu odaklıysa ("bu yorum hangi ürün hakkında?") *the* ya da *is* bir şey söylemez.
  2. **Boyutu küçültmek.** Daha az sütun, daha hızlı eğitim.
- Yani silme kararı, görevin *konu* odaklı olduğu varsayımına dayanır.

**Neden bizde silinmiyor?**
- Bizim görev konu değil, **üslup** ayrımı: metni makine mi, insan mı yazdı?
- Üslup çalışmalarının (stilometri) en güçlü sinyali tam da bu işlev kelimeleri. Yazar onları bilinçsizce, kendine özgü bir sıklıkla kullanır.

**Nasıl karar verdik?** Önce bu ilkeyle karar verdik, sonra veride ölçtük. Ölçümler **yalnız eğitim kümesinde** yapıldı (%13 oran, seed 42); test kümesine dokunulmadı. Defterde: `02`, bölüm 3.4.a.

1. **Sahteler daha çok durak kelime kullanıyor:** kelimelerin %58,9'u durak kelime; gerçeklerde %53,3.

2. **Bazı durak kelimeler sahteyle gerçeği çok farklı ayırıyor** (1000 kelimede kaç kez geçtiği):

| Sahtede (CG) daha sık | CG / OR | Gerçekte (OR) daha sık | CG / OR |
|---|---|---|---|
| anyone | 5,4 kat | even | 0,12 (8 kat az) |
| very | 3,0 kat | its | 0,14 |
| am | 2,8 kat | after | 0,16 |
| had | 2,1 kat | or | 0,23 |
| only | 2,0 kat | at | 0,25 |
| is | 2,0 kat | when | 0,28 |

   GPT-2 "very" ve "is" kelimelerini çok seviyor; insanlar "even, when, or, at" ile daha karmaşık cümleler kuruyor. Eski ayar bu kelimelerin hepsini siliyordu.

3. **Etkisi sayıyla.** Aynı model (lojistik regresyon, `class_weight='balanced'`), 5-kat çapraz doğrulama. Rastgele seçimin PR-AUC beklentisi yaklaşık 0,13.

| Temsil | PR-AUC | F1 | Kesinlik | Duyarlılık |
|---|---|---|---|---|
| `stop_words='english'` (eski ayar) | 0,803 | 0,707 | 0,647 | 0,781 |
| **Durak kelimeler silinmeden (yeni ayar)** | **0,899** | **0,814** | **0,787** | **0,843** |
| **Yalnız durak kelimeler** (geri kalan her şey silinmiş) | 0,639 | 0,569 | 0,430 | 0,841 |

   - **En çarpıcı satır sonuncusu:** yalnız o "anlamsız" 318 kelimeyle model rastgelenin yaklaşık 5 katı PR-AUC alıyor. Bu kelimeler gürültü değil, sinyal.
   - Silmek kesinliği 0,79'dan 0,65'e düşürüyor. Bu, masum yorumlara daha çok yanlış alarm demek; etik bölümüyle doğrudan bağlantılı.

**Neyi seçmedik, neden?**
- **Hazır listeyle silmek:** Üslup görevinde en güçlü sinyali atıyor (PR-AUC 0,90 → 0,80).
- **Yalnız olumsuzluk kelimelerini ("not", "no", "never") geri getirmek:** Duygu analizi için mantıklı bir orta yol olurdu, ama bizim görevde kayıp olumsuzlukta değil, işlev kelimelerinin tamamında.
- Çok sık kelimeler sorununu hazır liste yerine iki ayar çözüyor: `max_df=0.95` (yorumların %95'inden fazlasında geçen kelimeleri veriye göre atıyor) ve `sublinear_tf=True` (sık kelimelerin ağırlığını logaritmayla bastırıyor).

**Neye güvenmiyoruz?** Ölçümü etiketli modelle yaptık, ama aynı temsil etiketsiz yöntemlerde de kullanılıyor. "Etiketsiz yöntemin ayarını etiketle seçtiniz" denebilir. Bu yüzden kararın **asıl dayanağı ilke** (üslup görevi), ölçüm onu doğrulayan kanıt. Ölçüm yalnız eğitim kümesinde yapıldığı için test sonuçlarına sızıntı yok.

**Jüri sorarsa:**
- *"Neden stop words silmediniz, herkes siliyor?"* "Stop words konu odaklı görevler için silinir. Bizim görev üslup ayrımı. Kararı önce bu ilkeyle verdik, sonra yalnız eğitim kümesinde ölçtük: listesiz PR-AUC 0,90, listeyle 0,80. Yalnız durak kelimelerle bile 0,64, rastgele 0,13."
- *"Hangi kelimeler ayırıyor?"* "GPT-2 'very'yi 3 kat, 'is'i 2 kat daha sık kullanıyor; insanlar 'even'ı 8 kat, 'or'u 4 kat daha sık."
- *"Bu ölçüm test kümesini gördü mü?"* "Hayır. 5-kat çapraz doğrulama yalnız eğitim kümesi içinde yapıldı."

---

## Karar 6 · Seyreltme kategori × puan katmanlı

**Ne karar verdik?** Sahteler (CG) düz rastgele değil, **kategori × puan katmanlarına göre** (10 × 5 = 50 katman) örneklenir. Her katmandan, sahtelerin kendi dağılımıyla orantılı sayıda yorum seçilir. Sahte sayısı aynı kalır (%13'te 3.021, %5'te 1.064).

**Neden?**
- EDA'ya göre orijinal veride puan ve kategori sahteyi ayırt etmiyor: her kategoride CG = OR, puan dağılımları neredeyse aynı.
- Düz rastgele örneklemede 10 bölmeden birinde (%5, seed 123) sahtelerin puan dağılımı anlamlı biçimde kaydı:

| Puan | Sahte (CG) | Gerçek (OR) |
|---|---|---|
| 5 ★ | %66,4 | %60,5 |
| 4 ★ | %16,9 | %20,0 |
| 1–3 ★ | %16,7 | %19,5 |

  Ki-kare p = 0,006.
- Bu kayma, o bölmede "5 yıldız → sahte" diye **örneklemenin yarattığı yapay bir sinyal** olurdu. d'nin 2. sorusu tam olarak bunu ölçtüğü için ("puan ve kategori tek başına ne kadar götürüyor?") sonucu bozabilirdi.

**Nasıl karar verdik?**
1. Önce yalnız kategoriyi kontrol ettik: 20 kümenin (10 bölme × bütün veri / test) hiçbirinde anlamlı fark yoktu.
2. Aynı kontrolü puan için yapınca bir bölmede sapmayı bulduk.
3. Katmanlı örneklemeye geçip 10 bölmeyi yeniden ürettik. Kontrol (`02`, bölüm 3.6.a): **20 kümenin hiçbirinde p < 0,05 yok.**
4. Seed'ler gerçekten farklı sahteler seçiyor: iki seed arasında ortak sahte oranı yaklaşık %15, rastgele seçimde beklenen oran.
5. Değişikliği bölmeler henüz hiçbir modelde kullanılmadan yaptık. Hiçbir sonuç yeniden üretilmek zorunda kalmadı; yalnız Karar 5'teki ölçüm yeni bölmeyle yenilendi (sonuç değişmedi: 0,90 · 0,80 · 0,64).

**Neyi seçmedik, neden?**
- **Düz rastgele örnekleme:** Sapmayı bir bölmede bile şansa bırakıyor.
- **Yalnız kategoriye göre katmanlama:** Sorun puanda çıktı.
- **Test kümesini de kategori × puana göre katmanlamak:** Bölme yalnız etikete göre katmanlı; test kümelerinde de anlamlı fark çıkmadı, ek karmaşıklığa gerek yok.

**Jüri sorarsa:** "Düz rastgele örneklemede bir bölmede puan dağılımı sahtelerde anlamlı biçimde kaydı (p = 0,006). Orijinal veride puan sahteyi ayırt etmediği için bu kayma yapay bir sinyal olurdu. Kategori × puan katmanlı örneklemeye geçtik; şimdi 10 bölmenin hepsinde iki dağılım da korunuyor."

---

## Karar 7 · 4. adım: birliktelik kuralı değil, OLAP küpü

**Ne karar verdik?** Denetimsiz analiz olarak **OLAP küpü** (yıldız şeması) kurduk. Temizlenmiş, dengeli verinin tamamını kullandık (40.375 yorum). Küp Power BI'a beş CSV tablosu olarak aktarılıyor. Defter: `03`. Power BI adımları: `report/powerbi-rehberi.md`.

**Neden birliktelik kuralı değil?**
- Birliktelik kuralı bir **sepet** yapısı ister: bir işlemin içinde birden çok öğe. Bizim veride her satır tek bir yorum, ortada sepet yok.
- Yorumları kelime sepetine çevirip `{very, is} → CG` gibi kurallar çıkarmak mümkün. Ama kuralın sağına etiket gelince bu, kılık değiştirmiş bir sınıflandırma olur ve 5. adımın işine girer.
- H05: "Birliktelik kuralı her veriye uymaz. Uymuyorsa küpü seçmek bir eksiklik değil, doğru karar."
- Küp veriyi model kurmadan betimler (H04: "roll-up'ta anormalliği gör, drill-down'da sebebini ara") ve Power BI teslimini doğrudan besler.

**Neden temizlenmiş dengeli veri, neden seyreltilmiş veri değil?**
- Küp veri kümesini **betimliyor**. Seyreltilmiş (%13) veri ise deneyimiz için kurduğumuz bir yapı, veri kümesinin kendisi değil.
- Dengeli veride taban çizgisi %50. Bir hücrede sahte payı %58 ise ortalamanın üstünde demek; okuması kolay.

**Tasarım (H04):**

| Öğe | Karar | Gerekçe |
|---|---|---|
| **Tane** | Bir satır = bir yorum | Kimball'ın kuralı: şemadan önce tane cümlesi yazılır. Bütün sorularımız yorum düzeyinde. |
| **Olgu: `olgu_yorum`** | ölçüler `sahte_mi` (0/1), `kelime_sayisi`, `unlem_sayisi`; nitelik `unlem_var` | "Bunu toplayabilir miyim?" sorusu: toplanabilen sayılar olguya girer. `sahte_mi` toplanınca sahte sayısı, ortalaması alınınca sahte payı olur. `unlem_var` iki değerli bir nitelik; ayrı tablo açmaya değmediği için olguda duruyor (bozulmuş boyut). |
| **Boyut: kategori** | kategori → **ürün ailesi** (Medya · Ev ve yapı · Elektronik · Yaşam) | Roll-up / drill-down hiyerarşisi. Gruplama bizim kararımız, Amazon'un resmî hiyerarşisi değil. |
| **Boyut: puan** | puan → **puan grubu** (olumsuz 1–2 · nötr 3 · olumlu 4–5) | Duygu yönüne göre gruplama; 3 yıldız ne olumlu ne olumsuz. |
| **Boyut: uzunluk** | 4 dilim, kelime sayısının çeyrekleri (2–21 · 22–39 · 40–85 · 86–373) | Eşit sıklıklı ayrıklaştırma (H03): her dilimde ≈%25 yorum. Eşit genişlikli dilim sağa çarpık dağılımda yorumların çoğunu tek dilime yığardı. |
| **Boyut: etiket** | CG / OR | Etiket toplanmaz → boyut. |
| **Şema türü** | Yıldız (kar tanesi değil) | Boyutlar çok küçük (en büyüğü 10 satır); normalize etmenin kazancı yok, sorgular tek adımlık birleştirme. |
| **Power BI'da sahte payı** | DAX ölçüsü, sütun değil | Oran toplanamaz; her hücrede o hücrenin yorumlarından yeniden hesaplanmalı. |

**Bulgular (OLAP işlemleriyle):**

| İşlem | Ne yaptık? | Sonuç |
|---|---|---|
| ⬆ Roll-up | Ürün ailesi, puan grubu ve uzunluk düzeyinde sahte payı | Aile ve puan grubunda her yerde ≈%50. **Uzunlukta anormallik:** kısa %58,3 · çok uzun %45,2. Desen dört ailede de aynı. |
| ⬇ Drill-down | Kısa yorumlarda aile → kategori | En yüksek **Kindle Store %64,4**, en düşük Toys and Games %56,5. |
| 🔪 Slice | Yalnız ünlemli yorumlar (≈%20) | Sahte payı her uzunlukta %50'nin altında (%33–48). Ünlemsiz kısa yorumlarda %60. |
| 🎲 Dice | Medya × kısa | Books %60,2 · Kindle Store %64,4 · Movies and TV %58,7 |

**Ne anlama geliyor?** Sahteyi ayıran sinyaller yorumun *ne anlattığıyla* değil, *nasıl yazıldığıyla* ilgili: GPT-2 kısa ve sakin metin üretmiş. Karar 5'teki üslup bulgusuyla aynı yönde. Puan ve kategori ise hiçbir düzeyde ayırt etmiyor; EDA bulgusu küpün her düzeyinde doğrulanıyor.

**Neye güvenmiyoruz?**
- Bu bir betimleme, nedensellik değil (H02).
- Uzunluk farkı üretim sürecinin bir izi olabilir (GPT-2 belirli bir uzunlukta kesilmiş olabilir). Gerçek hayattaki sahte yorumlara genellenemez.
- Ürün ailesi gruplaması bizim tercihimiz; farklı bir gruplama farklı bir roll-up verir. Ama bütün kategoriler ≈%50 olduğu için bulgu gruplamaya bağlı değil.

**Jüri sorarsa:**
- *"Neden birliktelik kuralı kullanmadınız?"* "Veride sepet yapısı yok; her satır tek yorum. Kelimeleri sepet yapsaydık, sağ tarafa etiket gelince bu sınıflandırma olurdu. H05'in dediği gibi, kurala uymayan veride küp doğru seçim."
- *"Küpte test verisini de gördünüz, sızıntı değil mi?"* "Küp betimleyici; hiçbir modele parametre gitmiyor. Gösterdiği bulgular 2. adımdaki EDA'da zaten vardı. Uzunluk dilimi sınırları yalnız bu betimleme için kullanıldı, modelde yok."
- *"Uzunluk dilimlerini neden çeyreklere göre kurdunuz?"* "Uzunluk sağa çarpık. Eşit genişlikli dilimler yorumların çoğunu ilk dilime yığardı. Eşit sıklıklı dilimlerde her dilimde ≈%25 yorum var, karşılaştırma adil."

---

## Karar 8 · Kümeleme: metinle k-ortalamalar, k = 4

**Ne karar verdik?**
- **Veri:** %13 oranlı, seed 42 eğitim kümesi (17.427 yorum). Test kümesi kullanılmadı.
- **Temsil:** yalnız metin (TF-IDF → SVD 100 → L2 normalize). Etiket, puan, kategori ve yüzeysel ölçüler kümelemeye girmedi; etiket yalnız sonradan profilde kullanıldı.
- **Algoritma:** k-ortalamalar, `n_init=10`, k-means++.
- **k = 4.**
- Defter: `05`. Ders notu: H10.

**Proje ne istiyordu, biz ne yaptık?**

| Yönerge / H10 istiyor | Biz |
|---|---|
| Kümeleme + k gerekçesi (dirsek, siluet) | k = 2…8 için SSE ve siluet tablosu ve grafiği |
| Her kümeyi bir cümleyle tarif | Profil kartı + tek cümlelik tarif |
| Siluet düşükse "farklı yöntemlerde aynı gruplar tekrar ediyor mu?" | Tekrar kontrolü: k = 4, 5, 6 × 5 seed, Jaccard |
| H10 kontrol listesi: sütunlar, ölçekleme, k, `n_init`, profil | Defterde 7.1–7.5 bu sırayla |

**Neden metin, neden yüzeysel ölçüler değil?**
- Kümelerin içerikle tarif edilmesini istedik ("kitap yorumları" gibi). Uzunluk ve ünlemi profilde sonradan gördük.
- Yüzeysel ölçülerle ayrı bir kümeleme isteğe bağlıydı; savunulacak bir analiz daha getireceği için yapmadık.

**Nasıl k = 4'e karar verdik?**

1. **Dirsek ve siluet karar veremedi.** SSE düzgün azalıyor, kırılma yok. Siluet bütün k'larda 0,01–0,03:

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Siluet | 0,027 | 0,017 | 0,020 | 0,009 | 0,025 | 0,014 | 0,018 |

   H10'un ölçeğinde 0 civarı "sınırda" demek; **bu veride ayrık segment yok.** Yönerge de bunun "bir sonuç" olduğunu söylüyor.

2. **Tekrar kontrolü k'yı seçti.** Her aday k'nın kümelerini öteki 14 koşudaki en benzer kümeyle Jaccard ile karşılaştırdık:

| Aday k | Küme başına Jaccard | En zayıf |
|---|---|---|
| **4** | 0,91 · 0,91 · 0,82 · 0,97 | **0,82** |
| 5 | 0,48 · 0,90 · 0,96 · 0,68 · 0,87 | 0,48 |
| 6 | 0,51 · 0,85 · 0,71 · 0,82 · 0,27 · 0,92 | 0,27 |

   Yalnız k = 4'te bütün kümeler tekrar ediyor. H10: "Profil yine çıkıyorsa bulgudur; kayboluyorsa değildir."

3. **Yorumlanabilirlik ve iş bağlamı.** Dört küme cümleyle tarif edilebiliyor. Moderasyon ekibi 4 yorum türü için ayrı inceleme önceliği tanımlayabilir.

**Segmentler:**

| Segment | Yorum | Tarif | Sahte payı (taban %13) |
|---|---|---|---|
| Kısa genel övgü | 6.547 | Kısa (medyan 23 kelime), yüksek puanlı, "works great, quality, price, loves" | **%20,2** |
| Uzun, ayrıntılı kullanım anlatımı | 4.845 | Uzun (medyan 92), puanı en düşük (3,9), "if you, that, not" diyen öğüt dili; elektronik/alet ağırlıklı | **%4,0** |
| Kitap ve hikâye yorumları | 3.715 | "book, story, characters"; %90'ı Kindle ve kitap | %13,8 |
| Çoğul ürün ve uyum yorumları | 2.320 | "these, they are, shoes, comfortable, fit"; giyim ağırlıklı | %10,2 |

**Bulgu:** Kümeleme sahte etiketini hiç görmedi, yine de kümelerin sahte payı %4 ile %20 arasında. Uzun ve ayrıntılı yorumlarda sahte 3 kat az, kısa genel övgüde 1,6 kat fazla. 4. adımdaki küp (kısalık) ve Karar 5'teki üslup bulgusuyla aynı yönde. 8. adıma ilk işaret: etiketsiz bir gruplama bile sahteleri rastgeleden daha iyi topluyor.

**Neyi seçmedik, neden?**
- **Siluete göre k = 2:** En yüksek siluet (0,027) ama ötekilerden farkı gürültü düzeyinde; iki küme yalnız "kısa ↔ uzun" ayrımı yapıyor.
- **k = 6:** Daha ayrıntılı (film, hediye kümeleri) ama iki kümesi tekrar etmiyor (Jaccard 0,27 ve 0,51).
- **Hiyerarşik kümeleme ile karşılaştırma:** H11'in konusu, henüz anlatılmadı; büyük veride örneklem gerektiriyor.
- **Davies–Bouldin / Calinski–Harabasz:** H10 "adını bilin" diyor; karara katkısı olmayacaktı.

**Neye güvenmiyoruz?**
- Kümeler ayrık değil; sınırlar keskin değil, bir süreklilik üzerindeki bölmeler.
- k kararı ölçütlerden değil, tekrar kontrolü ve yorumlanabilirlikten geliyor.
- k-ortalamalar yuvarlak, benzer büyüklükte kümeler varsayar; bizim kümeler 2.320 ile 6.547 arasında.
- Tekrar kontrolü yalnız k-ortalamaların farklı k ve başlangıçlarıyla yapıldı, başka algoritmayla değil.

**Etik notu (9. adıma):** Kümeleme göstermek istemediğimiz grupları da bulabilir (H10, Strava vakası). "Kısa genel övgü" kümesine "şüpheli" damgası vurmak kısa yazan dürüst yorumcuları da cezalandırır.

**Jüri sorarsa:**
- *"Siluet 0,02; bu kümeleme işe yaramıyor mu?"* "Ayrık segment yok, bunu açıkça yazıyoruz. Ama dört içerik grubu farklı seed ve k'larda tutarlı biçimde tekrar ediyor (Jaccard 0,82–0,97) ve sahte payları %4 ile %20 arasında değişiyor. Ayrık değil ama anlamlı."
- *"k'yı neden 4 seçtiniz?"* "Dirsek ve siluet karar veremedi. H10'un önerdiği gibi tekrar kontrolüne ve yorumlanabilirliğe baktık: yalnız k = 4'te bütün kümeler tekrar ediyor."
- *"Etiketi kümelemede kullandınız mı?"* "Hayır. Yalnız sonradan, her kümedeki sahte payını görmek için kullandık."

---

## Karar 9 · 8. adım: etiketsiz tespitin tasarımı (sonuçlardan önce)

Bu bölüm **test sonuçları görülmeden önce** yazıldı ve ayrı bir commit olarak kaydedildi (2026-12-08). Sonuçlar ayrı bir bölümde (Karar 9 · Sonuçlar) verilir; bu bölümdeki seçimler sonuca göre değiştirilmez. Defter: `06`. H11 (anomali) notu henüz elimizde olmadığı için yöntemleri sklearn belgeleri ve kaynak makalelere dayanarak kurduk; not gelince karşılaştırılacak.

### 9.1 Sahte yorum "aykırı" mı? Üç yöntem, iki ayrı varsayım

**Ne karar verdik?**
Üç etiketsiz yöntem çalıştırılır. İkisi "seyrek olan şüphelidir" der, biri tam tersini:

| Yöntem | Varsayım | Skor (yüksek = şüpheli) |
|---|---|---|
| **Isolation Forest (IF)** | Sahte yorum kalabalıktan uzakta durur; az bölmeyle yalnız kalır. | `-score_samples` |
| **LOF** | Sahte yorum, komşularına göre daha seyrek bir bölgededir. | `-score_samples` |
| **Tipiklik (k-komşu yakınlığı)** | Makine metni sıradan ve kalıplıdır; kalabalığın ortasında durur. | Eğitimdeki en yakın 20 komşuya ortalama uzaklığın **eksisi** (yakın = şüpheli) |

**Neden?**
- d3 "en az iki etiketsiz yöntem" istiyor. Klasik anomali yöntemleri IF ve LOF.
- Ama sahte oranı %13; azınlık, nadir değil. Bu oranda sahteler kendi kalabalık bölgelerini oluşturabilir.
- GLTR çalışması (Gehrmann vd. 2019) dil modeli metninin çoğunlukla "en olası" kelimelerden oluştuğunu, yani insan metninden daha sıradan olduğunu gösteriyor. Bu, sahtelerin kalabalığın ortasında durması beklentisini veriyor. Tipiklik yöntemi bu beklentiyi sınar.
- Böylece "sahte yorum aykırı mıdır, sıradan mıdır?" sorusu tek bir yönteme bağlı kalmadan cevaplanır.

**Nasıl karar verdik?**
Tipiklik yönteminin yönü (yakın = şüpheli) **literatüre dayanarak, sonuçlardan önce** yazıldı. Dürüstlük notu: 2. adımda (EDA) etiketi görerek "sahteler daha kısa" bulgusunu ve 7. adımda "kısa genel övgü kümesinde sahte payı %20" bulgusunu görmüştük. Yön seçiminin gerekçesi bu bulgular değil GLTR; ama bu bulguları bildiğimizi saklamıyoruz.

**Neyi seçmedik?**
- **IF ya da LOF skorunu sonuca bakıp ters çevirmek:** Yönü etiketle seçmek olur; yöntem artık etiketsiz sayılmaz. IF veya LOF rastgelenin altında kalırsa bunu bulgu olarak raporlarız.
- **Bir dil modeliyle şaşkınlık (perplexity) hesaplamak:** GLTR'nin asıl yöntemi bu, ama GPT-2'yi çalıştırmak ücretsiz Colab'da yavaş; ayrıca ders kapsamının dışında.
- **One-Class SVM:** 17 bin satırda yavaş ve ayarı (nu, gamma) etiketsiz seçmek zor.

### 9.2 Temsil: metin ve yüzeysel ölçüler eşit ağırlıkta

**Ne karar verdik?**
- **Ana temsil:** metin bloğu (TF-IDF → SVD 100 → L2 normalize, 7. adımla aynı) + yüzeysel blok (8 ölçü, standartlaştırılmış, sonra **√8'e bölünmüş**).
- **Ek tablo:** her yöntem bir de yalnız metin ve yalnız yüzeysel temsille çalıştırılır.

**Neden?**
- Repodaki ilk `combined_matrix` iki bloğu doğrudan yan yana koyuyordu. Seed 42 eğitim kümesinde ölçtük (etiketsiz): metin bloğunun toplam varyansı 0,81, yüzeysel bloğunki 8,0. İki yorum arasındaki uzaklığın **%91'i** yüzeysel bloktan geliyordu. "İçerik + üslup" diye kurulan temsil fiilen "uzunluk + noktalama" temsiliydi (H10: ölçek tuzağı).
- **Neden √8?** Bir sayıyı c'ye bölünce varyansı c²'ye bölünür. Standartlaştırılmış 8 sütunun toplam varyansı 8; bunu 1'e indirmek için 8 / c² = 1 → c = √8. 1 hedefi, metin bloğunun tavanıdır: her satır L2 normalize edildiği için metin bloğunun toplam varyansı 1'i geçemez. √8 sütun sayısından gelir; veriden ya da etiketten öğrenilmez.
- **Ek tablonun gerekçesi:** "Eşit ağırlık" da bir seçim. Üç temsili yan yana göstermek, d'nin "yüzeysel ölçüler mi, içerik mi?" sorusunu etiketsiz yöntemler için de cevaplar.

**Nasıl karar verdik?**
Ana temsil sonuçlardan önce seçildi. Ek tabloda başka bir temsil daha iyi çıksa bile ana temsil değişmez; bunu raporda açıkça yazarız.

**Neyi seçmedik?**
- **Tam %50–%50 için √(8 / 0,81) ≈ 3,14:** 0,81 veriden ölçülen ve her seed'de biraz değişen bir sayı. √8 sabit bir kural. √8 ile pay yaklaşık %55 yüzeysel · %45 metin oluyor; "yaklaşık eşit" diye yazıyoruz.
- **Yalnız metinle çalışmak (7. adım gibi):** Uzunluk ve noktalama, EDA'da en belirgin farklardı; bunları baştan dışarıda bırakmak bilgiyi atmak olur.

### 9.3 Ayarlar etiketsiz ve önceden sabit

| Ayar | Değer | Gerekçe |
|---|---|---|
| SVD boyutu | 100 | 7. adımla aynı temsil |
| IF | `n_estimators=300`, öteki ayarlar varsayılan | Varsayılan 100 ağaç; 300 skoru daha kararlı yapar, sonucu yönlendirmez |
| LOF | `n_neighbors=20`, `novelty=True` | sklearn varsayılanı; Breunig vd. (2000) 10–50 aralığını öneriyor. Repodaki 35'in gerekçesi yoktu. |
| Tipiklik | k = 20 komşu, öklid uzaklığı | LOF ile aynı komşuluk, karşılaştırma adil olsun |
| `contamination` | kullanılmaz | Eşik bütçeyle belirlenir (Karar 2) |
| Rastgelelik | `random_state = 42` (C.SEED) | Oynaklık bölmeden ölçülür; yöntem rastgeleliği sabit |

- Etiketle ayar seçmek yöntemi etiketli yapar. Bu yüzden ayar araması yok.
- Sonuçlardan sonra **duyarlılık tablosu** gösterilir: LOF ve tipiklikte k = 10, 20, 50. Bu tablodan ayar seçilmez; yalnız "sonuç ayara ne kadar bağlı?" sorusunu cevaplar.

### 9.4 Fit ve değerlendirme

- Yöntemler **eğitim kümesinde etiketsiz** fit edilir (etiket hiç verilmez), test kümesi skorlanır. Bölmeler etiketli modelle aynıdır (d3: aynı bölme, tek tablo).
- **5 seed × 2 oran (%13, %5) = 10 bölme.** Ana bütçe %13; %1, %2, %5, %10 bütçeleri de tabloda.
- Başarı ölçütü Karar 3'teki gibi: %13 bütçede bütün seed'lerde lift > 1; hedef, etiketli modelin yakaladığının en az yarısı.
- Etiketli model satırı defterde eğitilmez; B bölümünün kaydettiği sonuç dosyasından okunur (`results/tables/alarm_etiketli_<oran>_<seed>.csv`). Dosya yoksa satır tabloya girmez.
- Sonunda her yöntemin en şüpheli bulduğu ve kaçırdığı yorumlardan örnekler elle okunur (hata mı, keşif mi?).

**Jüri sorarsa:**
- *"contamination'ı neden %13 yapmadınız?"* "Bu, gerçek oranı modele vermek olur. Eşiği alarm bütçesiyle seçtik (Karar 2)."
- *"Tipiklik yönünü sonuca bakıp mı seçtiniz?"* "Hayır. Bu bölüm test sonuçlarından önce ayrı bir commit olarak kaydedildi; gerekçesi GLTR."
- *"Yüzeysel ölçüleri neden √8'e böldünüz?"* "İki bloğun toplam varyansını 1'e eşitlemek için. Bölmeden önce uzaklığın %91'ini yüzeysel ölçüler belirliyordu."

---

## Karar 9 · Sonuçlar (8. adım)

Tasarım (Karar 9.1–9.4) sonuçlardan önce commit edildi (279c88b); aşağıdaki ana sonuçlar o tasarımla, değiştirilmeden elde edildi. Defter `06`, tablolar `results/tables/06_*.csv`.

**Ana tablo (d3 ek çıktısı): %13 bütçe, ana temsil, 5 seed ortalaması**

Alarm sayısı: %13 oranda 755 (testte 755 sahte), %5 oranda 692 (testte 266 sahte). Etiketli satır B bölümünün 10 bölme dosyalarından (`kararlar_melike.md`, Karar 9).

| Oran | Yöntem | Etiket kullanır | Yakalanan sahte | Yanlış alarm | Lift (ort. · en düşük seed) | Bütün seed'lerde lift > 1 | Etiketliye oran (ort. · en düşük–en yüksek) |
|---|---|---|---|---|---|---|---|
| %13 | Rastgele | Hayır | 102 | 653 | 1,04 · 0,94 | — | 0,16 |
| %13 | Isolation Forest | Hayır | 87 | 668 | 0,89 · 0,82 | Hayır | 0,14 |
| %13 | LOF | Hayır | 99 | 656 | 1,01 · 0,94 | Hayır | 0,15 |
| %13 | **Tipiklik** | Hayır | **160** | **595** | **1,63 · 1,54** | **Evet** | **0,25** · 0,24–0,26 |
| %13 | LogReg (etiketli) | Evet | 637 | 118 | 6,49 · 6,46 | Evet | 1 |
| %5 | Rastgele | Hayır | 30 | 662 | 0,86 · 0,55 | — | 0,12 |
| %5 | Isolation Forest | Hayır | 36 | 656 | 1,05 · 0,90 | Hayır | 0,15 |
| %5 | LOF | Hayır | 36 | 656 | 1,05 · 0,87 | Hayır | 0,15 |
| %5 | Tipiklik | Hayır | 41 | 651 | 1,20 · 1,04 | Evet (sınırda) | 0,17 · 0,16–0,19 |
| %5 | LogReg (etiketli) | Evet | 240 | 452 | 6,94 · 6,68 | Evet | 1 |

Ulaşılabilecek en yüksek lift %13 bütçede 1 / 0,13 ≈ 7,7 (iki oranda da). Etiketli model buna yakın (6,5 ve 6,9); tipiklik bu mesafenin küçük bir kısmını kapatıyor.

**Karar 3'e göre:**
- **En az ölçüt (lift > 1, bütün seed'ler):** yalnız tipiklik geçti, iki oranda da. %5 oranda en düşük seed 1,04 ile sınırda.
- **Hedef (etiketli modelin en az yarısı):** **hiçbir yöntem karşılamadı, hiçbir seed'de.** Tipiklik %13 oranda etiketlinin yakaladığının dörtte birini (0,24–0,26), %5 oranda altıda birini (0,16–0,19) yakalıyor. IF ve LOF rastgele seçimle aynı düzeyde (0,14–0,15).
- **d3'ün sorusuna cevap ("Etiketsiz yöntem etiketliye ne kadar yaklaşabiliyor?"):** Bu veride yaklaşamıyor. Etiketsiz en iyi yöntem rastgeleden 1,6 kat iyi, etiketli model 6,5 kat. Ayırt edici sinyal biçimde değil kelime seçiminde (`kararlar_melike.md`, Karar 8) ve GPT-2 yorumları aykırı değil, sıradan görünüyor (aşağıda, bulgu 1).

**Bulgular:**
1. **Sahte yorum aykırı değil, sıradan.** IF ve LOF rastgele düzeyinde. En şüpheli buldukları yorumlar bağıran, ünlem dolu ya da İngilizce olmayan gerçek yorumlar. Karar 9.1'deki öngörü (GLTR) doğrulandı.
2. **Kalıp tekrarı:** tipikliğin en şüpheli %1'inde isabet %72 (lift 5,6). Bunlar GPT-2'nin farklı ürünlere yapıştırdığı yarım kalıplar ("The only problem is that it's kind of hard to put"). B bölümünün "only problem" kuralıyla aynı iz.
3. **Temsil:** tipiklik yalnız metinle 1,64, ana temsille 1,63, yalnız yüzeysel ölçülerle 1,43. Sinyal içerikten geliyor.
4. **Duyarlılık:** %13 oranda k = 10/20/50'nin hepsinde lift > 1 (1,88 / 1,67 / 1,28); %5 oranda k = 50'de 0,90. Sonuç ayara bağlı.

**Tanı ve sonradan yapılan keşif:**
- Tipiklik uzunluğu da ölçüyor: skor ile kelime sayısı arasında Spearman 0,41. Alarmların üçte ikisi en uzun çeyrekte ve orada isabet %7 (çeyreğin sahte payı %11,5); kısa ve orta çeyreklerde %45–55. Neden: uzun yorumun vektörü uzayın ortasına düşer, herkese yakın görünür.
- **Sonradan, keşif amaçlı varyant:** skor aynı uzunluk çeyreğindeki eğitim yorumlarına göre standartlaştırıldı (sınırlar ve ortalamalar yalnız eğitimden, etiket yok). Lift %13 oranda 1,63 → 2,04, %5 oranda 1,20 → 1,74; etiketliye oran 0,25 → 0,31 ve 0,17 → 0,25. **Bu varyant sonuçlar görüldükten sonra kurulduğu için ana sonuç değildir;** yalnız tanıyı doğrular. Hedefe (0,5) yine ulaşmıyor.

**Neye güvenmiyoruz?**
- "Sıradanlık" GPT-2'ye özgü olabilir; daha yeni dil modellerinde kalıp tekrarı azalabilir.
- Tipiklik yönünü literatüre dayanarak seçtik, ama EDA'da "sahteler kısa" bulgusunu daha önce görmüştük.
- %5 oranda sonuç sınırda (en düşük seed 1,04) ve k'ya duyarlı.

**Jüri sorarsa:**
- *"Etiketsiz yöntemler başarısız mı?"* "Klasik anomali yöntemleri evet, çünkü sahte yorum aykırı değil. Tipiklik bütün seed'lerde rastgeleyi geçiyor ama etiketli modelin dörtte birinde kalıyor (10 bölmenin hepsinde 0,16–0,26). d3'ün sorusuna cevabımız: bu veride etiketin yerini tutmuyor."
- *"Uzunluk düzeltmesi daha iyi; neden ana sonuç değil?"* "Çünkü sorunu sonuçlara bakarak bulduk. Sonuca göre yöntem değiştirmek, testte ayar yapmanın gizli hâli olur. Bu yüzden ayrı tabloda, 'sonradan' etiketiyle veriyoruz."

---

## Karar 10 · 9. adım: etik, yanlış alarm kime düşüyor? (ölçümden önce)

Bu bölüm **ölçümden önce** yazıldı ve ayrı commit olarak kaydedildi (2026-12-08). Sonuçlar "Karar 10 · Sonuçlar" bölümünde. Defter: `07`. H13 (etik) notu henüz elimizde yok; not gelince karşılaştırılacak.

### 10.1 Genel cümle yerine ölçüm

**Ne karar verdik?**
"Model haksızlık yapabilir" demek yerine **yanlış alarmların hangi gerçek yorumlara düştüğünü** ölçüyoruz. Ölçü, her gruptaki **yanlış alarm oranı**: o gruptaki gerçek yorumların kaçta kaçı alarm listesine girdi.

| Grup | Neden bu grup? | Nasıl tanımlanır? |
|---|---|---|
| **Uzunluk çeyreği** | Kısa yazan dürüst yorumcu cezalandırılıyor mu? (Karar 8 etik notu) | Kelime sayısı; çeyrek sınırları eğitimden |
| **Puan (1–5★)** | Olumsuz yorum daha çok işaretlenirse eleştiri susturulmuş olur | `rating` |
| **Kategori** | Bazı ürün türlerinin dürüst yorumcuları orantısız etkileniyor mu? | `category` |
| **Dil sadeliği (dolaylı ölçü)** | Yapay zekâ metni dedektörleri anadili İngilizce olmayanların metnini orantısız biçimde "makine yazdı" diye işaretliyor (Liang vd. 2023). Mekanizma tipiklik yöntemimizle aynı: sıradan kelime seçimi. | Yorumdaki kelimelerin eğitimdeki **en sık 500 kelimeden** olma payı; çeyrek sınırları eğitimden |

**Dil sadeliği ölçüsü neden bu?** Veride anadili bilgisi yok; bu yüzden ölçü **dolaylıdır** ve "anadili İngilizce olmayan yazar" demek değildir, "sade kelimelerle yazılmış yorum" demektir. Kelime çeşitliliği (farklı kelime / toplam kelime) de düşünüldü, ama eğitimde uzunlukla korelasyonu ρ = −0,87: uzunluğu ikinci kez ölçerdi. Sık kelime payının uzunlukla korelasyonu ρ = −0,21. İkisi de etiketsiz ölçüldü.

### 10.2 Hangi yöntem, hangi kurulum?

- **Tipiklik (ana yöntem, Karar 9):** etiketsiz yöntemler içinde sahaya çıkabilecek tek yöntem bu (lift > 1 bütün seed'lerde). IF ve LOF rastgele düzeyinde olduğu için sahaya çıkmaz; ölçülmez.
- **%13 oran, %13 bütçe, 5 seed**, test kümesi. Sonuç seed ortalaması ve en düşük/en yüksek değerle verilir.
- **Etiketli model (B bölümü):** aynı ölçüm fonksiyonu (`etik.yanlis_alarm_gruplara_gore`) `src/etik.py` içinde; B bölümü kendi modeline uygular (defter `07`'de not).

### 10.3 "Orantısız" ne demek? (önceden konan kural)

- Bir grubun yanlış alarm oranı **genel yanlış alarm oranının 1,25 katını aşıyorsa** ve bu **5 seed'in hepsinde** böyleyse, grup orantısız etkileniyor sayılır.
- **1,25 nereden?** ABD'de işe alım ayrımcılığında kullanılan **beşte dört kuralı** (EEOC, 1978): bir grubun olumlu sonuç oranı en iyi grubun %80'inin altındaysa olumsuz etki vardır. Bizde sonuç olumsuz (alarm), oran tersine döner: 1 / 0,8 = 1,25. Hukuki bir eşik değil, alanda yaygın bir kaba kural.
- Grupta testte **en az 100 gerçek yorum** yoksa sonuç "az örnek" diye işaretlenir, karar verilmez.

### 10.4 Eşiğin yönü (katalogdaki soru)

- **Senaryo A (bizim senaryomuz):** alarm, yorumu silmez; moderatör incelemesine gönderir. Kısıt bir sayıdır (günde kaç yorum incelenebilir), uygun eşik **bütçedir**. Bütçe, F1'e göre en iyi eşikten **daha çok alarm verilen yöndedir** (B bölümü, Karar 6: eşik 0,43 · 0,57; testte yanlış alarm 120 · 82). Gerekçe: incelemenin bedeli düşük; kaçan sahte ise alıcıyı yanıltmaya devam eder.
- **Bedel sıfır değil:** incelenen masum yorum inceleme bitene kadar bekler (görünürlük gecikir); moderatörler işaretlenmiş yoruma "sahte" demeye eğilimlidir (otomasyon yanlılığı). İnsan incelemesi riski azaltır, sıfırlamaz.
- **Senaryo B (otomatik silme):** kısıt bir güven düzeyidir ("silinenlerin en az %x'i gerçekten sahte olmalı"; x platformun iş kuralı, ör. %95). Eşik doğrulama kümesinde bu kesinliği sağlayacak şekilde seçilir. Ama olasılıklar kalibre değil ve kesinlik sahte oranına bağlı: oran düşünce aynı eşik daha çok masum yorum siler. Eşik sürekli izlenmeli.
- **Etiketsiz yöntemler B'de kullanılamaz:** tipikliğin kesinliği %13 bütçede ≈ %21, en şüpheli %1'de bile ≈ %72. Etiketsiz tespit yalnız A'da, insan incelemesinden önce ön eleme olarak işe yarar.

**Neyi seçmedik?**
- **Yalnız genel etik cümleleri:** Yönerge "kimi mağdur edebilir?" diye soruyor; ölçmeden cevaplamak varsayım olur.
- **Grupları sonuca bakarak seçmek:** dört grup bu bölümde, ölçümden önce sabitlendi.
- **Adalet düzeltmesi (gruplara ayrı eşik):** Yanlış alarm oranını eşitler ama gruplara farklı kural uygulamak kendi başına tartışmalı; önce sorunun var olup olmadığını ölçüyoruz.

**Jüri sorarsa:**
- *"Anadili İngilizce olmayanları ölçtünüz mü?"* "Hayır, veride bu bilgi yok. Sade kelime kullanımını dolaylı ölçü olarak kullandık ve bunu açıkça yazıyoruz."
- *"1,25 nereden?"* "Beşte dört kuralının tersi; hukuki değil, alanda yaygın bir kaba kural. Ölçümden önce koyduk."

---

## Karar 10 · Sonuçlar (9. adım)

Tasarım (Karar 10.1–10.4) ölçümden önce commit edildi (70c7e6d). Tipiklik, %13 oran, %13 bütçe, 5 seed. Genel yanlış alarm oranı: gerçek yorumların ≈ %11,8'i. Defter `07`, tablo `results/tables/07_yanlis_alarm_gruplar_ozet.csv`.

Aynı ölçüm etiketli model (LogReg, C = 30) için de yapıldı (B bölümü, defter `07` 9.4; tablo `07_yanlis_alarm_gruplar_etiketli.csv`). Gruplar ve kural ölçümden önce sabitlenmişti (10.1, 10.3); etiketli ölçümde değiştirilmedi.

**Tipiklik (etiketsiz):**

| Boyut | Orantısız grup (kat > 1,25, 5 seed'in hepsinde) | Kat (ort. · en düşük) | En az etkilenen |
|---|---|---|---|
| Uzunluk | **En uzun çeyrek** | **2,93 · 2,87** | Kısa ve orta çeyrekler (0,30–0,37) |
| Kategori | **Books**, **Kindle_Store** | 2,13 · 1,82 ve 2,09 · 1,94 | Pet_Supplies (0,43), Clothing (0,46) |
| Puan | **4★** | 1,33 · 1,29 | 1★ (0,78), 5★ (0,83) |
| Dil sadeliği | 2. çeyrek (çeşitliye yakın) | 1,32 · 1,27 | **En sade** çeyrek (0,51) |

**Etiketli model (LogReg).** Genel yanlış alarm oranı ≈ %2,3 (seed başına 111–121 yanlış alarm; tipiklikte ≈ %11,8).

| Boyut | Orantısız grup (kat > 1,25, 5 seed'in hepsinde) | Kat (ort. · en düşük) | En az etkilenen |
|---|---|---|---|
| Uzunluk | **En kısa çeyrek** | **1,97 · 1,88** | En uzun çeyrek (0,10) |
| Kategori | Yok (Kindle 1,54 ve Clothing 1,45 ortalamada yüksek, her seed'de değil) | — | Electronics (0,64), Tools (0,65) |
| Puan | Yok | — | 1★ (0,49) |
| Dil sadeliği | **En sade çeyrek** | **2,99 · 2,71** | En çeşitli çeyrek (0,30) |

**Kontrol: en kısa ve en sade aynı yorumlar mı?** (sonradan, keşif amaçlı; `07` 9.4.a, tablo `07_kisa_sade_kesisim_etiketli.csv`). İki grup kesiştirilip dört ayrık gruba bölündü; ölçüm ve kural aynı.

| Grup (etiketli model) | Kat (ort. · en düşük–en yüksek) | Orantısız |
|---|---|---|
| Kısa ve sade | 3,70 · 3,23–4,18 | Evet |
| Yalnız sade (kısa değil) | 2,50 · 2,33–2,65 | Evet |
| Yalnız kısa (sade değil) | 1,17 · 1,00–1,35 | Hayır |
| İkisi de değil | 0,43 · 0,42–0,47 | Hayır |

**Bulgular:**
1. **En çok zarar gören, en faydalı yorumlar.** Uzun ve ayrıntılı gerçek yorumların yanlış alarm oranı genelin yaklaşık 3 katı; alarm listesindeki gerçek yorumların çoğu buradan geliyor. Alıcıya en çok bilgi veren yorumcular en çok incelemeye düşüyor. Bu, Karar 9'daki tanının (tipiklik uzunluğu da ölçüyor) etik karşılığı.
2. **Kitap yorumcuları iki kat etkileniyor.** Books ve Kindle_Store'da kat ≈ 2,1. Örnekler: "Good read. I really enjoyed the characters in the book." Kitap yorumlarının dili kalıplı; GPT-2'nin kitap kalıplarına (Karar 9: "characters were", "story is") benziyor.
3. **Puan: orta puanlar biraz fazla.** 4★ orantısız (1,33); 2★ ve 3★ ortalamada 1,25'in üstünde ama her seed'de değil. 1★ ve 5★ daha az işaretleniyor. "Olumsuz yorumu susturma" riski bu yöntemde belirgin değil, ama orta puanlı dengeli eleştiriler daha çok incelemeye düşüyor.
4. **Dil sadeliği öngörüsü tutmadı.** Liang vd. (2023) sade metnin daha çok işaretlenmesini öngörürdü; bizde en sade çeyrek en az etkileniyor (0,51). Olası neden: uzun yorumlar daha çeşitli kelime kullanıyor ve uzunluk etkisi sadelik etkisini bastırıyor (ölçünün uzunlukla korelasyonu −0,21). Bu yöntemde sade yazan yorumcu korunuyor görünüyor; ama ölçü dolaylı ve uzunluktan tam ayrılmış değil.
5. **Etiketli model ters yönde yanlı; mutlak zarar çok daha küçük.** Tipiklik uzun yorumları cezalandırıyordu; LogReg kısa ve sade kelimelerle yazılmış yorumları cezalandırıyor, en uzun çeyreği neredeyse hiç işaretlemiyor (0,10). Her model, sahteleri neye bakarak tanıdıysa ona benzeyen masum yorumu işaretliyor: LogReg sahtelerin kısa ve kısa kelimelerle yazıldığını öğrendi (`kararlar_melike.md`, Karar 8). Göreli eşitsizlik iki modelde benzer (en kötü grup ≈ 3 kat), ama en kötü gruptaki yanlış alarm oranı LogReg'de %7, tipiklikte ≈ %35.
6. **Etiketli modelde asıl etken sadelik, uzunluk değil.** Kesişim kontrolünde kısa olmayan sade yorumlar da orantısız (2,50, beş seed'in hepsinde), sade olmayan kısa yorumlar değil (1,17). Kısa yorumların cezası büyük ölçüde sade yazılmış olmalarından geliyor. Dil sadeliği öngörüsü (Liang vd. 2023) tipiklikte tutmamıştı; etiketli modelde en güçlü bulgu bu. Kontrol sonuç görüldükten sonra eklendi; bu yüzden ana sonuç değil, 5. maddenin yorumunu sınıyor.

**Kimi mağdur edebilir? (yönergenin sorusu)**
- **Tipiklikte: ayrıntılı yorum yazan dürüst kullanıcılar ve kitap yorumcuları.** Yorumları incelemede bekler; moderatör yanılırsa gizlenir.
- **Etiketli modelde: sade kelimelerle yazan dürüst kullanıcılar** (yorum uzun olsa bile). Anadili İngilizce olmayanlar da bu grupta olabilir (dolaylı ölçü). Oran düşük, ama yük aynı gruba düşüyor.
- **Satıcılar:** ayrıntılı olumlu yorumları geciken satıcı haksız yere zarar görür (katalogdaki "masum satıcı").
- **Alıcılar:** sahtelerin çoğu kaçıyor (tipiklik %21 kesinlik, %21 yakalama); sahte yorumlar yayında kalır.
- **Yapay zekâ yardımıyla yazan dürüst kullanıcılar:** etiket "GPT-2 metni", "sahte yorum" değil. Gerçek hayatta sahtelerin çoğunu para karşılığı insanlar yazar; model onları kaçırır, dil modeliyle yazılmış dürüst yorumu işaretleyebilir.

**Kötüye kullanım ve mahremiyet:**
- Kural listesi ("even", "at least", "only problem") yayımlanırsa sahte üretenler bu kelimelerden kaçınmayı öğrenir. Raporda kurallar açıklama için verilir; sahada liste gizli tutulmalı.
- Yorum metinleri isim ve aile bilgisi içerebiliyor (ör. "my son's ..."); rapor ve sunumda örnek yorumlar kısaltılarak verilir. Veri Amazon'un kamuya açık yorumları ve GPT-2 metinleri; KVKK açısından kamuya açık olması kişisel veri olmadığı anlamına gelmez.

**Önlemler (sahaya çıkarsa):**
- Model yalnız incelemeye gönderir, silmez (Senaryo A); otomatik gizleme yok.
- Moderatöre skor değil gerekçe gösterilir; otomasyon yanlılığına karşı alarmların bir kısmı kör (işaretsiz) incelenir.
- Yorumcuya itiraz yolu.
- Bu tablo düzenli tekrarlanır. Tipiklik için uzun yorumlar ve kitap kategorisi, etiketli model için sade yazılmış yorumlar ayrı izlenir. Yanlılık modele özgü olduğu için model değişince ölçüm tekrarlanır.
- Uzunluk etkisini azaltan varyant (Karar 9 · Sonuçlar, sonradan keşif) bu orantısızlığı da azaltabilir; ana sonuç olmadığı için burada ölçülmedi.

**Neye güvenmiyoruz?**
- Etiketli ölçüm, tipiklik sonuçları görüldükten sonra yapıldı. Grup tanımları ve 1,25 kuralı ise önceden sabitti ve aynen uygulandı. Kısa × sade kesişim kontrolü ise tamamen sonradan eklendi.
- Dil sadeliği dolaylı bir ölçü; anadili bilgisi değil.
- 1,25 kuralı hukuki bir eşik değil, kaba bir kural.
- Gruplar birbirinden bağımsız değil (kitap yorumları uzun, kısa yorumlar daha sade). Kesişim kontrolü yalnız kısa × sade çifti için yapıldı; diğer çiftlerde hangisinin asıl neden olduğunu tablo ayırmıyor.

**Jüri sorarsa:**
- *"Modeliniz kimi cezalandırıyor?"* "Hangi modele baktığınıza bağlı. Etiketsiz yöntem uzun, ayrıntılı yorumları ve kitap yorumcularını genelin 2–3 katı; etiketli model sade kelimelerle yazılmış yorumları yaklaşık 3 katı incelemeye gönderiyor. Etiketli modelin yanlış alarmı genelde 5 kat az (%2,3'e %11,8). Yanlılık modele özgü; her model ayrı ölçülmeli."
- *"Sadelik etkisi aslında kısalık olmasın?"* "Kontrol ettik: kısa olmayan sade yorumlar da 2,5 kat işaretleniyor, sade olmayan kısa yorumlar işaretlenmiyor (1,17). Sonradan eklenen bir kontrol olduğunu da söylüyoruz."
- *"Eşiği hangi yöne kaydırdınız?"* "Daha çok alarm yönüne; çünkü alarm silme değil inceleme. Otomatik silme olsaydı kesinliği yüksek bir eşik seçerdik ve etiketsiz yöntemler o senaryoda hiç kullanılamazdı (Karar 10.4)."

---

## Adım 1 · İş problemi (kararlarla güncellenmiş hâli)

**Durum.** Bir e-ticaret platformunda yorumların bir kısmı otomatik üretilmiş metinler. Bunlar ürün puanını şişiriyor ve alıcıyı yanıltıyor. Platformun elinde etiketli örnek yok.

**1. Hangi karar?**
- Her gün gelen yorumlardan en şüpheli **%13** kısmı moderasyon ekibinin inceleme kuyruğuna alınır.
- Moderatör yorumu ya yayında tutar ya da gizler. Model hiçbir yorumu kendi başına silmez.
- Kararı güven ve güvenlik müdürü verir, uygulayan moderatörlerdir.

**2. Başarı neyle ölçülecek?**
- **İş hedefi (1.1):** Moderatörlerin incelediği yorumlarda bulunan sahte sayısı, rastgele incelemeden açıkça fazla olsun. Etiket toplamaya para harcamadan.
- **Teknik hedef (1.3):** %13 bütçede etiketsiz yöntem bütün seed'lerde lift > 1 versin; hedef olarak da etiketli modelin yakaladığı sahtelerin en az yarısını yakalasın.

**3. Kısıtlar**
- Etiket yok.
- Moderasyon kapasitesi sınırlı (%13 bir varsayım).
- Yanlış alarm masum satıcıyı ya da yorumcuyu cezalandırır; itiraz yolu gerekir.
- Veride zaman damgası, doğrulanmış alım bilgisi ve kullanıcı kimliği yok.
- Etiket sentetik: sahteler GPT-2 üretimi.
- Yorum metni kişisel veri içerebilir (KVKK).
- Teslim Hafta 13; ücretsiz Colab kullanılıyor.

**B planı:**
- `kagglehub` çalışmazsa veriyi elle indirip Drive'a koyarız.
- Etiketsiz yöntemler rastgeleyi geçemezse bunu bir bulgu olarak raporlarız.

---

## Kaynaklar
- UK DBT, *Fake online reviews research* (2023): https://www.gov.uk/government/publications/investigating-the-prevalence-and-impact-of-fake-reviews
- Luca & Zervas, *Fake It Till You Make It* (HBS): https://dash.harvard.edu/bitstreams/7312037d-b7d9-6bd4-e053-0100007fdf3b/download
- Mukherjee vd., *What Yelp Fake Review Filter Might Be Doing?* (ICWSM 2013): https://ojs.aaai.org/index.php/ICWSM/article/view/14389 · YelpChi oranı: https://odds.cs.stonybrook.edu/?p=552
- Salminen vd., *Creating and detecting fake reviews of online products* (2022): https://research.utu.fi/converis/portal/detail/Publication/174564970?lang=en_US
- H01 ders notu: iş anlayışının üç sorusu, lift, iş hedefi ↔ veri madenciliği hedefi ayrımı.
