# 05 · Demo videosu: senaryo ve çekim planı

**Amaç:** Jürinin ve Project Hub ziyaretçilerinin AquaSentinel'i **çalışırken** görmesi. Video iki puanı doğrudan etkiler: **çalışan prototip (20 puan)** ve **Project Hub etkileşimi (20 puan:** görüntülenme, Respect, yorum). İyi bir video, yazının okunmasını da sağlar.

**Ne zaman:** 12–15 Ocak çekim, 16–17 Ocak son kontrol ve yayın (ekip takvimi, resmî duyuru doğrulanacak). **Süre:** Çekim günü yaklaşık yarım gün, kurgu 1–2 gün.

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

**Canlı yoksa güvenlik demosu (mevcut düzenek):** Kültür tamamen öldü, yeni *Daphnia magna* aranıyor. 1. sahnede kuru hücreyi gösterin: "Kültürümüzü kaybettik. Bu çekimde canlı yok. Kartın güvenli modunu gösteriyoruz." / "We lost our culture. There are no animals in this demo. We are showing the board in fail-safe."

5a–5e ve 6 yerine kartın açılışını çekin. ESP32-CAM yayınını, matrisi, buzzer'ı ve Telegram grubuna gelen uyarıyı gösterin. Kart açılışta zaten FAILSAFE durumundaysa bunu söyleyin. Geçiş süresi yazmayın. Pompa ve deney durumunu çekim günü kontrol edin. Bugünkü kurulum için ekrana yazın: "Pompa bağlı değil. Su akışı test edilmedi. Temiz su referansı ve kirletici sonucu yok." / "The pump is disconnected. Flow is untested. We have no baseline or pollutant results."

**Canlıyla çekim:** 1 ve 5a–5e için sağlıklı kültür, güvenlik ve malzeme kontrolleri, kalibrasyon ve temiz su referansı gerekir. Yalnızca gerçekleşen olayları anlatın. Canlı bulunduğu hâlde deney koşulları sağlanmadıysa güvenlik demosunu çekip gerçek nedeni yazın.

| # | Süre | Görüntü | Anlatım (TR) | Altyazı (EN) |
|---|---|---|---|---|
| 1 | 0:00–0:10 | Canlı varsa Daphnia yakın planı, yoksa yukarıdaki giriş | Bu su pirelerinin yüzme davranışını izlemek istiyoruz. | We want to track how these water fleas swim. |
| 2 | 0:10–0:30 | Musluk, laboratuvar tezgâhı; ekranda "pH · klor · nitrat" yazıları tek tek belirir | Su sensörlerinin çoğu tek bir maddeyi ölçer. Kimsenin beklemediği bir kirletici ya da maddelerin karışımı gözden kaçar. Laboratuvar sonucu geldiğinde ise su çoktan kullanılmıştır. | Most water sensors measure one substance at a time. An unexpected pollutant, or a mix of them, slips through, and lab results come back after the water has been used. |
| 3 | 0:30–0:50 | UNO Q ve ESP32-CAM yayını | Kamera Wi-Fi üzerinden görüntü gönderiyor. Kart, yüzme davranışındaki kalıcı değişimleri arıyor. | The camera streams over Wi-Fi. The board looks for persistent changes in swimming behaviour. |
| 4 | 0:50–1:20 | İki hücre ve kelepçeler, dört M3 × 8 vida ile kuru prova | Kerem iki hücre bastı. Kelepçenin ve somunların oturduğunu kontrol ettik. | Kerem printed two cells. We checked the fit of the clamp and nuts. |
| 5a | 1:20–1:35 | **NORMAL görülürse:** cihaz çalışıyor, LED matriste **OK**. Köşede panel: yeşil **NORMAL**, hız grafiği | Kamera her hayvanı izliyor ve her 10 saniyede yüzme hızını ölçüyor. Önce temiz suda "normal"in ne olduğunu öğreniyor. | The camera tracks every animal and measures swimming speed every 10 seconds. First it learns what normal looks like in clean water. |
| 5b | 1:35–1:45 | **Onaylı koşuda kirletici:** numune suyuna referans madde eklenir. Şişenin etiketi ve saat görünür. | Şimdi numune suyuna düşük derişimde bir kirletici ekliyoruz. | Now we add a low dose of a pollutant to the sample water. |
| 5c | 1:45–2:00 | Gerçek grafik ve saat. Hızlandırma oranını belirtin | [DOLDUR: gözlenen değişim ya da değişim görülmedi] | [TODO: actual observation] |
| 5d | 2:00–2:15 | Alarm olduysa matris ve grup mesajı. Pompa bağlıysa motoru ve çıkışı birlikte çekin. | Alarmda kart pompayı durdurma komutu verir. D5 valf için ayrıldı. [DOLDUR: pompa ve akış gözlemi] | On alarm, the board commands the pump to stop. D5 is reserved for a valve. [TODO: pump and flow observations] |
| 5e | 2:15–2:25 | Deney bitip izleme geri gelince D4 butonunu deneyin. Sonucu kaydedin | Panel yalnızca istek bırakır. Alarmı sıfırlamak için cihazdaki düğmeye basmak gerekir. | The dashboard only logs a request. Resetting the alarm requires the physical button. |
| 6 | 2:25–2:40 | Yalnız kameranın Wi-Fi yayınını durdurun. Karttaki durumu ve buzzer sesini kaydedin. | İzleme kaybolunca kart güvenli moda geçecek şekilde programlandı. [DOLDUR: gözlenen durum] | The board is programmed to enter fail-safe if monitoring is lost. [TODO: observed state] |
| 7 | 2:40–2:50 | Kartta Linux ve MCU tarafını işaretleyin | Linux görüntüyü işler, mikrodenetleyici pompa çıkışını yönetir. | Linux processes the images. The microcontroller controls the pump output. |
| 8 | 2:50–3:00 | Takım, laboratuvarda; son kart: proje adı, Project Hub bağlantısı | Biz AquaSentinel ekibiyiz. Projeyi beğendiyseniz Project Hub'da bir "Respect" verin! | We're the AquaSentinel team. If you like the project, give it a Respect on Project Hub! |

## Çekim listesi

İşaretleyerek ilerleyin. Her çekimi **en az 5 saniye** sabit tutun; kurguda kısaltmak kolaydır, eksik çekim sonradan tamamlanamaz.

**Daphnia ve cihaz** (canlı yoksa ilk iki maddeyi atlayın)
- [ ] Daphnia yakın plan: USB mikroskop kamerasının görüntüsü ya da telefona takılan makro lens (sahne 1)
- [ ] Takip çerçeveli görüntü: kartın `data/snapshot.jpg` dosyası ya da panelin kamera görüntüsü (sahne 1, 5a)
- [ ] Cihazın genel görüntüsü, üç açıdan (sahne 3)
- [ ] LED matriste yalnızca gözlenen durumlar; odayı biraz karartın

**Yapım (cihaz kurulurken çekin, sonra tekrarlanamaz)**
- [ ] Basılmış iki hücre ve iki kelepçe
- [ ] Montaj yapılırsa alt lamın yapıştırılması, ağın takılması
- [ ] Kablolama: üstten genel görüntü ve MOSFET modülünün yakın planı
- [ ] Kutu hazırsa kapağın kapanması

**Demo (tek seferde, kesintisiz çekim)**
- [ ] Kart ve saat kadrajda; su testi yapılırsa pompa ve çıkış da görünsün
- [ ] Aynı anda bilgisayarda panelin ekran kaydı (OBS ya da Windows'ta Win+Alt+R)
- [ ] Telefonun ekran kaydı (Telegram mesajı gelirken)
- [ ] Ses: FAILSAFE'te buzzer net duyulsun

**Güvenli mod**
- [ ] ESP32-CAM yayını, kesinti ve kartın tepkisi
- [ ] Pompa bağlanıp suyla denenirse durduktan sonra hortumdan geçen suyu da gösterin. [DOLDUR: sonuç]

**Fotoğraflar (yazı ve ZIP için, aynı gün)**
- [ ] `kapak`: gerçek düzenek, temiz arka plan
- [ ] `proje`: cihaz çalışırken, panel ekranı arkada
- [ ] Takım fotoğrafı, laboratuvarda

## Çekim günü kontrol listesi

- [ ] Kirletici koşusu varsa laboratuvar sorumlusunun onayı alındı; referans madde ve derişimi belirlendi
- [ ] Canlı çekimde temiz su referansı öğrenildi. Canlı yoksa güvenlik demosu açıklaması hazır.
- [ ] Kirletici koşusu varsa temiz su ve kirletici için ayrı, etiketli kaplar; atık kabı hazır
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
