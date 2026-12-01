# Jüri soruları ve teknik cevaplar

Kurallar: Cevaplar kısa, dürüst ve kanıta bağlı. Yapılmamış bir şeyi "yaptık" demeyin; "henüz denemedik, planımız şu" güçlü bir cevaptır. `[DOLDUR]` yerleri fiziksel testler bitince [`iddialar.md`](iddialar.md)'ye göre doldurulur. Sunumdan önce bu dosyayı iddialar listesiyle karşılaştırın.

## Fikir ve özgünlük

**S: Neden Daphnia? Kimyasal sensör daha basit olmaz mı?**
C: Kimyasal sensör yalnızca ölçmek için tasarlandığı maddeyi görür (pH, iletkenlik, belirli bir iyon). Daphnia, birçok farklı kirleticiye aynı ortak tepkiyi verir: yüzmesi yavaşlar, durur ya da önce hızlanır. Yani "bu su canlıya zarar veriyor mu?" sorusunu doğrudan sorar. *D. magna* ekotoksikolojinin standart test canlısıdır (OECD 202). Bizim cihaz neyin kirlettiğini söylemez; "bir şey yanlış" der. Gerçek bir kurulumda alarmdan sonra laboratuvar analizi gerekir.

**S: Bu fikir yeni mi? Ticari biyolojik erken uyarı sistemleri var.**
C: Evet, ticari Daphnia tabanlı monitörler var ve pahalı. Bizim katkımız: düşük maliyetli, açık kaynak, hesaplamanın cihazda yapılması ve alarmın **fiziksel bir eyleme** (pompayı durdurma, valfi kapatma) gerçek zamanlı mikrodenetleyicide dönüşmesi. Ticari sistemlerle karşılaştırma için kaynaklı fiyat yazıya eklenecek `[DOLDUR: kaynak]`; kaynak bulunamazsa sayı vermiyoruz.

## UNO Q kullanımı

**S: UNO Q burada neden gerekli? Bir Raspberry Pi + Arduino olmaz mıydı?**
C: Olurdu, ama iki kart, iki güç, aralarında kendimizin yazacağı bir protokol demekti. UNO Q'da ikisi tek kartta: Linux tarafı kamera, OpenCV, istatistik ve internet işini yapar; STM32 mikrodenetleyici suyu güvende tutan her şeyi yapar. Aralarındaki Bridge'den yalnızca kısa mesajlar geçer: 2 sn'de bir heartbeat, alarm isteği, durum ve sıcaklık. Tasarım kuralımız: **suyu güvende tutan her şey MCU'da, hesap ve ağ gerektiren her şey Linux'ta.** Linux çökerse MCU 6 sn içinde kendi başına güvenli moda geçer.

**S: LED matris ne işe yarıyor?**
C: Cihazın durumunu panel olmadan gösterir: OK, yanıp sönen uyarı üçgeni (ALARM), yavaş yanıp sönen FAIL (FAILSAFE). Laboratuvardaki kişi bilgisayara bakmadan durumu görür.

## Güvenlik

**S: Linux donarsa ne olur?**
C: MCU 2 sn'de bir heartbeat bekler; 6 sn (üç kaçan) gelmezse FAILSAFE'e geçer: pompa durur, valf kapanır, FAIL yanıp söner. Bu kurallar 32 testlik bir C++ test setiyle dizüstünde sınanıyor (2641 kontrol). Alarm sırasında Linux donarsa alarm unutulmaz: kilit FAILSAFE boyunca korunur ve Linux dönünce kart yeniden ALARM gösterir. Gerçek donanımda "uygulamayı durdur" ve "fişi çek" testleri `[DOLDUR: tarih, ölçülen süre]`.

**S: Peki MCU'nun kendisi kilitlenirse?**
C: Dürüst cevap: şu an buna karşı **donanım watchdog'umuz yok**. UNO Q'nun resmî belgelerinde sketch tarafında watchdog desteği bulamadık; Zephyr çekirdeğinde açmak, kart üzerindeki yükleyici yazılımını yeniden derlemeyi gerektiriyor ve bunu kart elimizdeyken riske atmak istemedik. Bunun yerine: MCU döngüsü hiçbir yerde beklemez (sıcaklık okuma, düğme, matris hepsi bloklamasız), çıkışlar her döngüde yeniden yazılır ve pompa/valf hattında elle **ana şalter** ve sigorta var. Zephyr'in kendisi bu işlemci için watchdog sürücüsü listeliyor, ama yalnızca saf Zephyr yazılımı için; o yazılım Arduino yükleyicisinin yerini alıyor ve Linux ile haberleştiğimiz Bridge'i kaldırıyor. Bu yüzden kullanamadık. Kilitlenme NORMAL'deyken olursa valf açık kalabilir; bunu kalan en büyük risk olarak açıkça yazıyoruz.

**S: Uzaktan, internetten valfi açabilir misiniz?**
C: Hayır, bilerek. Panelden giriş yapmış bir ekip üyesi reset **isteyebilir**; kart bunu kaydeder ve onaylar, ama valfi açmaz. Mikrodenetleyicide reset için uzaktan çağrılabilecek bir fonksiyon hiç yok; olan tek yol cihazdaki düğme. Ağ üzerinden suyun güvenli olup olmadığını bilmek mümkün değil, o yüzden valfi yalnızca cihazdaki fiziksel düğme açar. Uzaktan istekler 10 dk sonra geçersiz olur. Bu davranış otomatik testle sınanıyor; canlı test `[DOLDUR]`.

**S: Sistem kendiliğinden yeniden açılır mı?**
C: Hiçbir koşulda. Açılışta FAILSAFE'tedir; ALARM kilitlenir. Çıkmak için hem Linux'un çalışıyor olması (taze heartbeat) hem bir insanın düğmeye basması gerekir.

**S: Kamera bozulursa sistem kör hâlde "her şey normal" demez mi?**
C: Demez. Kamera 10 sn görüntü vermezse, görüntü donarsa ya da 30 sn yeterli hayvan görünmezse Linux heartbeat'i bilerek keser ve MCU suyu kapatır. "İzleme yoksa su da yok."

**S: Elektrik kesilirse?**
C: Valf normalde kapalı (NC) seçiliyor: enerji yokken yay onu kapatır. Elektrik gelince MCU FAILSAFE'te açılır ve insan bekler. `[DOLDUR: valf modeli ve test]` — valf alınmazsa: "elektrik kesilince pompa durur, akış durur" diye düzeltin.

**S: Neden pompa da duruyor, sadece valf yetmez mi?**
C: Peristaltik pompa pozitif deplasmanlıdır; kapalı valfe karşı çalışırsa basınç yapar: hortum çıkar, cam açılır, hayvanlar zarar görür. Valf girişte, pompadan önce; o yüzden ALARM ve FAILSAFE'te ikisi birlikte durur.

**S: 12 V ve su yan yana, tehlikeli değil mi?**
C: Sistem 12 V; şebeke gerilimi suya hiç yaklaşmıyor. Sigorta (3 A), aktüatör hattında ana şalter, elektronik ayrı kutuda, kablolarda damlama döngüsü var.

## Bilim ve algoritma

**S: Anormalliği nasıl buluyorsunuz?**
C: Her 10 sn'de hayvanların medyan yüzme hızını ve aktif oranını ölçüyoruz. İlk 30 dk temiz suda "normal"i öğreniyoruz (medyan ve MAD ile, aykırı değerlere dayanıklı). Sonra her pencereyi bu normale göre z-skoruna çeviriyor ve iki taraflı CUSUM ile biriktiriyoruz: tek gürültülü pencere bir şey yapmaz, kalıcı sapma hızla birikir. Skor 4'te uyarı, 7'de alarm. İki taraflı çünkü bazı kirleticiler önce hiperaktivite yapar.

**S: Eşikleri nereden buldunuz?**
C: Şimdilik standart CUSUM kuralından (yakalanmak istenen kaymanın yarısı kadar gevşeklik: 2σ kayma için k = 1) ve simülasyondan. Bağımsız gürültü varsayımıyla hesap yılda birkaç alarm verir, ama gerçek verideki pencereler birbirine bağlı olduğundan bu sayıya güvenmiyoruz; yanlış alarm oranını ancak 48 saatlik temiz su kaydı söyler. **Gerçek temiz su verisi olmadan değiştirmiyoruz**; baseline kaydından sonra `baseline_report.py` ile yanlış alarm oranına bakıp gerekirse ayarlayacağız ve bunu ayrı bir kayıtla doğrulayacağız. `[DOLDUR: baseline sonucu]`

**S: Sıcaklık değişince hız değişmez mi? Yanlış alarm olmaz mı?**
C: Değişir. Bu yüzden DS18B20 ile su sıcaklığını kaydediyoruz ve dedektörde Q10 telafisi var, ama hayvanlarımızın gerçek Q10'unu ölçmeden açmıyoruz. Deneyi 20 ± 2 °C'de tutuyoruz. `[DOLDUR: ölçülen sıcaklık aralığı]`

**S: Işık hayvanları etkilemez mi?**
C: Etkiler, Daphnia ışığa yönelir. 28 Kasım'daki ilk 2 saatlik kayıtta görünen hayvan sayısı ve aktivite düştü ve dedektör alarm verdi; yan ışığa kaçış ilk şüphemizdi ama analiz bunu tek açıklama olarak desteklemiyor: bir bölümde hayvan sayısı sabitken hız düştü. Sıcaklık, oksijen, kamera pozlaması ve kültür sağlığı da açık sebepler. Bu kayıt bize bir şeyi kesin gösterdi: deney düzeni kontrolsüzse sistem "anormal" der. O yüzden ışığı yalnızca alttan, eşit ve sabit veriyoruz ve sahte değişim kontrol koşuları yapıyoruz.

**S: Hayvanlar üst üste binerse takip bozulmaz mı?**
C: Bozulabilir; bu yüzden tek tek hayvan kimliğine değil, popülasyon düzeyindeki medyan metriklere dayanıyoruz. Hücre derinliği 4–5 mm (hayvanlar odak düzleminde kalsın) ve hücrede 8–10 hayvan.

**S: Kaç tekrar yaptınız? İstatistiksel olarak anlamlı mı?**
C: `[DOLDUR: koşu sayıları]`. Tekrar sayımız küçük, o yüzden anlamlılık iddia etmiyoruz; bunu bir kavram kanıtı olarak sunuyor ve **bütün** koşuları (alarm vermeyenler ve sahte değişimler dahil) tabloda veriyoruz.

**S: OECD 202 ile karşılaştırdınız mı?**
C: `[DOLDUR]`. Yapamadıysak: "Plandaydı, laboratuvar desteği bulamadık" deyin; yapılmamış karşılaştırmadan sonuç çıkarmayın.

**S: Hangi kirleticiyle denediniz, neden?**
C: NaCl, referans toksikant olarak: düşük tehlikeli, kolay bulunur, Daphnia literatüründe yaygın ve iletkenlikle hücreye ulaştığı doğrulanabilir.

## Donanım ve maliyet

**S: Akış hücresini nasıl yaptınız? Malzeme hayvanlara zarar vermez mi?**
C: Parametrik Python modelinden basılan çerçeve, alt cam yapıştırılı, üst cam sökülebilir (conta + vidalı kelepçe). Suyla temas eden malzemeyi kullanmadan önce 48 saat bekletme testinden geçiriyoruz. `[DOLDUR: malzeme, test sonucu]`

**S: Toplam maliyet?**
C: `[DOLDUR: gerçekten ödenen]`. Planlanan Robotistan sepeti ≈ 1.060 TL; kart yarışma kitinden. İşletme maliyeti 0 TL (ücretsiz Supabase, Vercel, Telegram planları). Kullanılmayan parçayı listeye yazmıyoruz.

**S: Veriler nerede? İnternet giderse?**
C: Tespit ve valf kararı tamamen cihazda; internet gerekmez. Veriler Supabase'e gider; bağlantı yoksa kartta SQLite'ta bekler ve sonra sırayla gönderilir. Panel herkese açık okunur. Ölçümleri yalnızca cihaz kendi sırrıyla yazabilir; giriş yapmış ekip üyeleri yalnızca reset isteği kaydedebilir (valfi açmaz). Bu kurallar veritabanının içinde (RLS ve fonksiyonlar) uygulanıyor.

## Sınırlar (sorulmadan söyleyin)

- Neyin kirlettiğini söylemez; yalnızca canlıya etkiyi gösterir.
- Hayvanların bakımı gerekir (besleme, değişim).
- MCU donanım watchdog'u yok (yukarıda).
- Sonuçlar az tekrarlı bir ön çalışmadır.
