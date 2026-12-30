# maker.robotistan.com gönderimi (taslak)

> Katılımcı kılavuzundaki e-posta şablonuna göre hazırlandı. Bilgiler **Project Hub'a girilenlerle birebir aynı** olmalıdır.
> `[YAPILACAK …]` ile işaretli yerler laboratuvar sonuçları, fotoğraflar ve takım bilgileriyle doldurulacak.
>
> **30 Aralık 2026.** İddiaları [`docs/yarisma/iddialar.md`](../yarisma/iddialar.md) ile karşılaştırın. UNO Q'da uygulama çalışıyor. D7'de BC337 ile buzzer FAILSAFE'te ötüyor, D4 butonu bağlı ama tüm sistemde denenmedi. Karttan Telegram grubuna uyarılar geliyor. Pompa bağlı değil. Kültür tamamen öldü, yeni *Daphnia magna* aranıyor.

---

## E-posta

**Konu:** `Arduino UNO Q Yarışması – [Takım Adı] Takımı – AquaSentinel Projesi`

**Metin:**

> Arduino UNO Q Türkiye İnovasyon Proje Yarışması kapsamında tamamladığımız projemize ait bilgileri ve maker.robotistan.com üzerinde yayınlanması için gerekli dosyaları iletiyoruz.
>
> **Proje Adı:** AquaSentinel
> **Takım Adı:** [YAPILACAK: Takım Adı]
> **Takım Üyeleri:** [YAPILACAK: Ad Soyad], [YAPILACAK: Ad Soyad], [YAPILACAK: Ad Soyad]
> **Proje Kategorisi:** Sosyal ve Çevresel Etki
> **Kısa Proje Açıklaması:** Su pirelerini (*Daphnia magna*) canlı toksisite sensörü olarak kullanan bir su güvenliği cihazı. Arduino UNO Q, kamera görüntülerinden hayvanların yüzme davranışını ölçer; davranış kalıcı olarak değiştiğinde numune pompasını kendi başına durduracak ve yerel alarm verecek şekilde tasarlandı.
>
> **Kullanılan Cihaz ve Bileşenler:** Arduino UNO Q, ESP32-CAM OV5640, 12 V peristaltik pompa (bağlanacak), tek LR7843 MOSFET modülü, aktif buzzer, buton, ana şalter, sigorta, 3B baskı akış hücresi [YAPILACAK: montajdan sonra listeyi doğrula]
> **Kullanılan Donanım/Araçlar:** 3D yazıcı, lehim makinesi, multimetre [YAPILACAK]
> **Kullanılan Yazılım ve Platformlar:** Arduino App Lab, Python, OpenCV, Supabase, Next.js, Telegram
>
> Projenin detaylı açıklaması, görselleri, videosu, kaynak kodları ve teknik dosyaları ekteki sıkıştırılmış dosya içerisinde yer almaktadır.
> **Ek Dosya:** `[takimadi]_proje_dosyalari.zip`
>
> **Arduino Project Hub Proje Linki:** [YAPILACAK: https://projecthub.arduino.cc/…]
>
> [Takım Adı] Takımı
> [Ad Soyad]
> E-posta: [YAPILACAK]
> Telefon: [YAPILACAK]

---

## Detaylı proje açıklaması

> Kılavuzun istediği sıra: **problem/ihtiyaç → çözüm fikri → çalışma prensibi → yapım aşamaları → bağlantılar → yazılım mantığı → testler → sonuç.** Bu bölüm e-postaya eklenebilir ya da `[takimadi]_blog.docx` olarak gönderilebilir.

### 1. Problem ve ihtiyaç

Su kalitesi sensörlerinin çoğu **tek bir maddeyi** ölçer: pH, klor, nitrat ya da belirli bir metal. Kimsenin beklemediği bir kirletici veya tek tek sınırın altında kalan maddelerin karışımı bu sensörlere görünmez. Laboratuvar sonucu geldiğinde ise su çoktan kullanılmış olur.

Canlı organizmalarda bu kör nokta yoktur. Birçok toksik madde, küçük sucul canlıların davranışını ölümden çok önce, **dakikalar içinde** değiştirir. Bu yüzden su piresi *Daphnia magna*, ekotoksikolojide on yıllardır standart test organizmasıdır (OECD Test Rehberi 202). Bu ilkeye dayanan biyolojik erken uyarı sistemleri su idareleri için vardır; ancak büyük, pahalı ve kapalı sistemlerdir.

**Sorumuz:** Tek bir Arduino kartı, bu kanıtlanmış biyolojik ilkeyi küçük, düşük maliyetli ve açık kaynaklı bir cihaza dönüştürebilir mi? Üstelik bu cihaz toksik suyu yalnızca *tespit etmekle* kalmayıp pompayı durdurma komutu vererek *müdahale de* edebilir mi?

### 2. Çözüm fikri

İnce cam pencereli akış hücresini birkaç Daphnia için tasarladık. Pompanın kısa darbelerle suyu hücreden geçirmesini, kameranın da hayvanları yukarıdan izlemesini planladık. Arduino UNO Q, hayvanların ne kadar hızlı ve ne kadar aktif yüzdüğünü her 10 saniyede bir ölçer ve bunu temiz sudaki normal davranışlarıyla karşılaştırır. Davranış kalıcı olarak değişirse **pompayı durdurma komutu verir**, yerel alarm verir ve durumu canlı panelde gösterir.

[YAPILACAK: canlı varsa takip görüntüsü, yoksa canlısız güvenlik demosu]

### 3. Çalışma prensibi

![AquaSentinel nasıl çalışır?](../images/how-it-works-tr.png)

[YAPILACAK: şemanın yanına etiketli düzenek fotoğrafı. Cihaz sessiz uyarısını ayrıca doğrula.]

1. **Algıla:** Peristaltik pompanın numune suyunu akış hücresinden geçirmesi planlandı; pompanın içinde su yalnızca hortuma dokunur. Pompanın tam debisi hayvanlar için fazla güçlü olduğundan pompa kısa darbelerle çalışacak şekilde tasarlandı [YAPILACAK: darbe ayarı canlı hayvanla doğrulanacak]. Alttaki beyaz bir yüzey hücreyi arkadan aydınlatır: LED çizim paneli ya da beyaz ekran gösteren ikinci bir tablet [YAPILACAK: gerçekte kullanılan arka ışık].
2. **Ölç:** Bir kamera, UNO Q'nun Linux tarafına Wi-Fi üzerinden görüntü gönderir: ana kamera ESP32-CAM OV5640, yedekte ise daha önce kullandığımız DroidCam'li tablet. Görüntü işleme her kareyi boş hücrenin görüntüsüyle parlaklık ya da renk farkına göre karşılaştırır; böylece *hareketsiz kalan* hayvan da sayılır. Her hayvanı kareden kareye izler ve her 10 saniyede medyan yüzme hızını, aktif hayvan oranını ve hayvanların konumunu hesaplar.
3. **Karar ver:** Temiz sudaki ilk pencerelerde dedektör "normal"in neye benzediğini öğrenir. Ardından her ölçümü bu referansla karşılaştırır ve kalıcı sapmaları biriktirir (iki yönlü CUSUM). Biraz tuhaf tek bir ölçüm pek bir şey değiştirmez; kalıcı bir yavaşlama ya da bazı toksik maddelerin ilk yol açtığı ani hiperaktivite kanıt biriktirir.
4. **Harekete geç:** Kanıt alarm eşiğini aştığında UNO Q'nun mikrodenetleyicisi pompayı durdurma komutu verir, buzzer'ı çalar ve kart üzerindeki LED matriste uyarı gösterir. Canlı panel her şeyi Türkçe ve İngilizce gösterir. Alarmı cihazdaki butonla bir kişi sıfırlar.

**Neden Arduino UNO Q?** Proje, kartın iki işlemcisini de en iyi oldukları iş için kullanır. Bu ayrım bir kolaylıktan öte, bir güvenlik özelliğidir:

| | Linux tarafı (Qualcomm QRB2210) | Mikrodenetleyici (STM32U585) |
|---|---|---|
| **Görevi** | Kamera, görüntü işleme, anomali tespiti, kayıt, veri gönderimi | Pompa, buzzer, sıfırlama butonu, LED matris |
| **Neden burada** | İşlem gücü ve ağ bağlantısı gerekir | Gerçek zamanlı tepki vermeli, Linux'tan bağımsız çalışmalı |
| **Haberleşme** | Bridge (RPC): 2 saniyede bir heartbeat, alarm isteği ve durum sorgusu | |

Aşağıdaki güvenlik kuralları yazılımda test edildi; kablolanmış cihazdaki testler "Testler" bölümüne aittir.

- **Güvenli mod:** Mikrodenetleyici Linux'tan 2 saniyede bir sinyal bekler. 6 saniye boyunca sinyal gelmezse (çökme, donma, yeniden başlama) pompayı durdurma komutu verir ve **FAIL** yazısını yakıp söndürür.
- Kart **pompa çıkışı kapalı durumda açılır**; pompayı ancak Linux çalışıyorsa *ve* bir insan sıfırlama butonuna bastıysa başlatır.
- Pompayı kendiliğinden asla yeniden başlatmaz ve **Linux'un ya da ağın çağırabileceği bir sıfırlama fonksiyonu yoktur**: bunu yalnızca fiziksel buton yapar.
- Alarm kilidi güvenli mod boyunca korunur: alarm sırasında Linux donup geri gelirse kart yeniden ALARM gösterir. Mikrodenetleyici yeniden başlarsa Linux uygulaması alarmı tekrar gönderir.
- Giriş yapmış bir ekip üyesi panelden sıfırlama isteyebilir, ancak **panel pompayı asla yeniden başlatmaz**: ağdan suyun güvenli olduğu doğrulanamaz. İstek, isteyen kişiyle birlikte kaydedilir ve cihaz isteği kaydettiğini bildirir. Cihazın 10 dakika içinde almadığı istek geçersiz olur.
- **İzleme kaybı.** Kamera 10 saniye yeni görüntü vermezse (ya da donmuş görüntüyü tekrarlarsa), yayın 30 saniye boyunca çok yavaş ya da kesintili kalırsa veya 30 saniye boyunca yeterli hayvan görünmezse Linux tarafı "hayattayım" sinyalini bilerek keser ve mikrodenetleyici pompayı durdurma komutu verir. Görüntü geri geldiğinde de bir insanın sıfırlamasını bekler.
- D6'daki 10 kΩ pull-down direnci, mikrodenetleyici açılırken pompayı kapalı tutmak için tasarlandı [YAPILACAK: kurulan devrede doğrula].
- [YAPILACAK: yalnızca canlı veritabanına kurulup denendiyse kalsın: cihaz susarsa (elektrik, internet) bulut veritabanı 5 dakika sonra ekibe Telegram'dan mesaj gönderir, veri tekrar gelince bir kez daha haber verir.]

![LED matris durumları](../images/led-matrix-states.png)

### 4. Yapım aşamaları

![Tasarlandığı hâliyle cihaz](../../hardware/assembly/drawings/device_general_arrangement.png)

*Cihazın tasarımı: sızıntı tepsisinde numune ve atık kapları, pompa, ışık kabininin üstünde akış hücresi, kolon üzerinde kamera ve kuru tarafta elektronik kutusu. Bu bir **CAD çizimidir; kamera tutucusu henüz basılmadı**.* [YAPILACAK: bitmiş cihazın fotoğrafıyla değiştir]

**Akış hücresi:** 3D baskı çerçeve ve iki cam mikroskop lamı. Alt lam çerçevenin düz alt yüzüne yapıştırılır. Üst lam **sökülebilir**: bir oluktaki silikon şeritle sızdırmazlık sağlaması hedeflenir ve dört M3 vidalı basılı bir kelepçeyle bastırılır, böylece hücre temizlenebilir. Su katmanı 4 mm'dir (5 mm'lik seçenek de var), böylece hayvanlar kameranın odak düzlemine yakın kalır. Yuvalara yerleşen iki adet yaklaşık 200 µm ağ şerit Daphnia'ları 40 × 15 mm'lik izleme haznesinde tutar; hortum girişleri 3 mm silikon hortuma göre ölçülendirildi. Model parametriktir (Python) ve PLA ile köprüsüz basılacak şekilde tasarlandı.

Kerem iki v2 hücre (görünüşe göre 4 ve 5 mm) ve 75×25 mm lamlar için iki kelepçe bastı. Deneme baskısı olarak yalnızca somun yuvasını bastı. Somunlar, kelepçe ve dört M3 × 8 vida kuru provada uydu. Cam, silikon ve su henüz denenmedi. Kamera tutucusu basılmadı. [YAPILACAK: kullanılan malzeme ve destek, baskı sonucu, sızdırmazlık testi]

Gerçek ölçümlerden önce bitmiş hücre 48 saat kültür suyunda bekletilecek ve bu sudaki Daphnia'lar kontrol grubuyla karşılaştırılacaktır [YAPILACAK: sonuç].

![Akış hücresi kesitleri](../../hardware/flow-cell/preview_v2_d4.png)

[YAPILACAK: fotoğraflar: basılmış çerçeve, alt lamın yapıştırılması, ağın yuvaya takılması, kelepçeli ve hortumlu hazır hücre]

### 5. Bağlantılar

Tasarımda 12 V, en az 2 A adaptör (5,5×2,1 mm, ortası +) ve 3 A sigorta var. Kart VIN'den şalter öncesinde beslenir. Şalter pompanın beslemesini keser. Pompa için bir LR7843 alındı. Kameranın ayrı 5 V beslemesi var. 12 V adaptör henüz alınmadı.

![Bağlantı şeması](../../hardware/wiring/kicad/aquasentinel.png)

Şemadaki D5 ve D2 kolları bu kurulumda boş. Pompa bağlı değil.

[YAPILACAK: görseli v2 şema dışa aktarımıyla değiştir (sigorta, ana şalter, kondansatörler)]

| UNO Q pini | Bağlantı |
|---|---|
| D2 | Boş. DS18B20 ve 4,7 kΩ direnç alınmadı |
| D4 | Sıfırlama butonu bağlı, tam sistem testi bekliyor |
| D5 | Vana çıkışı ayrıldı, boş |
| D6 | Planlanan bağlantı: MOSFET → 12 V peristaltik pompa (+ 1N4007 diyot, 10 kΩ pull-down) |
| D7 | NPN transistör (BC337) → 5 V buzzer (FAILSAFE'te denendi) |
| VIN / GND | 12 V adaptör, sigortadan sonra |

Elektronik, döküntü tepsisinin yanında ayaklar üzerinde yükseltilmiş **3D baskı bir kutuda** durmak üzere tasarlandı:
- kablolar tepsiye bakan duvardaki çentiklerden çıkar ve her biri kablo bağıyla sabitlenir
- tabandaki ve duvarların üstündeki yarıklar hava geçirir
- kapaktaki ince pencereden UNO Q'nun LED matrisinin görünmesi hedeflenir
- sıçramaya dayanıklı olacak şekilde tasarlandı, su geçirmez değildir

![Elektronik kutusu](../../hardware/enclosure/preview.png)

KiCad şeması tam tasarımı gösteriyor. Bu montajda yalnız pompa sürücüsü kullanılacak.

[YAPILACAK: bitmiş kablolama ve kutunun fotoğrafı]

### 6. Yazılım mantığı

- **Mikrodenetleyici:** durum makinesi (NORMAL / ALARM / GÜVENLİ MOD), "hayattayım" sinyali zaman aşımı, pompa kontrolü, ayrılmış vana çıkışı, LED matris, sıfırlama butonu.
- **Görüntü işleme (Python + OpenCV):** boş hücre referansına göre tespit, kareden kareye takip, her 10 saniyede davranış ölçümleri.
- **Anomali dedektörü:** sağlam istatistikle (medyan, MAD) referans ve iki yönlü CUSUM. Alarm, bir insan sıfırlayana kadar kilitli kalır.
- **Veri gönderimi:** Değerlendirilen her ölçüm arka planda Supabase'e gönderilir; internet yoksa SQLite'ta biriktirilir. Tespit ve pompa kararı internete bağlı değildir.
- **Canlı panel (Next.js):** anlık durum, normal aralığıyla birlikte yüzme hızı, aktivite, kanıt skoru, su sıcaklığı (bu kurulumda yok), kamera görüntüsü, olay günlüğü, tarayıcı bildirimleri, CSV indirme; Türkçe ve İngilizce. Ekip girişiyle alarm sıfırlama isteği bırakılır (yalnızca kaydedilir).
- **Telegram:** karttan ekibin grubuna uyarılar geliyor. [YAPILACAK: fotoğrafı doğrula]
- **Laboratuvar araçları (bilgisayarda):** kaydedilmiş bir videoyu kartla aynı görüntü işleme ve dedektör kodundan geçirme, cetvel üzerinde iki noktaya tıklayarak ölçek ayarlama, doğru cevabı bilinen test videoları üretme ve alarm eşiklerini seçmek için uzun temiz su kayıtlarını analiz etme.
- **Herkese açık ama pompayı başlatamayan bir panel:** Jüri dahil herkes canlı paneli hesap açmadan izleyebilir. Yazma izinleri doğrudan veritabanında kilitlidir:
  - Kart veriyi (ölçüm, olay, kamera görüntüsü) yalnızca kendi gizli anahtarını doğrulayan veritabanı fonksiyonlarıyla ekleyebilir. Veritabanında bu anahtarın yalnızca özeti (hash) saklanır.
  - Ziyaretçiler cihazın adını ve durumunu, ölçümleri, olayları ve son kamera görüntüsünü okuyabilir; hiçbirini yazamaz.
  - Sıfırlama isteği yalnızca ekip listesindeki, giriş yapmış bir hesaptan kabul edilir. Bunu veritabanı kendisi kontrol eder; butonu gizlemek yalnızca kolaylık içindir.
- **Güvenilirlik:** Kod üzerinde otomatik kontroller çalışır:
  - 126 Python testi; bunların içinde görüntü işlemenin doğru cevabı bilinen videolarla, dedektörün sentetik gürültüyle sınanması vardır. Kart uygulaması kamera, mikrodenetleyici, veritabanı ve Telegram yerine geçen taklitlerle de çalıştırılır: panelden istenen sıfırlamanın mikrodenetleyiciye hiç ulaşmaması, kameranın görüntü vermemesi ya da donması ve hayvanların görüş alanından kaybolması (son ikisinde "hayattayım" sinyali kesilir) bunlara dahildir.
  - 59 veritabanı kontrolü: yukarıdaki güvenlik kuralları, sıfırlama komutları, cihaz susma uyarısı ve eski verilerin temizliği
  - mikrodenetleyicinin güvenlik kuralları sade C++ ile yazıldığı için bilgisayarda 32 testle (2641 kontrol) sınanır: pompa çıkışı kapalı açılış, 6 saniyelik zaman aşımı, pompa darbeleri, kilitli alarm, kendiliğinden asla yeniden başlatmama, 49 gün sonra `millis()` sayacının başa dönmesi ve buton titreşimi
  - panelin derlenmesi ve UNO Q için firmware derlemesi

[YAPILACAK: yayından hemen önce üç test komutunu yeniden çalıştırıp sayıları güncelle; son kontrol 20 Ara 2026]

![Canlı panel](../../dashboard/screenshot-demo-tr.jpg)

*Panel, burada simüle verili demo modunda.* [YAPILACAK: test sırasında gerçek cihazdan ekran görüntüsüyle değiştir]

Kaynak kodları: [YAPILACAK: herkese açık GitHub linki]

### 7. Testler

**Donanımdan önce, simüle verilerle:** Yazılım, doğru cevabı bilinen sentetik videolarla doğrulandı. Bu videolarda belirli hızla yüzen koyu elipsler, hiç hareket etmeyen hayvanlar, kısılan ışık ve yüzücüleri yavaşlatıp yarısını durduran simüle bir kirletici vardı. **Bunlar simülasyondur, ölçüm değildir.**

| Kontrol (simülasyon) | Sonuç |
|---|---|
| Ölçülen hız ve gerçek değer (3,00 mm/sn) | 3,00–3,01 mm/sn |
| Hareketsizler dahil hayvan sayımı | her ölçümde gerçek sayıdan en çok bir sapma |
| Işık kısıldığında | fazladan sahte hayvan yok |
| Simüle kirletici 4:00'te geliyor (2 dk öğrenme, 10 sn pencere) | **4:31'de ALARM** |

Asıl açık soru yanlış alarmlar. Sentetik çalışmamız, bunların sıklığının bir 10 saniyelik pencerenin bir sonrakine ne kadar benzediğine güçlü biçimde bağlı olduğunu gösteriyor. Bu yüzden kendi hayvanlarımızın uzun temiz su kayıtlarında ölçmeden bir yanlış alarm oranı vermiyoruz; eşikler de bu kayıtlardan belirlenecek.

**ESP32-CAM (AI-Thinker):** Wi-Fi MJPEG `:81/stream`, VGA 640×480. Isındığı için XCLK 10 MHz. Uygulama her bağlantıda ayarları geri yüklüyor. Karttan 6 sn ölçümde yaklaşık 10 FPS, 15 sn denemede bir kez 5 sn kesinti görüldü. Montaj, kalibrasyon ve uzun test bekliyor.

**Gerçek kartta ilk koşular:** 28 Kasım'da görüntü uygulaması UNO Q'da, kamera olarak bir tabletle Daphnia'larımızı (bitmiş akış hücresinde değil) izledi; pompa, vana ve buton bağlı değildi. Saniyede 9,2–17,5 işlenen kare (960 × 540) hızında 448 ve 195 pencerelik iki koşu kaydedildi. Dedektör, bilerek kirletici eklenmediği halde ALARM'a da geçti. Sebebini saptamadık (görünen hayvan sayısı düştü; ışık, hayvanların stresi ve kısa öğrenme süresi olası nedenler arasında), bu yüzden bu bir tespit sayılmaz. Uzun temiz su kaydının neden önce geldiğini gösteriyor.

**Bitmiş sistemle:** Kültür tamamen öldü. Yeni *Daphnia magna* arıyoruz. Bu düzenekte henüz temiz su referansı ve kirletici sonucu yok. [YAPILACAK: laboratuvardan]
- **Temiz su referansı:** [YAPILACAK: süre, hayvan sayısı, tipik hız ± sapma, sıcaklık aralığı, Q10, yanlış alarm]
- **Kirletici testi (doz-yanıt):** [YAPILACAK: madde (ör. referans toksik madde olarak NaCl), derişimler, her birinde alarm süresi]
- **OECD 202 karşılaştırması:** [YAPILACAK: standart testte 24/48 saatlik hareketsizlik ve AquaSentinel'in alarm süresi; yapılmadıysa sil]
- **Güvenli mod testleri:** [YAPILACAK: Linux kapatılınca ≤ 6 sn içinde pompa duruyor mu, elektrik kesintisi, durmuş pompadan sızıntı]
- **Hayvan refahı:** [YAPILACAK: N gün sonra akış hücresinde hayatta kalma]

[YAPILACAK: demo videosu. Canlı yoksa bunu açıkça belirtin ve güvenlik demosunda FAILSAFE, buzzer ve grup uyarısını gösterin.]

### 8. Sonuç

[YAPILACAK: testlerden sonra 3–5 cümle: ne başardık, en önemli sayılar, sınırlamalar ve sonraki adımlar.]

**Maliyet:**

| | |
|---|---|
| Arduino UNO Q | yarışma kiti |
| Robotistan'dan parçalar: pompa, kamera, tek MOSFET modülü, buzzer, buton, sigorta, şalter, kablolar ve küçük parçalar | 34 kalem, sepet toplamı 2.791,97 TL. İndirim kodu denenmedi. [YAPILACAK: gerçekte ödenen] |
| PLA filament | basılı parçalar yaklaşık 570 g, fireyle 740 g (tahmin); ekibin kendi makarasından [YAPILACAK: gerçekte kullanılan ağırlık] |
| Alınacaklar | 12 V adaptör, 75×25 mm lam, küf önleyicisiz silikon, ~200 µm ağ, 3 m 3×5 mm silikon hortum [YAPILACAK: maliyet] |
| Vana ve sıcaklık sensörü | İkisi de alınmadı, takılmadı |
| Daphnia | [YAPILACAK: kaynak ve fiyat] |
| **İşletme maliyeti** | planlanan **0 TL**: veritabanı, panel barındırma ve Telegram'ın ücretsiz planları var |

[YAPILACAK: toplam tutar ve ticari biyolojik erken uyarı sistemlerinin fiyatıyla, kaynak göstererek bir karşılaştırma cümlesi]

**Güvenlik ve etik:**
- *Daphnia magna* ekotoksikolojide yaygın kullanılan bir omurgasızdır. [YAPILACAK: hayvanların nasıl tutulduğu ve 48 saatlik malzeme testinin sonucu]
- [YAPILACAK: yalnızca yapıldıysa: kirletici testlerinde laboratuvar sorumlusunun onayıyla düşük tehlikeli referans maddeler kullanıldı ve laboratuvarın atık bertarafı uygulandı.]
- Tasarımda elektronik, sızıntı tepsisinin yanında ayrı bir kutuda durur. Sigorta kablolamayı korur, şalter pompanın elektriğini keser.

**Sınırlamalar:**
- Davranış değişimi "bir sorun var" der; sorunun *ne* olduğunu söylemez. Gerçek bir kurulumda her alarmdan sonra laboratuvar analizi yapılmalıdır.
- Mikrodenetleyicinin, UNO Q'nun bugünkü sketch ortamında **donanım watchdog'u yoktur**. "Hayattayım" sinyali donmuş Linux tarafını yakalar, donmuş mikrodenetleyiciyi yakalamaz; yedek önlem elle şalterdir.
- Pompa durduğunda makaraların hortumu kapalı tutmasına güveniyoruz. Suyla denenmedi [YAPILACAK: ölçülen sızıntı].
- Yüzme hızı sıcaklığa bağlıdır. Dedektör bunu telafi edebilir (Q10 ile 20 °C'ye normalizasyon, simülasyonda sınandı), ancak ilk cihazda **sıcaklık sensörü takılı değil**: su sıcaklığı ne kaydediliyor ne de telafi ediliyor, bunun yerine odanın sıcaklığı sabit tutulmalı.
- mm/sn cinsinden hızlar ölçek kalibrasyonuna bağlıdır; farklı derinlikteki hayvanlar biraz farklı ölçekte görünür.
- Daphnia hassastır ve bakım ister (sıcaklık, besleme, hayvanların değiştirilmesi). Uzun süreli bir sürümde hayvan değişimi otomatikleştirilebilir.

---

## ZIP içeriği (dosya adı kuralı)

Tüm dosyalar `[takimadi]_` ile başlar. Küçük harf kullanın; Türkçe karakter ve boşluk olmasın (boşluk yerine alt çizgi).

`python scripts/build_submission.py --team "Takım Adı" ...` bu dosyaların hepsini bu kurala göre otomatik hazırlar (bkz. [README](README.md#building-the-submission-files)).

| Dosya | Kaynak |
|---|---|
| `[takimadi]_kapak.jpg` | [YAPILACAK: bitmiş cihazın fotoğrafı] |
| `[takimadi]_proje.jpg` | [YAPILACAK: çalışırken cihaz] |
| `[takimadi]_devre_semasi.jpg` (+ `.pdf`) | `hardware/wiring/kicad/aquasentinel.png` ve `.pdf` (KiCad; önce v2 olarak yeniden dışa aktar) |
| `[takimadi]_video.mp4` | [YAPILACAK: demo videosu] |
| `[takimadi]_blog.docx` | bu dosyadaki "Detaylı proje açıklaması" bölümü |
| `[takimadi]_kod.zip` | repodaki tüm kod |
| `[takimadi]_app_lab.zip` | `app/` klasörü |
| `[takimadi]_bom.xlsx` | `hardware/bom.md` (Robotistan linkleriyle) |
| `[takimadi]_3d_model.stl` | `hardware/flow-cell/stl/v2/flow_cell_v2_d4.stl` (75 × 25 lam) |
| `[takimadi]_3d_model_kelepce.stl` | `hardware/flow-cell/stl/v2/clamp_d4.stl` |
| `[takimadi]_3d_model_kutu_alt.stl`, `_kutu_kapak.stl` | `hardware/enclosure/stl/` |
