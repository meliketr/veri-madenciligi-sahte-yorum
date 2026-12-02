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
