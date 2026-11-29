# maker.robotistan.com gönderimi (taslak)

> Katılımcı kılavuzundaki e-posta şablonuna göre hazırlandı. Bilgiler **Project Hub'a girilenlerle birebir aynı** olmalıdır.
> `[YAPILACAK …]` ile işaretli yerler laboratuvar sonuçları, fotoğraflar ve takım bilgileriyle doldurulacak.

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
> **Kısa Proje Açıklaması:** Su pirelerini (*Daphnia magna*) canlı toksisite sensörü olarak kullanan bir su güvenliği cihazı. Arduino UNO Q, kamera görüntülerinden hayvanların yüzme davranışını gerçek zamanlı ölçer; davranış kalıcı olarak bozulduğunda vanayı kendi başına kapatır ve ekibi uyarır.
>
> **Kullanılan Cihaz ve Bileşenler:** Arduino UNO Q, USB kamera, 12 V peristaltik pompa, 12 V normalde kapalı solenoid vana, 2× D4184 MOSFET modülü, DS18B20 su geçirmez sıcaklık sensörü, aktif buzzer, buton, LED arka ışık, 3D baskı akış hücresi (cam lamlar, 200 µm ağ) [YAPILACAK: kesin liste `hardware/bom.md` ile eşleşmeli]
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

**Sorumuz:** Tek bir Arduino kartı, bu kanıtlanmış biyolojik ilkeyi küçük, düşük maliyetli ve açık kaynaklı bir cihaza dönüştürebilir mi? Üstelik bu cihaz toksik suyu yalnızca *tespit etmekle* kalmayıp suyu keserek *müdahale de* edebilir mi?

### 2. Çözüm fikri

Birkaç Daphnia, ince cam pencereli bir akış hücresinde yaşar. Numune suyu hücreden yavaşça pompalanır ve bir kamera hayvanları yukarıdan izler. Arduino UNO Q, hayvanların ne kadar hızlı ve ne kadar aktif yüzdüğünü her 10 saniyede bir ölçer ve bunu temiz sudaki normal davranışlarıyla karşılaştırır. Davranış kalıcı olarak değişirse **vanayı kapatır**, yerel alarm verir ve ekibe bildirim gönderir.

[YAPILACAK: akış hücresinde yüzen Daphnia'ların kısa videosu / görseli]

### 3. Çalışma prensibi

![AquaSentinel nasıl çalışır?](../images/how-it-works-tr.png)

[YAPILACAK: şemanın yanına gerçek düzeneğin etiketli bir fotoğrafı]

1. **Algıla:** Peristaltik pompa numune suyunu akış hücresinden nazikçe geçirir. Su yalnızca pompanın hortumuna dokunur ve akış hayvanları rahatsız etmeyecek kadar yavaştır. Alttaki beyaz LED panel her Daphnia'yı net, koyu bir siluete dönüştürür.
2. **Ölç:** USB kamera, UNO Q'nun Linux tarafına görüntü gönderir. Görüntü işleme her hayvanı boş hücreye göre ne kadar koyu olduğundan bulur; böylece *hareketsiz kalan* hayvan da sayılır. Her hayvanı kareden kareye izler ve her 10 saniyede medyan yüzme hızını, aktif hayvan oranını ve hayvanların hücredeki konumunu hesaplar.
3. **Karar ver:** Temiz sudaki ilk dakikalarda dedektör "normal"in neye benzediğini öğrenir. Ardından her ölçümü bu referansla karşılaştırır ve kalıcı sapmaları biriktirir (iki yönlü CUSUM). Tek bir tuhaf ölçüm hiçbir şey yapmaz; kalıcı bir yavaşlama ya da bazı toksik maddelerin ilk yol açtığı ani hiperaktivite hızla kanıt biriktirir.
4. **Harekete geç:** Kanıt alarm eşiğini aştığında UNO Q'nun mikrodenetleyicisi normalde kapalı solenoid vanayı kapatır, buzzer'ı çalar ve kart üzerindeki LED matriste uyarı gösterir. Kart ayrıca ekibe kamera görüntüsüyle birlikte Telegram mesajı gönderir. Canlı panel her şeyi Türkçe ve İngilizce olarak gösterir. Su tekrar güvenli olduğunda bir ekip üyesi alarmı cihazdaki butona basarak sıfırlar; panelden de sıfırlama istenebilir ama panel vanayı açmaz.

**Neden Arduino UNO Q?** Proje, kartın iki işlemcisini de en iyi oldukları iş için kullanır. Bu ayrım bir kolaylıktan öte, bir güvenlik özelliğidir:

| | Linux tarafı (Qualcomm QRB2210) | Mikrodenetleyici (STM32U585) |
|---|---|---|
| **Görevi** | Kamera, görüntü işleme, anomali tespiti, kayıt, veri gönderimi, Telegram | Vana, pompa, buzzer, sıfırlama butonu, su sıcaklığı, LED matris |
| **Neden burada** | İşlem gücü ve ağ bağlantısı gerekir | Gerçek zamanlı tepki vermeli ve her koşulda çalışmalı |
| **Haberleşme** | Bridge (RPC): 2 saniyede bir "hayattayım" sinyali, alarm isteği, durum ve sıcaklık sorgusu | |

- **Güvenli mod:** Mikrodenetleyici Linux'tan 2 saniyede bir sinyal bekler. 6 saniye boyunca sinyal gelmezse (üst üste üç sinyal kaçarsa: çökme, donma, yeniden başlama) vanayı kendi başına kapatır ve **FAIL** yazısını yakıp söndürür.
- Kart **vana kapalıyken açılır**; vanayı ancak Linux çalışıyorsa *ve* bir insan sıfırlama butonuna bastıysa açar.
- Alarm yalnızca yazılımla kaldırılamaz: suyu yeniden açmak her zaman bir insan gerektirir.
- Bu insanın laboratuvarda olması gerekmez. Giriş yapmış bir ekip üyesi panelden sıfırlama isteyebilir, ancak **panel vanayı asla açmaz**: ağdan suyun güvenli olduğu doğrulanamaz, bu yüzden vana yalnızca cihazdaki fiziksel düğmeye biri bastığında açılır. Her uzaktan istek, isteyen kişiyle birlikte kaydedilir ve cihaz isteği kaydettiğini bildirir. Cihazın 10 dakika içinde almadığı istek geçersiz olur.
- MOSFET girişlerindeki 10 kΩ pull-down dirençler, mikrodenetleyici daha açılırken bile vanayı kapalı tutar.
- **İzleme yoksa su da yok.** Kamera 10 saniye yeni görüntü vermezse (ya da donmuş görüntüyü tekrarlarsa) veya 30 saniye boyunca yeterli hayvan görünmezse Linux tarafı "hayattayım" sinyalini bilerek keser. Mikrodenetleyici vanayı kapatır ve ekibe nedenini bildiren bir mesaj gider. Görüntü geri geldiğinde de vana yeniden açılmak için bir insanın sıfırlamasını bekler.
- Cihaz susarsa (elektrik kesintisi, internet kopması) bunu kendisi bildiremez. Bu yüzden bulut veritabanı cihazı izler: 5 dakika veri gelmezse ekibe Telegram'dan mesaj gönderir, veri tekrar gelince bir kez daha haber verir.

![LED matris durumları](../images/led-matrix-states.png)

### 4. Yapım aşamaları

**Akış hücresi:** 3D baskı PETG çerçeve ve iki standart cam mikroskop lamı. Alt lam çerçevenin düz alt yüzüne yapıştırılır, üst lam bir cebe oturur. Su katmanı 4 mm'dir, böylece hayvanlar kameranın odak düzleminde kalır. Yuvalara yerleşen iki adet 200 µm ağ şerit Daphnia'ları 40 × 15 mm'lik izleme haznesinde tutar. Model parametriktir (Python), destek ya da köprü olmadan basılır ve yaklaşık 10 g PETG kullanır. Gerçek ölçümlerden önce bitmiş hücre 48 saat kültür suyunda bekletilir; bu sudaki Daphnia'lar kontrol grubuyla karşılaştırılarak malzemenin hayvanlara zarar vermediği doğrulanır.

![Akış hücresi kesitleri](../../hardware/flow-cell/preview_d4.png)

[YAPILACAK: fotoğraflar: basılmış çerçeve, lamların yapıştırılması, ağın yuvaya takılması, hortumlu hazır hücre]

### 5. Bağlantılar

Tek bir 12 V adaptör her şeyi besler: UNO Q'yu VIN pininden, pompa ve vanayı iki adet mantık seviyeli D4184 MOSFET modülü üzerinden. Kamera bir OTG adaptörüyle doğrudan kartın USB-C girişine takılır.

![Bağlantı şeması](../../hardware/wiring/kicad/aquasentinel.png)

| UNO Q pini | Bağlantı |
|---|---|
| D2 | DS18B20 su sıcaklığı sensörü (4,7 kΩ pull-up) |
| D4 | Sıfırlama butonu |
| D5 | MOSFET → 12 V normalde kapalı solenoid vana (+ flyback diyot, 10 kΩ pull-down) |
| D6 | MOSFET → 12 V peristaltik pompa (+ flyback diyot, 10 kΩ pull-down) |
| D7 | NPN transistör → 5 V buzzer |
| VIN / GND | 12 V adaptör |

Tüm elektronik, sudan uzakta **3D baskı bir kutuda** durur:
- kameranın USB-C'si duvardaki bir açıklıktan doğrudan karta takılır
- kablolar arkadan, alçaktan girer; böylece dışarıda damla kıvrımı oluşturarak sarkar
- havalandırma delikleri kapağın eteğinin altında kalır
- UNO Q'nun LED matrisi, şeffaf kapaktaki 0,6 mm'lik ince pencereden görünür

![Elektronik kutusu](../../hardware/enclosure/preview.png)

Şema KiCad ile çizildi; KiCad'in elektriksel kural denetimi (ERC) hatasız geçiyor.

[YAPILACAK: bitmiş kablolama ve kutunun fotoğrafı]

### 6. Yazılım mantığı

- **Mikrodenetleyici:** durum makinesi (NORMAL / ALARM / GÜVENLİ MOD), "hayattayım" sinyali bekçisi, vana ve pompa kontrolü, bloklamadan DS18B20 okuma, LED matris, sıfırlama butonu.
- **Görüntü işleme (Python + OpenCV):** boş hücre referansına göre tespit, kareden kareye takip, her 10 saniyede davranış ölçümleri.
- **Anomali dedektörü:** sağlam istatistikle (medyan, MAD) referans ve iki yönlü CUSUM. Alarm, bir insan sıfırlayana kadar kilitli kalır.
- **Veri gönderimi:** Her ölçüm arka planda Supabase'e gönderilir; internet yoksa SQLite'ta biriktirilir. Kart veritabanına yalnızca cihaz anahtarını doğrulayan fonksiyonlar üzerinden yazabilir.
- **Canlı panel (Next.js):** anlık durum, normal aralığıyla birlikte yüzme hızı, aktivite, kanıt skoru, sıcaklık, kamera görüntüsü, olay günlüğü, tarayıcı bildirimleri, CSV indirme; Türkçe ve İngilizce. Ekip girişiyle alarm sıfırlama isteği bırakılır (kaydedilir; vana yalnızca cihazdaki düğmeyle açılır).
- **Telegram:** Kart; uyarıda, alarmda (kamera görüntüsüyle), güvenli moda geçişte ve normale dönüşte ekibe mesaj gönderir. Veritabanı da cihaz sustuğunda ve tekrar veri gönderdiğinde mesaj ekler.
- **Laboratuvar araçları (bilgisayarda):** kaydedilmiş bir videoyu kartla aynı yazılımdan geçirme, cetvel üzerinde iki noktaya tıklayarak ölçek ayarlama, doğru cevabı bilinen test videoları üretme ve alarm eşiklerini seçmek için uzun temiz su kayıtlarını analiz etme.
- **Herkese açık ama vana açamayan bir panel:** Jüri dahil herkes canlı paneli hesap açmadan izleyebilir. Yazma izinleri doğrudan veritabanında kilitlidir:
  - Kart yalnızca kendi gizli anahtarını doğrulayan veritabanı fonksiyonlarıyla veri ekleyebilir. Veritabanında bu anahtarın yalnızca özeti (hash) saklanır.
  - Ziyaretçiler ölçümleri ve olayları okuyabilir, başka hiçbir şey yapamaz.
  - Sıfırlama isteği yalnızca ekip listesindeki, giriş yapmış bir hesaptan kabul edilir. Bunu veritabanı kendisi kontrol eder; butonu gizlemek yalnızca kolaylık içindir.
- **Güvenilirlik:** Her değişiklikte otomatik kontroller çalışır:
  - 90 Python testi; görüntü işlemeyi doğru cevabı bilinen videolarla, dedektörü uzun temiz su gürültüsüyle sınar ve kart uygulamasının tamamını kamera, mikrodenetleyici, veritabanı ve Telegram yerine geçen taklitlerle çalıştırır. Bunlara panelden sıfırlama istenen ama vananın kapalı kaldığı, ancak cihazdaki düğmeyle açılan bir alarm, kameranın görüntü vermemesi ya da donması ve hayvanların görüş alanından kaybolması dahildir; son ikisinde vana kapanır.
  - 56 veritabanı kontrolü: yukarıdaki güvenlik kuralları, sıfırlama komutları, cihaz susma uyarısı ve eski verilerin gece temizliği
  - mikrodenetleyicinin güvenlik kuralları sade C++ ile yazıldığı için bilgisayarda 26 testle sınanır: vana kapalı açılış, 6 saniyelik bekçi, kapalı vanaya karşı pompanın çalışmaması, pompa aralıkları, kilitli alarm, yalnızca Linux çalışırken sıfırlama, kendiliğinden asla açılmama, 49 gün sonra `millis()` sayacının başa dönmesi ve buton titreşimi. Temel kuralları tek tek bilerek bozup testlerinin hata verdiğini görerek doğruladık.
  - panelin derlenmesi
  - UNO Q için firmware derlemesi

![Canlı panel](../../dashboard/screenshot-demo-tr.jpg)

Kaynak kodları: [YAPILACAK: herkese açık GitHub linki]

### 7. Testler

**Donanımdan önce, simüle verilerle:** Yazılım, doğru cevabı bilinen sentetik videolarla doğrulandı. Bu videolarda belirli hızla yüzen koyu elipsler, hiç hareket etmeyen hayvanlar, kısılan ışık ve yüzücüleri yavaşlatıp yarısını durduran simüle bir kirletici vardı.

| Kontrol | Sonuç |
|---|---|
| Ölçülen hız ve gerçek değer (3,00 mm/sn) | 3,00–3,01 mm/sn |
| Hareketsizler dahil tüm hayvanların tespiti, ışık kısıldıktan sonra da | her ölçümde hepsi |
| Simüle kirletici 4:00'te geliyor | ~%25 yavaşlamadan sonra **4:31'de ALARM** |
| Temiz su gürültüsü, 5 bağımsız 24 saatlik çalışma | hiç yanlış alarm yok |

Uzun temiz su kayıtları için bir **referans raporu** aracı da geliştirdik. 48 saatlik simüle veride ilk eşiklerimizin günde yaklaşık 3 yanlış alarm vereceğini gösterdi. Ölçülen gürültüye göre önerilen eşikler ise hiç yanlış alarm vermeden %30'luk bir yavaşlamayı yaklaşık bir dakikada yakaladı. **Son eşikler kendi temiz su kayıtlarımızdan belirlenecek.**

**Gerçek sistemle:** [YAPILACAK: laboratuvardan]
- **Temiz su referansı:** [YAPILACAK: süre, hayvan sayısı, tipik hız ± sapma, sıcaklık aralığı, Q10, yanlış alarm]
- **Kirletici testi (doz-yanıt):** [YAPILACAK: madde (ör. referans toksik madde olarak NaCl), derişimler, her birinde alarm süresi]
- **OECD 202 karşılaştırması:** [YAPILACAK: standart testte 24/48 saatlik hareketsizlik ve AquaSentinel'in alarm süresi]
- **Güvenli mod testleri:** [YAPILACAK: Linux kapatılınca ≤ 6 sn içinde vana kapanıyor mu, elektrik kesilince vana kapalı mı]
- **Hayvan refahı:** [YAPILACAK: N gün sonra akış hücresinde hayatta kalma]

[YAPILACAK: demo videosu: normal akış → kirletici eklenir → hız düşer → ALARM → vana kapanır → Telegram mesajı → sıfırlama]

### 8. Sonuç

[YAPILACAK: testlerden sonra 3–5 cümle: ne başardık, en önemli sayılar, sınırlamalar ve sonraki adımlar.]

**Maliyet:**

| | |
|---|---|
| Arduino UNO Q | yarışma kiti |
| Robotistan'dan parçalar (pompa, MOSFET modülleri, sıcaklık sensörü, buzzer, buton, kablolar) | ≈ 904 TL, 19 Ekim 2026 fiyatları |
| PETG filament, 1 kg (akış hücresi ve kutu yaklaşık 200 g kullanır) | ≈ 727 TL, ya da ekibin elindeki filament |
| Diğer tedarikçilerden kamera, vana, 12 V adaptör, LED panel, hortum ve küçük parçalar | [YAPILACAK: gerçekte ödenen fiyatlar] |
| Cam lamlar, ağ, Daphnia | laboratuvar stoğu |
| **İşletme maliyeti** | **0 TL**: veritabanı, panel barındırma ve Telegram ücretsiz planlarda çalışır |

[YAPILACAK: toplam tutar ve ticari biyolojik erken uyarı sistemlerinin fiyatıyla, kaynak göstererek bir karşılaştırma cümlesi]

**Güvenlik ve etik:**
- *Daphnia magna* ekotoksikolojide yaygın kullanılan bir omurgasızdır. Hayvanlar kültür koşullarında tutuldu, akış nazik tutuldu ve suya değen her malzeme önce toksisite açısından test edildi.
- Kirletici testlerinde laboratuvar sorumlusunun onayıyla düşük tehlikeli referans maddeler kullanıldı ve laboratuvarın atık bertarafı uygulandı.
- 12 V ve su birbirinden ayrı tutulur: elektronik ayrı bir kutuda durur, kablolar damla kıvrımıyla girer ve vana normalde kapalıdır; elektrik kesilirse su da kesilir.

**Sınırlamalar:**
- Davranış değişimi "bir sorun var" der; sorunun *ne* olduğunu söylemez. Gerçek bir kurulumda her alarmdan sonra laboratuvar analizi yapılmalıdır.
- Yüzme hızı sıcaklığa bağlıdır. Dedektör bunu telafi edebilir: hızlar Q10 ile 20 °C'ye normalize edilir. Telafi, temiz su kaydımız hayvanların gerçek Q10 değerini ölçünce açılacak. Simülasyonda gereken alarm eşiğini yarıya indiriyor ve %30'luk yavaşlamayı 55 yerine 30 saniyede yakalıyor.
- Daphnia'lar bakım ister (besleme, hayvanların değiştirilmesi). Uzun süreli bir sürümde hayvan değişimi otomatikleştirilebilir.

---

## ZIP içeriği (dosya adı kuralı)

Tüm dosyalar `[takimadi]_` ile başlar. Küçük harf kullanın; Türkçe karakter ve boşluk olmasın (boşluk yerine alt çizgi).

`python scripts/build_submission.py --team "Takım Adı" ...` bu dosyaların hepsini bu kurala göre otomatik hazırlar (bkz. [README](README.md#building-the-submission-files)).

| Dosya | Kaynak |
|---|---|
| `[takimadi]_kapak.jpg` | [YAPILACAK: bitmiş cihazın fotoğrafı] |
| `[takimadi]_proje.jpg` | [YAPILACAK: çalışırken cihaz] |
| `[takimadi]_devre_semasi.jpg` (+ `.pdf`) | `hardware/wiring/kicad/aquasentinel.png` ve `.pdf` (KiCad) |
| `[takimadi]_video.mp4` | [YAPILACAK: demo videosu] |
| `[takimadi]_blog.docx` | bu dosyadaki "Detaylı proje açıklaması" bölümü |
| `[takimadi]_kod.zip` | repodaki tüm kod |
| `[takimadi]_app_lab.zip` | `app/` klasörü |
| `[takimadi]_bom.xlsx` | `hardware/bom.md` (Robotistan linkleriyle) |
| `[takimadi]_3d_model.stl` | `hardware/flow-cell/stl/flow_cell_d4.stl` |
