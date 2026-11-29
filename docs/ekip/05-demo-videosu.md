# 05 · Demo videosu: senaryo ve çekim planı

**Amaç:** Jürinin ve Project Hub ziyaretçilerinin AquaSentinel'i **çalışırken** görmesi. Video iki puanı doğrudan etkiler: **çalışan prototip (20 puan)** ve **Project Hub etkileşimi (20 puan:** görüntülenme, Respect, yorum). İyi bir video, yazının okunmasını da sağlar.

**Ne zaman:** Cihaz laboratuvarda çalışır hale gelip temiz su referansı öğrenildikten sonra. **En geç 20 Aralık**, böylece kurgu ve yükleme için zaman kalır. **Süre:** Çekim günü yaklaşık yarım gün, kurgu 1–2 gün.

## Kurallar

- **Dürüst olun.** Hızlandırılan her bölümde ekranda yazsın: "×10 hızlandırıldı". Dizüstü bilgisayarla simüle edilen her görüntüde yazsın: "simülasyon". Jüri gerçek bir prototip görmek istiyor, kurgu hilesi değil.
- **Kirletici testi yalnızca laboratuvar sorumlusunun onayıyla yapılır.** Düşük tehlikeli bir referans madde kullanılır (ör. NaCl çözeltisi; derişimi hocayla belirleyin). Atıklar laboratuvarın kurallarına göre bertaraf edilir.
- **Telif hakkı olan müzik kullanmayın.** YouTube Ses Kitaplığı gibi ücretsiz müzikler kullanın.
- **Kişisel bilgi göstermeyin.** Telefon bildirimleri, e-postalar ve sekmelerde şifre ya da anahtar görünmesin. Panelin yalnızca herkese açık görünümü çekilir.

## Videolar

| Video | Süre | Format | Nerede |
|---|---|---|---|
| **Ana video** | 2:30–3:00 | Yatay, 1080p, MP4 | Project Hub (YouTube bağlantısı), Robotistan ZIP'i (`video.mp4`) |
| **Kısa tanıtım** | 30 sn | Dikey, 1080×1920 | Instagram, LinkedIn, WhatsApp: Project Hub sayfasına trafik çekmek için |

## Ana video: sahne sahne

Süreler yaklaşıktır. Anlatım Türkçe; İngilizce altyazı Project Hub için gerekli (jüri dışındaki ziyaretçiler de oy veriyor).

| # | Süre | Görüntü | Anlatım (TR) | Altyazı (EN) |
|---|---|---|---|---|
| 1 | 0:00–0:10 | Akış hücresinde yüzen Daphnia'lar, yakın plan; takip çerçeveleri üstünde | Bu küçük canlılar suyun içinde bir sorun olduğunu bizden önce fark ediyor. | These tiny animals notice something is wrong with the water before we do. |
| 2 | 0:10–0:30 | Musluk, laboratuvar tezgâhı; ekranda "pH · klor · nitrat" yazıları tek tek belirir | Su sensörlerinin çoğu tek bir maddeyi ölçer. Kimsenin beklemediği bir kirletici ya da maddelerin karışımı gözden kaçar. Laboratuvar sonucu geldiğinde ise su çoktan kullanılmıştır. | Most water sensors measure one substance at a time. An unexpected pollutant, or a mix of them, slips through, and lab results come back after the water has been used. |
| 3 | 0:30–0:50 | Cihazın genel görüntüsü; ardından "nasıl çalışır" şeması (`docs/images/how-it-works-tr.png`), yavaşça yakınlaşarak | Su pireleri, yani Daphnia magna, birçok zehirli maddeye dakikalar içinde yüzme davranışlarını değiştirerek tepki verir. AquaSentinel onları sürekli izler ve davranışları bozulduğunda suyu kendisi keser. | Water fleas, Daphnia magna, react to many toxic substances within minutes by changing how they swim. AquaSentinel watches them all the time and shuts off the water by itself when their behaviour changes. |
| 4 | 0:50–1:20 | Hızlandırılmış: akış hücresinin baskısı, lamların yapıştırılması, kablolama, kutu. Devre şeması bir an ekranda. | Akış hücresini 3D yazıcıda bastık; hayvanlar cam lamlar arasında, 4 milimetrelik bir su katmanında yaşıyor. Arduino UNO Q pompayı, vanayı ve sıcaklık sensörünü yönetiyor. | We 3D-printed the flow cell: the animals live between glass slides in a 4 mm layer of water. The Arduino UNO Q runs the pump, the valve and the temperature sensor. |
| 5a | 1:20–1:35 | **Normal:** cihaz çalışıyor, LED matriste **OK**. Köşede panel: yeşil **NORMAL**, hız grafiği | Kamera her hayvanı izliyor ve her 10 saniyede yüzme hızını ölçüyor. Önce temiz suda "normal"in ne olduğunu öğreniyor. | The camera tracks every animal and measures swimming speed every 10 seconds. First it learns what normal looks like in clean water. |
| 5b | 1:35–1:45 | **Kirletici:** numune suyuna referans madde eklenir. Şişenin etiketi ve saat görünür. | Şimdi numune suyuna düşük derişimde bir kirletici ekliyoruz. | Now we add a low dose of a pollutant to the sample water. |
| 5c | 1:45–2:00 | Panelde hız düşüyor; **UYARI**, sonra **ALARM**. "×10 hızlandırıldı" yazısı | Hayvanlar yavaşlıyor. Tek bir tuhaf an hiçbir şey yapmaz; ama değişim sürerse kanıt birikir. | The animals slow down. One odd moment does nothing, but a lasting change builds up evidence. |
| 5d | 2:00–2:15 | **ALARM:** LED matriste yanıp sönen üçgen, buzzer sesi, vananın "tık" sesi, **çıkıştaki suyun durması**. Telefonda fotoğraflı Telegram mesajı | Alarm! Mikrodenetleyici vanayı kapatıyor ve su kesiliyor. Ekip, kamera görüntüsüyle birlikte telefona uyarı alıyor. | Alarm! The microcontroller closes the valve and the water stops. The team gets an alert with a camera image on their phones. |
| 5e | 2:15–2:25 | Temiz su verilir; bir ekip üyesi cihazdaki butona basar (panelden **Sıfırlama iste** yalnızca istek bırakır, vanayı açmaz); vana açılır | Suyu yeniden açmak her zaman bir insan kararıdır. Yazılım alarmı kendi kendine kaldıramaz. | Reopening the water is always a human decision. Software can never clear an alarm on its own. |
| 6 | 2:25–2:40 | **Güvenli mod:** kameranın USB kablosu çekilir. Yaklaşık 15 sn sonra (10 sn görüntüsüz kalınca, en fazla 6 sn içinde) LED matriste **FAIL**, vana kapanır; telefonda "İzleme kesildi" mesajı. Ardından adaptör çekilir, vana kapalı kalır | Bir şey ters giderse ne olur? Kamera görmezse, Linux tarafı durursa ya da elektrik kesilirse vana kapanır. Sistem güvenli tarafta hata yapar. | And if something goes wrong? If the camera goes blind, the Linux side stops or the power fails, the valve closes. The system fails safe. |
| 7 | 2:40–2:50 | Şemada iki işlemci vurgulanır: Linux ↔ mikrodenetleyici | UNO Q'nun iki beyni var: biri görüntüyü işliyor, diğeri ne olursa olsun vanayı koruyor. | The UNO Q has two brains: one processes the images, the other guards the valve no matter what. |
| 8 | 2:50–3:00 | Takım, laboratuvarda; son kart: proje adı, Project Hub bağlantısı | Biz AquaSentinel ekibiyiz. Projeyi beğendiyseniz Project Hub'da bir "Respect" verin! | We're the AquaSentinel team. If you like the project, give it a Respect on Project Hub! |

## Çekim listesi

İşaretleyerek ilerleyin. Her çekimi **en az 5 saniye** sabit tutun; kurguda kısaltmak kolaydır, eksik çekim sonradan tamamlanamaz.

**Daphnia ve cihaz**
- [ ] Daphnia yakın plan: USB mikroskop kamerasının görüntüsü ya da telefona takılan makro lens (sahne 1)
- [ ] Takip çerçeveli görüntü: kartın `data/snapshot.jpg` dosyası ya da panelin kamera görüntüsü (sahne 1, 5a)
- [ ] Cihazın genel görüntüsü, üç açıdan (sahne 3)
- [ ] LED matriste **OK**, **ALARM** ve **FAIL**: odayı biraz karartın, matris daha net görünür

**Yapım (cihaz kurulurken çekin, sonra tekrarlanamaz)**
- [ ] 3D yazıcı akış hücresini basarken (hızlandırılmış çekim)
- [ ] Lamların yapıştırılması, ağın takılması
- [ ] Kablolama: üstten genel görüntü ve MOSFET modülünün yakın planı
- [ ] Kutunun kapanması

**Demo (tek seferde, kesintisiz çekim)**
- [ ] Ana kamera cihazı ve çıkıştaki suyu görsün; kadrajda **bir saat** olsun
- [ ] Aynı anda bilgisayarda panelin ekran kaydı (OBS ya da Windows'ta Win+Alt+R)
- [ ] Telefonun ekran kaydı (Telegram mesajı gelirken)
- [ ] Ses: vananın "tık" sesi ve buzzer net duyulsun (harici mikrofon ya da sessiz oda)

**Güvenli mod**
- [ ] Kamera kablosunun çekilmesi, ardından **FAIL** ve vananın kapanması
- [ ] Adaptörün çekilmesi: vana kapalı kalır

**Fotoğraflar (yazı ve ZIP için, aynı gün)**
- [ ] `kapak`: bitmiş cihaz, LED matriste **OK**, temiz arka plan
- [ ] `proje`: cihaz çalışırken, panel ekranı arkada
- [ ] Takım fotoğrafı, laboratuvarda

## Çekim günü kontrol listesi

- [ ] Laboratuvar sorumlusunun onayı alındı; referans madde ve derişimi belirlendi
- [ ] Daphnia'lar en az 30 dakikadır akış hücresinde; temiz su referansı öğrenildi (panelde **NORMAL**)
- [ ] Temiz su ve kirletici için ayrı, etiketli kaplar; atık kabı hazır
- [ ] Panel bilgisayarda açık; telefonda Telegram grubu açık
- [ ] Telefon ve bilgisayarda **Rahatsız Etmeyin** açık (çekimde kişisel bildirim çıkmasın)
- [ ] Kamera: yatay, 1080p, 30 FPS; tripod; **odak ve pozlama kilitli**
- [ ] Yedek pil ve hafıza alanı

## Prova (kart gelmeden de yapılabilir)

Panel ekran kaydını ve kurgu düzenini önceden denemek için cihaz yerine dizüstü bilgisayar kullanılabilir. Doruk şunu çalıştırır:

```bash
python vision/laptop_board.py --synthetic --learn-windows 6 --toxic-at 120
```

Panel 2 dakikada **ÖĞRENİYOR → NORMAL → ALARM** akışını gösterir. Bu görüntüler videoda **yalnızca "simülasyon" yazısıyla** kullanılabilir; asıl demo gerçek cihazla çekilmeli.

## Kurgu ve teslim

- **Ücretsiz kurgu programları:** CapCut, DaVinci Resolve, Clipchamp (Windows ile gelir).
- **Altyazı:** Türkçe anlatım; İngilizce altyazı videoya gömülü olsun ya da YouTube'a ayrı dosya olarak yüklensin.
- **Dışa aktarma:** MP4 (H.264), 1080p, 30 FPS.
- **YouTube:** takım hesabına yükleyin, **herkese açık** ya da **liste dışı** olarak. Kılavuz, Project Hub'daki bağlantıların herkese açık ve kalıcı olmasını istiyor; bağlantı Project Hub'daki **Documentation** alanına eklenir.
- **Robotistan:** videoyu fotoğraflarla aynı klasöre `video.mp4` adıyla koyun. `python scripts/build_submission.py --media <klasör> ...` dosyayı `takımadı_video.mp4` olarak ZIP'e ekler. ZIP 25 MB'ı geçerse e-postaya Drive bağlantısı olarak eklenir.

## Bitti sayılır

- [ ] Ana video (≤ 3 dk) YouTube'da; bağlantısı Project Hub'da ve e-postada
- [ ] Kısa tanıtım (30 sn) paylaşıldı, Project Hub bağlantısıyla
- [ ] `video.mp4`, `kapak.*`, `proje.*` ve yapım fotoğrafları ortak Drive klasöründe
