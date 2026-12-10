## Karar 1 — Değerlendirme protokolü

**Ne karar verdik?**
- Modeller eğitim kümesinde **5 katlı tabakalı çapraz doğrulama** ile karşılaştırılır (`StratifiedKFold`, `shuffle=True`, `random_state=42`). Sonuçlar **ortalama ± standart sapma** olarak raporlanır.
- **Ana ölçüt PR-AUC.** ROC-AUC, kesinlik, duyarlılık, F1 ve doğruluk yan ölçüt olarak raporlanır.
- Her modelin **eğitim skoru da** raporlanır, doğrulama skoruyla arasındaki fark (`fark` sütunu) ayrıca gösterilir.
- Her tabloda iki **taban model** bulunur: "hepsi gerçek" (her yoruma çoğunluk sınıfı) ve "rastgele" (sınıf oranına göre yazı tura).
- Test kümesi en sonda, seçilmiş modellerle **bir kez** kullanılır.

**Neden?**
- **ÇD:** Tek bir bölmenin sonucu şansa bağlıdır. Beş farklı doğrulama katı hem ortalamayı hem oynaklığı gösterir. Tabakalama, %13'lük sahte oranının her katta korunmasını sağlar.
- **PR-AUC:** Veri dengesiz. Doğruluk yanıltıcı: "hepsi gerçek" tabanı tek sahteyi yakalamadan **0.870 doğruluk** alıyor. ROC-AUC da dengesiz veride iyimser (LogReg'de ROC 0.977, PR 0.919). PR-AUC doğrudan sahte sınıfı ne kadar iyi yakaladığımızı ölçer ve eşikten bağımsızdır. Eşik ayrı bir iş kararıdır (5. görev).
- **Eğitim skoru:** Eğitim ve doğrulama skoru birlikte okunmadan aşırı uyum görülemez (H8).
- **Taban modeller:** Bir skorun iyi olup olmadığı ancak bir çıtaya göre söylenebilir. Rastgele modelin PR-AUC'si sahte oranına eşittir: **çıta 0.13**.
- **Test en sonda:** Teste bakıp karar değiştirirsek test artık "görülmemiş veri" olmaz ve skor iyimserleşir (H9).

**Nasıl karar verdik?**
Hocanın H9 kurallarını (tabakalı k-kat, ortalama ± sapma, taban model, dengesiz veride PR-AUC, test bir kez) protokole çevirdik. Ölçme araçları `src/evaluation.py` içinde yazıldı: `cv_folds`, `cv_evaluate`, `baselines`, `results_table`, `pretty_table`, `test_evaluate`. Araç doğru mu diye taban modellerle kontrol ettik: rastgele tabanın PR-AUC'si 0.131, ROC-AUC'si 0.504, doğruluğu 0.776 çıktı. Bu değerler teorik beklentiyle (0.13, 0.50, 0.774) tutuyor.

**Neyi seçmedik?**
- **Tek eğitim/doğrulama bölmesi:** Sonuç tek bir şanslı ya da şanssız bölmeye bağlı kalırdı, sapma görülmezdi.
- **Ayarı testte yapmak:** Test kümesi sızar, skor iyimserleşir.
- **İç içe ÇD:** Ayar seçiminin iyimserliğini giderir, ama maliyeti 5 kat artar. Bunun yerine iyimserliği açıkça not ettik ve gerçek ölçümü teste bıraktık.
- **Ana ölçüt olarak doğruluk, F1 ya da ROC-AUC:** Doğruluk çoğunluk sınıfını ödüllendirir. F1 tek bir eşiğe (0.5) bağlıdır. ROC-AUC dengesiz veride iyimserdir.

**Jüri sorarsa:**
*"Doğruluğumuz 0.96, ama 'hepsi gerçek' diyen model de 0.87 alıyor. Bu yüzden doğruluğa değil PR-AUC'ye baktık. Onun çıtası 0.13, bizim modelimiz 0.919."*

---

## Karar 2 — Model ve ayar seçimi

**Ne karar verdik?**
İki model kurduk. İkisi de aynı TF-IDF temsilini kullanır (Karar 5: 1–2 gram, min_df = 3, max_df = 0.95, sublinear_tf):

| Model | Denenen ayarlar | Seçilen | ÇD PR-AUC | Eğitim PR-AUC | Fark |
|---|---|---|---|---|---|
| Lojistik regresyon (`class_weight="balanced"`) | C ∈ {0.1, 0.3, 1, 3, 10, 30, 100} | **C = 30** | **0.919 ± 0.007** | 0.999 | 0.081 |
| Multinomial Naive Bayes | alpha ∈ {0.01, 0.03, 0.1, 0.3, 1} | **alpha = 0.1** | 0.898 ± 0.004 | 0.993 | 0.095 |

**Neden bu iki model?**
- Hoca **en az iki model, en az biri açıklanabilir** istiyor (H6–H8). İki model de açıklanabilir: LogReg'de her kelimenin bir katsayısı var, NB'de her kelimenin sınıf olasılığı var.bunlardan "model şunu diyor, çünkü…" cümleleri çıkaracağız.
- İkisi de seyrek, yüksek boyutlu metin verisinde iyi bilinen, hızlı yöntemler.
- İkisi **farklı mantıkla** çalışıyor: LogReg ayırt edici (sınırı doğrudan öğrenir), NB üretici (her sınıfın kelime dağılımını öğrenir). Kıyaslama bu yüzden anlamlı.
- Aynı TF-IDF'i kullanmaları sayesinde fark temsilden değil modelden gelir.

**Nasıl karar verdik? (ayar arama)**
- `GridSearchCV` ile her aday değer, Karar 1'daki aynı 5 katla ve **yalnız eğitim kümesinde** denendi. Seçim kuralı **önceden** belirlendi: ortalama PR-AUC'si en yüksek olan.
- **C = 30 aralığın içinde mi?** İlk aramada aralık {0.1 … 10} idi ve en iyi değer üst kenarda (C = 10) çıktı. Kenarda çıkan bir değer, daha iyisinin aralığın dışında olabileceğini gösterir. Bu yüzden aralık {30, 100} ile genişletildi. Yeni arama C = 30'u seçti; C = 100 daha kötü çıktı. En iyi değer artık iki yandan da denenmiş durumda.
- **alpha = 0.1** ilk aramada aralığın ortasındaydı, genişletme gerekmedi.
- Genişletme de yalnız eğitim kümesinde yapıldı, test kümesine dokunulmadı.

**Bulgular:**
- İki model de çıtanın (0.13) yaklaşık **7 katı**.
- LogReg, NB'den **0.021** önde. Fark sapmaların yaklaşık 3 katı: tutarlı ama küçük.
- C = 10'dan 30'a geçmek PR-AUC'yi 0.917'den 0.919'a çıkardı. Bu artış sapmanın (0.007) altında, yani **pratikte aynı performans**. Eğitim–doğrulama farkı da değişmedi (0.082 → 0.081): daha büyük C aşırı uyumu artırmadı.
- 0.5 eşiğinde NB çok temkinli (kesinlik 0.964, duyarlılık 0.625), LogReg dengeli (0.866 / 0.827). Bu fark sıralama başarısından değil eşikten kaynaklanıyor (bkz. Karar 6).

**Neyi seçmedik?**
- **Karar ağacını ana model yapmak:** On binlerce TF-IDF sütununda ağaç ya çok derinleşip ezberler ya da budanınca zayıf kalır. Ağaç, d sorusu 3'te **yüzeysel ölçülerle** (uzunluk, noktalama vb.) kurulacak; orada hem iyi çalışır hem okunabilir kurallar verir.
- **kNN:** Yüksek boyutlu seyrek metinde uzaklıklar anlamını yitirir, tahmin de yavaştır.
- **Rastgele orman / gradient boosting:** Daha güçlü olabilirler ama açıklanabilirliği zayıflatırlar. Amacımız en yüksek skoru değil, açıklanabilir ve savunulabilir bir modeli bulmak. Doğrusal model zaten 0.919 veriyor.
- **ComplementNB:** Dengesiz metin için önerilen bir NB türü. Yine de klasik MultinomialNB'yi ders içeriğiyle uyumlu olduğu için tercih ettik. İki NB'yi kıyaslamak ana soruya katkı sağlamıyor.
- **C = 30 yerine daha sade bir değer seçmek** (ör. sonuçları sapma içinde kalan en küçük C'yi almak): Seçim kuralını önceden koymuştuk. Sonuçları gördükten sonra kuralı değiştirmek, sonuca göre karar vermek olurdu. Bunun yerine C = 10 ile 30'un pratikte eşit olduğunu açıkça yazdık.

**Jüri sorarsa:**
- *"C = 30'un en iyi olduğunu nereden biliyorsunuz?"* → "Önce 0.1–10 arasını denedik, en iyi değer kenarda çıktı. Aralığı 100'e kadar genişlettik; 30 seçildi, 100 daha kötü çıktı. Yani 30'un iki yanı da denendi. Ama 10 ile 30 arasındaki fark sapmanın altında, ikisi pratikte aynı."
- *"Neden iki model de aynı TF-IDF'i kullanıyor?"* → "Farkın temsilden değil modelden geldiğinden emin olmak için."

---

## Karar 3 — TF-IDF ve modeli Pipeline içinde kurmak

**Ne karar verdik?**
Her model, TF-IDF ve sınıflandırıcıdan oluşan tek bir `Pipeline` olarak kuruldu:

```python
Pipeline([("tfidf", F.tfidf()),
          ("clf", LogisticRegression(max_iter=2000, class_weight="balanced"))])
```

`cross_validate` ve `GridSearchCV`'ye ham metin verilir. Vektörleştirmeyi Pipeline kendisi yapar.

**Neden?**
TF-IDF veriden bir şey öğrenir: sözlük ve kelime nadirlikleri (IDF). Bunu bütün eğitim kümesinde bir kez öğrenip sonra ÇD yaparsak, her doğrulama katının kelimeleri sözlüğe önceden girmiş olur. Doğrulama artık "görülmemiş veri" olmaz. Bu, H3'teki sızıntının ilk biçimi: ön işlemeyi bölmeden önce yapmak.

Pipeline her katta TF-IDF'i **yalnız o katın eğitim kısmına** fit eder, doğrulama kısmına yalnız `transform` uygular. Testte de TF-IDF yalnızca eğitimde öğrendiği sözlüğü kullanır. Hocanın H3'teki cümlesiyle: kural unutulamaz, "yapı sizin yerinize hatırlar".

**Neyi seçmedik?**
- **Önce bütün eğitimi vektörleştirip sonra ÇD yapmak:** Kısa ama sızıntılı ve hata vermeden yanlış sonuç üretir.
- **Elle kat döngüsü yazmak:** Doğru olur, ama her model ve her ayar için tekrar yazılır. Tek bir `fit_transform` hatası sızıntıya yol açar ve bunu fark etmeyiz.

**Jüri sorarsa:**
*"Pipeline'ı modeli iyileştirmek için değil, 'önce böl, sonra uydur' kuralını yapı gereği garanti etmek için kurduk."*

---

## Karar 4 — Sınıf dengesizliğiyle başa çıkma

**Ne karar verdik?**
- LogReg'de `class_weight="balanced"` kullanıldı: sahte yorumlardaki hata, oranları ters orantılı olarak daha ağır cezalandırılır.
- NB'nin böyle bir ayarı yok; sınıf oranını (%13) olduğu gibi kullanır.
- SMOTE ya da başka yeniden örnekleme yapılmadı.
- Doğrulama katları ve test kümesi **hiçbir zaman dengelenmez**; gerçek oranla (%13) değerlendirilir.

**Neden?**
- Dengesizlik düzeltilmezse model "gerçek" demeye kayar. Etkisini NB'de görüyoruz: 0.5 eşiğinde sahtelerin %37'sini kaçırıyor (duyarlılık 0.625). LogReg aynı eşikte dengeli (duyarlılık 0.827).
- `class_weight` veriyi değiştirmez, yalnız hatanın ağırlığını değiştirir. Sızıntı riski yoktur ve Pipeline'a ek bir adım gerektirmez.
- Test gerçek dünyayı temsil etmeli. Gerçek dünyada yorumların yaklaşık %13'ü sahte (Karar 1–2), dengelenmiş bir test performansı olduğundan iyi gösterirdi (H9).

**Neyi seçmedik?**
- **SMOTE:** Komşu örneklerin arasına yapay örnek üretir. Seyrek TF-IDF vektörlerinde bu "yapay yorumlar" hiçbir gerçek metne karşılık gelmez. Ayrıca yalnız eğitimde ve her katın içinde uygulanması gerekir (hocanın kuralı), bu da ek bir kütüphane (`imblearn`) ve karmaşıklık demek. `class_weight` aynı amaca daha sade yoldan ulaşıyor.
- **Alt örnekleme (gerçek yorumları atmak):** Bilgi kaybı demek.
- **NB'nin eşiğini şimdi ayarlamak:** Eşik bir iş kararıdır ve ÇD aşamasında değil, 5. görevde alarm bütçesiyle (%13) birlikte verilecek. PR-AUC eşikten bağımsız olduğu için model karşılaştırmamızı etkilemiyor.

**Jüri sorarsa:**
*"NB'nin duyarlılığı neden bu kadar düşük?"* → "NB %13'lük sınıf oranını olduğu gibi kullanıyor ve 0.5 eşiğinde sahte demekten çekiniyor. Sıralama başarısı (PR-AUC 0.898) iyi; sorun eşikte. Eşiği alarm bütçesine göre seçince bu fark kapanacak."

---
**Karar 5 — Modelden kural çıkarma yöntemi**

**Ne karar verdik?**

- Her modelin sahte ve gerçek yönündeki en güçlü 20 terimi çıkarıldı. LogReg'de ağırlık katsayı; NB'de log P(terim | sahte) − log P(terim | gerçek).
- Her terim bir kurala çevrildi (EĞER yorumda X geçiyorsa → sahte/gerçek) ve üç sayıyla sınandı: -kapsama (kaç eğitim yorumunda geçiyor), doğruluk (bunların kaçı sahte), kararlılık (model 5 eğitim katında yeniden eğitilince terim kaç kez yine ilk 20'de).
- Kural olarak okunacak terimler en az 100 eğitim yorumunda (≈ %0,6) geçenlerle sınırlandı. Filtresiz tablolar ( en az 100 eğitim yorumuyla sınırlandırılmamış hali) da saklandı.
- Hepsi eğitim kümesinde yapıldı, test kapalı. Kurallar testten önce sabitlendi.

**Neden?**

- Hoca kuralın alan diliyle yorumlanmasını (H6) ve kural listesinde kapsama ile doğruluğun verilmesini (H8) istiyor.
- **Katsayı tek başına yanıltıcı.** "the" en büyük katsayılardan birine sahip, ama "the" geçen yorumların yalnız %14,7'si sahte (taban %13). Katsayı kelimenin yoğunluğunu ölçüyor, "geçiyor mu?" kuralının isabetini değil. Kapsama ve doğruluk bu farkı görünür kılıyor.
- **Asgari kapsama:** Filtresiz NB listesinin sahte yönü 8–25 yorumluk nadir çiftlerden oluşuyordu ("am 32d", "trs 80"; hepsi %100 sahte). Gerçek yorumda hiç geçmeyen terimin oranı şişiyor ve küçük alpha (0,1) bunu yumuşatmıyor (H8: sıfır sayım). 10 yorumluk bir "%100" tesadüf olabilir; 100 yorumda oran güvenilir hale gelir.

**Nasıl karar verdik?** Önce filtresiz tablolara baktık ve NB'nin nadir terimlere takıldığını gördük. Eşiği bunun üzerine koyduk; yani eşik sonuçlar görüldükten sonra kondu. Bu yüzden iki tabloyu birlikte raporluyoruz. Filtre modeli değiştirmiyor, yalnızca hangi terimleri kural olarak okuduğumuzu değiştiriyor. Kontrol: LogReg'in gerçek listesi filtreden sonra hiç değişmedi, sahte listesinde yalnız 60–95 yorumluk dört terim düştü. Yani filtre LogReg'i etkilemedi, yalnız NB'nin sıralamasını düzeltti.

**Neyi seçmedik?**

- **Yalnız katsayıya bakmak:** "the" örneğindeki yanılgıya yol açar.
- **NB'nin alpha'sını açıklama için büyütmek:** alpha PR-AUC'ye göre seçildi. Açıklamayı güzelleştirmek için modeli değiştirmek, açıkladığımız modeli başka bir model yapar.
- **Filtresiz NB listesini kural olarak kullanmak:** Verinin %0,15'inden azını kapsayan tesadüfi çiftler.
- **Tek yorumu tek kelimeyle açıklamak:** Örnek sahte yorumda (olasılık 0,98) hiçbir terimin katkısı 0,5'i geçmiyor; karar birçok küçük sinyalin toplamı.

**Bulgular:**

- **Model konuyu değil üslubu okuyor.** En güçlü terimler bağlaç ve edat. Durak kelimeleri silmeme kararını (Karar 5) doğruluyor.
- **Gerçek yönü (en net):** Karşıtlık, zaman ve karşılaştırma ifadeleri. LogReg: "even" (1.422 yorum, %98,5 gerçek, 5/5), "after" (1.505, %97,8, 5/5), "though" (752, %98,9, 4/5). NB: "at least" (244, %100, 5/5), "less than" (167, %100, 5/5), "under" (367, %99,5, 5/5).
- **Sahte yönü:** Değerlendirme klişeleri. NB: "only problem" (167, %71, 5/5), "well developed" (118, %76, 5/5), "will keep" (167, %75, 5/5; LogReg'de de ilk sırada). Kitap yorumu kalıpları da var ("characters were", "story is"). Seyreltme kategori × puan katmanlı olduğu için her kategoride sahte oranı aynı; bu terimler bir kategori etkisi değil, kitap yorumları içindeki GPT-2 klişeleri.
- **İki model:** Sahte yönünde 3/20 ortak terim ("will keep", "the only", "the pieces"). Gerçek yönünde 0/20, ama tema aynı: LogReg tek işlev kelimelerini ("at", "no"), NB bunların geçtiği ifadeleri ("at least", "and no") seçiyor.

**Jüri sorarsa:**

- "'the' sahteliği mi gösteriyor?" → "Hayır. Katsayısı büyük ama 'the' geçen yorumların sahte oranı tabanla aynı. Model 'the'nin yoğunluğuna dayanıyor; tek başına kural olarak işe yaramıyor."
- "100 eşiğini neden sonradan koydunuz?" → "NB'nin nadir terimlere takıldığını ancak tabloyu görünce fark ettik. Bu yüzden iki tabloyu da gösteriyoruz; filtre modeli değil, yalnız okuduğumuz terimleri değiştiriyor."

---

## Karar 6 — Eşik: %13 alarm bütçesi
 
**Ne karar verdik?**
- **Ana eşik %13 alarm bütçesi:** Her modelin en şüpheli %13 yorumu "sahte" sayılır.
- **Ana model LogReg** (ÇD PR-AUC 0,919). NB ikinci model olarak raporlanır.
- İki karar da **test açılmadan**, eğitimin katlar dışı tahminleriyle verildi; test sonucuna göre değiştirilmez.
 
**Neden?**
- **Eşik bir iş kararıdır (H9).** Platform her alarmı bir insana inceletir; inceleme kapasitesi sınırlıdır. Bütçe bu kapasiteyi temsil eder. Alarm silme değil, incelemeye göndermedir.
- **Adil karşılaştırma:** Bütçeyle iki model aynı sayıda alarm verir.
- **Proje bütünlüğü:** Etiketsiz yöntemler de %13 bütçeyle ölçülüyor (`kararlar.md`, Karar 2–3).
 
**Nasıl karar verdik?**
1. Eğitimdeki her yorum, onu görmemiş modelden skor aldı (5 kat, `cross_val_predict`). Eşiği eğitimde aramak meşrudur; yasak olan teste bakmaktır (H9).
2. Bütün olasılık eşikleri tarandı, F1'i en yükselten bulundu.
3. Bu en iyi olasılık eşiği ile %13 bütçe karşılaştırıldı.
4. **Seçim kuralı (önceden):** En iyi olasılık eşiği bütçeden belirgin biçimde iyiyse (F1 farkı ÇD sapmasını aşarsa) hangi hatanın daha pahalı olduğu tartışılır; değilse iş gerekçesi olan bütçe seçilir.
 
| Model | Aday | Eşik | Alarm oranı | Kesinlik | Duyarlılık | F1 |
|---|---|---|---|---|---|---|
| LogReg | F1 en iyi | 0,57 | %11,8 | 0,891 | 0,808 | 0,848 |
| LogReg | %13 bütçe | 0,43 | %13,0 | 0,839 | 0,839 | 0,839 |
| NB | F1 en iyi | 0,23 | %12,6 | 0,833 | 0,808 | 0,821 |
| NB | %13 bütçe | 0,21 | %13,0 | 0,820 | 0,820 | 0,820 |
 
- **Bütçenin F1 kaybı LogReg'de 0,009, NB'de 0,001.** İkisi de F1'in ÇD sapmasından (±0,015) küçük → kurala göre bütçe seçildi.
- **NB'de bütçe zaten en iyi nokta:** iki eşik neredeyse aynı (0,23 ve 0,21). NB'nin en iyi eşiği 0,5'in çok altında; olasılıkları aşağı kayık.
- **LogReg'de eşik kritik değil:** F1 eğrisi 0,3–0,8 arasında düz; olasılıklar 0'a ve 1'e yığılmış (C = 30).
- **LogReg'de F1 en iyi eşiğin bedeli:** alarm %11,8'e iniyor, duyarlılık 0,839 → 0,808 düşüyor (≈ 70 sahte daha kaçıyor). F1 bunu iki hata eşit pahalıymış gibi değerlendiriyor.
- **Eşit bütçede modeller arası F1 farkı 0,019**, PR-AUC farkıyla (0,021) tutarlı.
- **Yanlış alarmın bedeli:** LogReg bütçede 365 gerçek yorumu (gerçeklerin %2,4'ü) incelemeye gönderiyor.
 
**Yol: PR-AUC'den eşiğe**
1. **Model seçimi eşikten bağımsız yapıldı (Karar 2).** PR-AUC bütün eşiklerin özeti: "model sahteleri ne kadar iyi sıralıyor?" LogReg 0,919, NB 0,898.
2. **5.1 tablosundaki kesinlik, duyarlılık ve F1 sklearn'ün varsayılan 0,5 eşiğine bağlıydı.** NB'nin 0,625 duyarlılığı bu yüzden; sıralaması değil eşiği sorunluydu.
3. **Eşik ayrı bir karar olarak, eğitimin katlar dışı skorlarında verildi:** tarama → en iyi olasılık eşiği → bütçeyle karşılaştırma → seçim kuralı.
4. **Bütçe, PR eğrisi üzerindeki bir nokta.** PR-AUC sıralamayı bütün eşiklerde özetler; bütçe bu eğrinin "%13 alarm" noktasıdır. Eşit bütçede LogReg 1.901, NB 1.857 sahte yakalıyor: PR-AUC'deki sıralama bu noktada da korunuyor.
 
**Eksik kaldığımız yerler:**
- **Seçim kuralı taramayı gördükten sonra yazıldı.** Bütçenin iş gerekçesi (kapasite, `kararlar.md` Karar 2–3) önceden vardı; "F1 farkı ÇD sapmasını aşarsa" kuralı ise ilk tarama sonuçları görüldükten sonra yazıya döküldü. Kural sonucu değiştirmiyor (fark 0,009), ama önceden kaydedilmiş bir kural değil.
- **F1 en iyi eşik aynı skorlarda hem bulundu hem ölçüldü.** Bu, rakibi biraz iyimser gösterir; gerçek kazanç 0,009'dan da küçük olabilir. Temiz yol: eşiği her katın eğitim kısmında bulup doğrulama kısmında ölçmek (iç içe ÇD).
- **Karşılaştırmadaki ±0,015, 0,5 eşiğindeki F1'in ÇD sapması.** İki kuralı kat kat ölçüp eşleştirilmiş farkın sapmasına bakmak daha doğru olurdu; burada yaklaşık bir ölçü olarak kullanıldı.
- **%13 kapasite bir varsayım.** Gerçek bir platformun inceleme kapasitesi ya da hata maliyetleri elimizde yok. Bütçenin sahte oranına eşit olması da bizim seyreltme seçimimizden geliyor (Karar 1); gerçek dünyada sahte oranı bilinmez ve değişir. 7. görevde %5 oranıyla bu varsayımı sınayacağız.
- **Olasılıklar kalibre değil.** "0,7 = %70 sahte" diye okunamaz. Bütçe sıraya baktığı için sonucu etkilemiyor, ama maliyet temelli bir eşik kullanmak istesek önce kalibrasyon gerekirdi.
- **Testte bütçe, test kümesinin tamamına birlikte uygulanıyor.** Gerçek kullanımda yorumlar parti parti gelir; her partide en şüpheli %13 seçilir ve eşik partiden partiye oynar.
 
**Neyi seçmedik?**
- **F1'i en yükselten eşik:** F1 iki hatayı eşit pahalı sayar ve alarm sayısını kapasiteden bağımsız bırakır. Kazancı sapmanın altında.
- **sklearn'ün varsayılanı 0,5:** Tarama 0,5'i de kapsıyor; en iyi eşik tanım gereği ondan kötü olamaz. 5.1 tablosundaki kesinlik, duyarlılık ve F1'in bu eşikle hesaplandığı unutulmamalı (NB'nin 0,625 duyarlılığı bu eşiğin sonucu).
- **Eşiği testte seçmek:** Test sızar (H9).
- **Daha düşük bütçeler (%1–%10):** 7. görevde duyarlılık analizi olarak raporlanacak. Ana bütçe sahte oranına eşit: beklenen sahte sayısı kadar alarm.
 
**Jüri sorarsa:**
- *"Başka eşik denediniz mi?"* → "Bütün olasılık eşiklerini eğitimde taradık. F1'i en yükselten eşik bütçeden yalnız 0,009 iyi, bu da ÇD sapmasının altında. Bu yüzden iş gerekçesi olan bütçeyi seçtik."
- *"Teste baktınız mı?"* → "Hayır. Eşik ve ana model test açılmadan sabitlendi."
 
---
 ## Karar 7 — Test değerlendirmesi ve sonuç
 
**Ne yaptık?**
Model (LogReg C = 30, NB alpha = 0,1), ana eşik (%13 bütçe) ve ana model (LogReg) sabitlendikten sonra test kümesi **bir kez** açıldı (5.809 yorum, 755'i sahte, %13). Test dengelenmedi. Raporlanan: iki model ana eşikte, rakip olarak eğitimde bulunan F1 en iyi olasılık eşiği, iki taban model, karışıklık matrisleri, ÇD–test karşılaştırması, ROC ve PR eğrileri.
 
**Neden böyle?**
- Hocanın değerlendirme için "olmazsa olmaz" listesi (H9): karışıklık matrisi, seçilen ölçüt ve gerekçesi, "hepsi çoğunluk" karşılaştırması, ortalama ± sapma. İlk üçü burada, sonuncusu ÇD tablosunda (5.1).
- Test, seçimlerin hiçbirine katılmadığı için modelin görülmemiş veride ne yapacağının tek dürüst ölçüsü.
 
**Sonuçlar:**
 
| Model | Kural | PR-AUC | Yakalanan / 755 | Kaçan | Yanlış alarm | Kesinlik | Duyarlılık | F1 |
|---|---|---|---|---|---|---|---|---|
| **LogReg** | **%13 bütçe** | **0,925** | **635** | **120** | **120** | 0,841 | 0,841 | 0,841 |
| LogReg | F1 en iyi (0,566) | 0,925 | 619 | 136 | 82 | 0,883 | 0,820 | 0,850 |
| NB | %13 bütçe | 0,897 | 615 | 140 | 140 | 0,815 | 0,815 | 0,815 |
| NB | F1 en iyi (0,226) | 0,897 | 620 | 135 | 163 | 0,792 | 0,821 | 0,806 |
| Taban: hepsi gerçek | — | 0,130 | 0 | 755 | 0 | — | 0 | 0 |
| Taban: rastgele | — | 0,134 | 115 | 640 | 631 | 0,154 | 0,152 | 0,153 |
 
- **Tabana göre:** LogReg'in PR-AUC'si rastgelenin yaklaşık 7 katı. "Hepsi gerçek" 0,870 doğruluk alıyor ama tek sahte yakalamıyor; LogReg 0,959 doğrulukla 755 sahteden 635'ini yakalıyor.
- **Karışıklık matrisi (LogReg, bütçe):** Sahtelerin %84'ü yakalandı, 120'si kaçtı. 755 alarmın 120'si yanlış; bu, gerçek yorumların %2,4'ü (120 / 5.054). Eğitimdeki oranla (%2,4) aynı.
- **ÇD iyimser çıkmadı:** LogReg ÇD 0,919 → test 0,925 (+0,006), NB 0,898 → 0,897 (−0,002). İkisi de ÇD sapmasının içinde. Ayar seçiminin iyimserliği küçükmüş.
- **Modeller:** Eşit bütçede LogReg 20 sahte daha yakalıyor, 20 yanlış alarm daha az veriyor. PR eğrisinde LogReg hemen her noktada NB'nin üstünde.
- **Rakip eşik testte:** LogReg'de F1 en iyi eşik yine +0,009 F1 veriyor (eğitimdekiyle aynı). NB'de ise testte **bütçeden kötü** (0,806 < 0,815): eğitimde bulunan sabit 0,226 testte %13,5 alarm verdi. Sabit olasılık eşiği yeni veriye taşınınca kayabiliyor; bütçe alarm sayısını sabit tuttuğu için bundan etkilenmiyor. Karar değişmedi; bu yalnız bir gözlem.
- **ROC ve PR:** ROC'da iki model neredeyse üst üste (0,98 ve 0,97). PR eğrisi farkı daha açık gösteriyor (0,93 ve 0,90). Dengesiz veride PR'yi ana ölçüt seçmemizin (Karar 9) görsel kanıtı.
 
**Neye güvenmiyoruz?**
- **Test tek bir bölme:** Test sonucunun sapması yok; 0,925 tek bir sayı. 7. görevde 5 seed × 2 oran ile tekrarlanacak. → Kapandı (Karar 9): 5 seed'de PR-AUC 0,923 ± 0,006.
- **Testin ÇD'den biraz yüksek çıkması modelin "daha iyi" olduğu anlamına gelmiyor;** fark sapmanın içinde, şans payı.
- **Sonuç bu veri kümesine özgü:** GPT-2 metinleri, Amazon kategorileri, %13 sahte oranı.
 
**Jüri sorarsa:**
- *"Teste kaç kez baktınız?"* → "Bir kez. Model, ayar, eşik ve ana model test açılmadan sabitlendi."
- *"Model gerçekte ne yapar?"* → "Platform en şüpheli %13'ü incelerse, sahtelerin %84'ünü yakalar; incelenen her 100 yorumun 84'ü gerçekten sahte olur. Gerçek yorumların %2,4'ü yanlışlıkla incelemeye düşer."
--- 

## Karar 8 — Bilgi kaynakları: sinyal nereden geliyor?
 
**Ne yaptık?**
Katalogdaki iki soruyu (d, 🔎) ölçtük: "Metin dışı sütunlar tek başına ne kadar götürüyor?" ve "İçeriğe bakmadan ayırt edilebiliyor mu, içerikle fark ne kadar?". Aynı algoritmayı (budanmış karar ağacı, `class_weight="balanced"`) üç girdiyle kurduk: puan + kategori, 8 yüzeysel ölçü, TF-IDF. Ayarlar (derinlik, en küçük yaprak) yalnız eğitimde, aynı 5 katta, PR-AUC'ye göre seçildi; test bu modeller için bir kez açıldı.
 
**Neden aynı algoritma?** Girdi ile algoritma birlikte değişirse farkın hangisinden geldiği bilinemez. Algoritma sabitken fark yalnız bilgi kaynağından gelir.
 
| Model | ÇD PR-AUC | Test PR-AUC | Testte yakalanan / 755 (%13 bütçe) |
|---|---|---|---|
| Taban (rastgele) | 0,131 | 0,134 | 115 |
| Ağaç: puan + kategori | 0,127 ± 0,002 | 0,126 | 87 |
| Ağaç: yüzeysel | 0,418 ± 0,021 | 0,449 | 336 |
| Ağaç: TF-IDF | 0,491 ± 0,013 | 0,464 | 340 |
| LogReg: TF-IDF | 0,919 ± 0,007 | 0,925 | 635 |
 
**Bulgular:**
- **Puan ve kategori hiçbir şey taşımıyor:** PR-AUC rastgeleyle aynı. EDA'daki beklentiyi doğruluyor ve seyreltmenin (Karar 6) yapay bir "puan → sahte" sinyali yaratmadığını gösteriyor.
- **Biçimde sinyal var ama zayıf:** Yüzeysel ağaç rastgelenin ~3 katı; testte sahtelerin %45'ini yakalıyor (LogReg %84). Sahteler daha kısa (ortanca 177 / 223 karakter) ve daha kısa kelimelerle yazılmış (3,95 / 4,31 harf).
- **Kaynak izi (H3):** Biçim tek başına 0,42'de kalıyor; LogReg'in 0,919'u biçim izinden değil, kelime seçiminden geliyor. 4. görevin bulgusuyla (bağlaçlar, kalıplar) tutarlı.
- **Algoritma metinde belirleyici:** Aynı kelimelerle ağaç 0,49, LogReg 0,919. Ağaçla kelimeler biçimi ancak biraz geçiyor (testte 340'a 336). Ağaç birkaç güçlü bölmeyle karar verir; metindeki sinyal ise birçok küçük kelime katkısının toplamı (4. görev). Karar 2'deki "ağacı metinde ana model yapmadık" gerekçesinin sayısal kanıtı.
- **Ağaç TF-IDF'te ezberliyor:** eğitim–doğrulama farkı 0,235 (LogReg 0,081).
 
**Ağaçtan kural (okunur ağaç, derinlik 3):**
- EĞER ortalama kelime uzunluğu > 4,07 harf VE yorum 316 karakterden uzunsa → **gerçek** · 3.537 yorum · sahte oranı %1,9 (yani %98 gerçek).
- EĞER ortalama kelime uzunluğu ≤ 4,07 harf VE yorum 63 karakterden uzunsa → **sahte yönü** · 5.085 yorum · sahte oranı ≈ %28 (taban %13'ün ~2 katı).
- **Model şunu diyor, çünkü:** Uzun kelimelerle yazılmış uzun yorumlar neredeyse hep insan yazımı; GPT-2 kısa kelimelerle orta uzunlukta metin üretmiş. Mekanizmayı kesin bilmiyoruz; olası açıklama, dil modelinin sık (ve genelde kısa) kelimeleri tercih etmesi ve üretim uzunluğunun sınırlanmış olması.
- **Okunurluğun bedeli:** derinlik 3'te PR-AUC 0,418'den 0,279'a düşüyor.
 
**Ayar kontrolü:** Yüzeysel ağaçta seçilen derinlik (12) ve TF-IDF ağacında (40) aralığın üst kenarında. Aralık genişletilmedi: son adımdaki kazanç ÇD sapmasının altında (yüzeysel 8 → 12: +0,007, sapma 0,021; TF-IDF 20 → 40: +0,002, sapma 0,013), eğri düzleşmiş; eğitim–doğrulama farkı ise büyüyor. Puan + kategori ağacında bütün ayarlar taban düzeyinde, seçim anlamsız.
 
**Korelasyon (H7):** Karakter sayısı, kelime sayısı ve cümle sayısı aynı şeyi (uzunluk) ölçüyor (r = 1,00 ve 0,88). Ağaç bunlardan birini seçince ötekiler önemsiz görünür; önem tablosu "model uzunluğa dayanıyor" diye okunmalı, tek tek sütunlara değil.
 
**Neyi seçmedik?**
- **Girdileri farklı algoritmalarla kurmak:** Fark girdiden mi algoritmadan mı, ayrılamazdı.
- **Üç kaynağı birlikte (TF-IDF + yüzeysel + puan/kategori):** Katalogdaki sorular kaynakları ayrı ayrı soruyor; birleşik model d2 varyantının konusu.
- **En iyi yüzeysel ağaçtan kural çıkarmak:** derinlik 12'de yüzlerce yaprak var, okunamaz.
 
**Neye güvenmiyoruz?**
- Yüzeysel ölçüler 8 taneyle sınırlı; daha zengin bir biçim seti daha yüksek çıkabilirdi.
- Uzunluk farkı GPT-2'nin üretim ayarlarının izi olabilir; gerçek dünyadaki sahte yorumlara genellenemez.
 
**Jüri sorarsa:**
- *"Puan ve kategori işe yarıyor mu?"* → "Hayır, PR-AUC rastgeleyle aynı (0,127)."
- *"Model sadece uzunluğa mı bakıyor?"* → "Hayır. Biçim tek başına 0,42'de kalıyor; aynı ağaç kelimelerle de 0,49. Kelimelerin asıl gücü, çok sayıda küçük sinyali toplayabilen LogReg'de ortaya çıkıyor: 0,919."
 
---
## Karar 9 — d3'ün 3. yolu: etiketli model 10 bölmede

**Ne karar verdik?**
- 04'te seçilen ana model (TF-IDF + LogReg, C = 30, `class_weight="balanced"`), etiketsiz yöntemlerin (06, `kararlar.md` Karar 9) ölçüldüğü **aynı 10 bölmede** çalıştırıldı: 2 sahte oranı (%13 ana, %5 zor senaryo) × 5 seed (42, 7, 123, 2024, 99).
- Her bölmede model **o bölmenin eğitim kümesinde** sıfırdan eğitildi, test kümesi bir kez skorlandı. Test dengelenmedi (%13 ya da %5 gerçek oranda).
- Ana bütçe iki oranda da **%13** (`kararlar.md`, Karar 2); %1, %2, %5 ve %10 bütçeleri duyarlılık analizi olarak kaydedildi.
- Çıktı: 06'nın beklediği biçimde 10 dosya (`alarm_etiketli_<oran>_<seed>.csv`, `E.alarm_table` biçimi) + iki özet (`etiketli_10_bolme_ozet.csv`, `etiketli_10_bolme_butceler.csv`).

**Neden?**
- **Yönerge (d3 🛠):** Üç yol zorunlu: 1) gerçekçi oran (`kararlar.md`, Karar 1) 2) en az iki etiketsiz yöntem (`kararlar.md`, Karar 9) 3) **aynı veride 5. adımın etiketli modeli**. Karşılaştırma "yakalanan ↔ yanlış alarm, rastgele beklentisiyle; hepsi aynı bölmede, tek tabloda". 3. yol olmadan ek çıktı tablosu eksik kalır.
- **"Aynı bölme" şartı:** Katalogdaki tanım: "Farklı bölmede ölçülen iki sonuç karşılaştırılamaz." Etiketsiz yöntemler 10 bölmede ölçüldüğü için etiketli model de aynı 10 bölmede ölçüldü.
- **`kararlar.md` Karar 3 tanım gereği 5 seed istiyor:** "Bütün seed'lerde rastgeleyi geçmeli" ve "etiketlinin yakaladığının yarısı" her seed için hesaplanıyor.
- **Testin sapması:** 04'te test tek bölmedeydi (Karar 7, "neye güvenmiyoruz"). 5 seed ile ortalama ± sapma verilebiliyor (H9).
- **%5 oranında az sahte var** (testte 266): tek bölmenin sonucu şansa açık.

**Nasıl yaptık?**
1. Her bölme `D.load_split(df, oran, seed)` ile okundu: 02'nin sabit bölme dosyaları, 06'nınkilerle aynı.
2. Model `clone(logreg_en_iyi)` ile kuruldu: 04'teki ayarların aynısı, eğitilmemiş kopya. TF-IDF Pipeline içinde, yalnız o bölmenin eğitimine fit edildi (H3).
3. `E.alarm_table` her bütçede yakalanan, yanlış alarm ve rastgele beklentisini; `E.test_evaluate(budget=%13)` karışıklık matrisi sayılarını ve PR-AUC'yi verdi.
4. **Kontrol:** Seed 42 / %13, 04'teki testle aynı bölme. Sonuç birebir tuttu (PR-AUC 0,925, 755 sahteden 635'i); döngü 04'teki modelin aynısını kuruyor.

**Sonuçlar (%13 bütçe, 5 seed ortalaması ± sapma).** "Rastgeleye göre kat": %13 bütçede yakalanan sahte ÷ rastgele seçimin beklentisi (06'daki `kat_ort` ile aynı ölçü).

| Oran | Testte sahte | PR-AUC | Yakalanan sahte, rastgeleye göre kat | Yakalanan | Yanlış alarm | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|---|---|
| %13 | 755 | 0,923 ± 0,006 | 6,5 kat | 637 ± 4 | 118 ± 4 | 0,844 ± 0,006 | 0,844 ± 0,006 |
| %5 | 266 | 0,819 ± 0,018 | 6,9 kat | 240 ± 5 | 452 ± 5 | 0,347 ± 0,007 | 0,902 ± 0,019 |

- **%13'te sonuç şans değil:** sapma 0,006, ÇD'dekiyle (0,007) aynı büyüklükte; 04'teki tek bölmelik test (0,925) ortalamanın ortasında. Karar 7'teki "test tek bölme" zayıflığı kapandı.
- **%5'te PR-AUC düşük görünüyor ama model zayıflamadı:** PR-AUC'nin tabanı verideki sahte oranına eşit (0,13 ve 0,05); iki oranın PR-AUC'si doğrudan karşılaştırılamaz (tabana oranla 0,923 / 0,13 ≈ 7 kat, 0,819 / 0,05 ≈ 16 kat). Sapma 3 kat büyük: az sahte, oynak sonuç.
- **%5'te kesinliği düşüren model değil, bütçe:** %13 bütçe ≈ 692 alarm veriyor, veride 266 sahte var. Ulaşılabilecek en yüksek kesinlik ≈ 0,38; model bunun ≈ %90'ına ulaşıyor. Masum yorumların %13 oranında %2,3'ü, %5 oranında %8,9'u işaretleniyor.

**Bütçe tablosu (duyarlılık analizi):**
- Model en emin olduğu yorumlarda neredeyse hiç yanılmıyor: %13 oranında %1–%2 bütçede bütün alarmlar sahte, %5 bütçede ≈ %99'u.
- **Güvenli bütçe sahte oranına bağlı:** %5 bütçe, sahte oranı %13 iken ≈ %99 kesinlik, %5 iken ≈ %75 veriyor. Platform gerçek oranı bilmediği için "güvenli" bir bütçeyi önceden seçemez. Bu, Karar 6'teki eşiğin yönü tartışmasının sayısal kanıtı: otomatik silme gibi bir kullanımda sabit bütçe değil, kesinliği koruyan bir olasılık eşiği seçilmeli.

**06 ile birleşme ve d3'ün cevabı:** 06 bu 10 dosyayı okuyup ana tabloya (8.3.a) etiketli satırı ekledi; LogReg satırı bizim özetimizle birebir aynı. %13 bütçede etiketsiz yöntemlerin etiketliye oranı (5 seed): tipiklik ≈ 0,25 (%13 oranda) ve ≈ 0,17 (%5); IF ve LOF ≈ 0,14–0,15, rastgele seçimle aynı düzeyde. `kararlar.md` Karar 3'ün "en az yarısı" hedefini hiçbir yöntem karşılamıyor; "bütün seed'lerde rastgeleyi geçmek" ölçütünü yalnız tipiklik karşılıyor. Bu veride etiketsiz yöntemler etiketli modele yaklaşamıyor: ayırt edici sinyal biçimde değil kelime seçiminde (Karar 8) ve GPT-2 yorumları aykırı değil, sıradan görünüyor. Ayrıntılı yorum: `kararlar.md`, Karar 9 (sonuçlar).

**Neyi seçmedik?**
- **C'yi her bölmede yeniden aramak:** 10 bölme × 7 C × 5 kat = 350 eğitim. 04'te C = 10 ile 30 arasındaki ÇD farkı sapmanın altındaydı (0,917 / 0,919); model C'ye pek duyarlı değil.
- **NB'yi de 10 bölmede çalıştırmak:** Yönerge "5. adımın etiketli modeli" diyor; ana model LogReg (Karar 6). NB eklemek ek çıktıya katkı sağlamıyor.
- **%5 bölmelerinde bütçeyi %5'e indirmek:** Platform gerçek sahte oranını bilmez; bütçe kapasitedir, orana göre ayarlanamaz (`kararlar.md`, Karar 2). %5 bütçe sonuçları tabloda ayrıca var.
- **Yalnız seed 42 ile karşılaştırmak:** Etiketsiz yöntemler 10 bölmede ölçüldü; tek bölme "aynı bölme" şartını bozar ve Karar 3 hesaplanamaz.

**Neye güvenmiyoruz?**
- **C bütün bölmelerde 04'teki değer.** Özellikle %5 bölmelerinde en iyi C farklı olabilir; o bölmelerde sonuç biraz kötümser olabilir.
- **C seed 42 / %13 bölmesinin eğitiminde seçildi.** Bölmeler aynı gerçek yorumları paylaştığı için, o eğitim kümesindeki bazı yorumlar başka bölmelerin testinde yer alıyor. Yalnız bir ayar (C) bu yoldan etkilenebilir; model her bölmede yeniden eğitildiği için etkisinin küçük olduğunu düşünüyoruz, ama tamamen bağımsız değil.
- **5 seed az bir tekrar.** Sapma tahmini kaba; özellikle %5'te.

**Jüri sorarsa:**
- *"Modeli neden 10 bölmede çalıştırdınız, seçimi tek bölmede yapmıştınız?"* → "Modeli tek bölmede, 5 katlı ÇD ile seçtik; ÇD bölme içindeki şansı zaten ölçüyor. Etiketsiz yöntemlerle karşılaştırmayı ise onların ölçüldüğü 10 bölmede yaptık; yönerge aynı bölmeyi şart koşuyor ve başarı ölçütümüz bütün seed'lerde tutmayı istiyor."
- *"%5'te kesinlik neden bu kadar düşük?"* → "Model değil bütçe: veride 266 sahte varken 692 alarm veriliyor. Kusursuz bir model bile en fazla %38 kesinliğe ulaşırdı; bizimki %35."
---
## Neye güvenmiyoruz

1. **ÇD skorları biraz iyimser.** Ayarlar aynı katlarda seçildi, yani en iyi skoru veren ayarı seçmek şansı da seçmek demek. Gerçek performansı test kümesi gösterecek. Test skorunun ÇD'den biraz düşük çıkması beklenir.
2. **Eğitim skorları neredeyse mükemmel (0.993–0.999).** Yüksek boyutlu TF-IDF'te modeller eğitim verisini büyük ölçüde ezberleyebiliyor. Doğrulama skoru katlar arasında istikrarlı olduğu için genelleme bozulmamış görünüyor, ama 0.08–0.09'luk fark göz ardı edilmemeli.
3. **NB'nin olasılıkları abartılı.** NB kelimeleri birbirinden bağımsız sayar, bu yüzden olasılıkları 0'a ya da 1'e yığılır. Sıralaması işe yarar, ama olasılık değerleri "yüzde kaç sahte" diye okunmamalı.
4. **Sahte yorumlar GPT-2 üretimi.** Modeller "GPT-2 metnini insan metninden ayırmayı" öğreniyor. Daha yeni dil modellerinin yazdığı sahte yorumlarda bu performans korunmayabilir.
5. **LogReg ile NB arasındaki fark küçük (0.021).** "LogReg açıkça daha iyi" değil, "az ama tutarlı biçimde önde" diyebiliriz.
6. **Kurallar GPT-2'ye özgü olabilir.** "even though" gibi ifadeleri yeni dil modelleri rahatça kullanıyor; bu kurallar onların metinlerinde işe yaramayabilir.
7. **Kurallar ilişki gösterir, sebep değil**. "Model bu kelimeye dayanıyor" deriz; "bu kelime yorumu gerçek yapıyor" demeyiz. 
8. **Kararlılığı 0–2/5 olan terimler** (LogReg: "back", "from", "but it"; NB: "rather than", "beyond", "compared to") kural olarak kullanılmadı. Bunların doğruluğu yüksek olabilir; düşük olan, ilk 20 içindeki sıralarının istikrarı.
---
