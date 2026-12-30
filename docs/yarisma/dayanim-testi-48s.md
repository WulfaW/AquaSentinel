# 48 saat dayanım testi formu

Yazdırıp test boyunca cihazın yanında tutun. Her satır elle doldurulur; boş kalan alan "bakılmadı" demektir, "sorun yok" değil. Bittiğinde fotoğrafını çekip ilgili Issue'ya ekleyin ve ham CSV'yi `data/raw/` adlandırmasıyla saklayın.

Üç tür 48 saat testi var; hangisi olduğunu işaretleyin:

- [ ] **A · Sızıntı** (hayvansız, yalnız su; #56)
- [ ] **B · Malzeme bekletme** (hücre suyunda hayvanlar + kontrol kabı; #56)
- [ ] **C · Sistem dayanımı** (hayvanlı, akışlı, uygulama çalışıyor; #46, #52)

## 1. Başlangıç bilgileri

| Alan | Değer |
|---|---|
| Test türü (A / B / C) | |
| Başlangıç tarihi ve saati | |
| Bitiş tarihi ve saati (planlanan) | |
| Sorumlu kişi(ler) | |
| Depo commit'i (`git rev-parse --short HEAD`) | |
| Kartın `config.json` sonuçları etkileyen ayarları: `window_s`, `learn_windows`, `h_warning`, `h_alarm`, `threshold`, `polarity`, `min_area_px`/`max_area_px`, `mm_per_px`, `q10`, `pump_on_s`, `pump_period_s`, `pump_settle_s`, `camera_source` | |
| `config.json`'un koşu adıyla saklanan kopyası (gizli değer içermediği kontrol edildi) | |
| Koşudan önce eski `metrics.csv` arşive taşındı mı (yalnızca bu koşunun satırları) | |
| Hücre sürümü ve derinlik (v2 4 mm / 5 mm), malzeme (PLA/PETG, renk) | |
| Conta (silikon şerit / kordon çapı), silikon kürlenme süresi | |
| Kamera (ESP32-CAM, yedek tablet veya diğer), yükseklik (mm) | |
| D5 valf çıkışı | Boş |
| Işık (kaynak, parlaklık ayarı, kabin var mı) | |
| Hayvan sayısı, kaynak kültür, boy (C ve B için) | |
| Su: tür (kültür ortamı / dinlendirilmiş), hazırlanan hacim (L) | |
| Başlangıç su sıcaklığı (haricî termometre) | |

## 2. Başlangıç kontrolleri

- [ ] Fotoğraf: düzeneğin tamamı, hücre yakın plan
- [ ] Sızıntı için (A ve C): suya birkaç damla gıda boyası, hücrenin, hortum bağlantılarının ve dikenlerin altına beyaz kâğıt havlu. Kuruyan damla bile renkli iz bırakır; havlu test bitene kadar değiştirilmez ve silinmez
- [ ] Giriş kabı 48 saate yeter (rehber 06 Adım 2 hesabı)
- [ ] Atık kabı taşmaz
- [ ] Panelde cihaz görünüyor, son veri < 1 dk önce (C)
- [ ] G3–G13 güvenlik testleri bu düzenekle daha önce geçti (C) — tarih: ______

## 3. Kontrol kayıtları

İlk 6 saat her 2 saatte, sonra en az her 6–8 saatte bir (gece en az bir kez). Bir sorunda saat ve ne yapıldığını "Not"a yazın.

| # | Tarih/saat | Geçen sa | Sızıntı (yok / damla / ıslak) | Kabarcık | Su sıcaklığı °C | Görünen canlı / hareketsiz / ölü | Panel durumu (LEARNING/NORMAL/WARNING/ALARM/NO_DATA) | MCU (NORMAL/ALARM/FAILSAFE) | Giriş kabı kalan (L) | Not | Paraf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | 0 | | | | | | | | | |
| 2 | | 2 | | | | | | | | | |
| 3 | | 4 | | | | | | | | | |
| 4 | | 6 | | | | | | | | | |
| 5 | | 12 | | | | | | | | | |
| 6 | | 18 | | | | | | | | | |
| 7 | | 24 | | | | | | | | | |
| 8 | | 30 | | | | | | | | | |
| 9 | | 36 | | | | | | | | | |
| 10 | | 42 | | | | | | | | | |
| 11 | | 48 | | | | | | | | | |

B türünde ayrıca kontrol kabı için ikinci bir sütun grubu (canlı / hareketsiz / ölü) yanına yazılır.

## 4. Olay kaydı

Uyarı, alarm, FAILSAFE, yeniden başlatma, elektrik kesintisi, kamera kopması, elle müdahale. Dashboard olay günlüğünden de doğrulayın.

| Tarih/saat | Olay | Sebep (biliniyorsa) | Ne yapıldı | Kim |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |

## 5. Bitiş

| Alan | Değer |
|---|---|
| Gerçek bitiş saati ve toplam süre | |
| Kesinti var mı (toplam dakika) | |
| Sızıntı (A): kâğıt havlu kuru mu, hangi noktada ıslaklık | |
| Hayvanlar bitişte: canlı / hareketsiz / ölü (hücre) | |
| Hayvanlar bitişte: canlı / hareketsiz / ölü (kontrol kabı, B) | |
| Yanlış alarm sayısı (C, temiz suda tüm WARNING/ALARM) | |
| NO_DATA / izleme kaybı sayısı ve toplam süresi (C) | |
| FPS aralığı (C, `metrics.csv`) | |
| Ham veri dosyası adı | |
| Fotoğraflar (yol/bağlantı) | |

## 6. Değerlendirme

- [ ] **Geçti** · [ ] **Kaldı** · [ ] **Yarıda kesildi**

Geçme ölçütleri (önceden belirlenmiştir, sonradan değiştirilmez):

- **A:** Hiçbir kontrolde damla yok **ve** test sonunda kâğıt havluda boya izi yok. (Havlu yoksa iddia yalnızca "kontrol saatlerinde sızıntı görülmedi" olarak yazılır.)
- **B:** Kontrol kabında hareketsiz + ölü ≤ %10 (değilse test **geçersiz**, kültür sorunu; tekrar edilir). Test grubunda hareketsiz + ölü ≤ %10 **ve** kontrolden en fazla 1 hayvan fazla. Sayılar her durumda olduğu gibi yazılır.
- **C:** Kesintisiz 48 sa; temiz suda yanlış alarm 0; hücrede hareketsiz + ölü ≤ %10; uygulama kendiliğinden yeniden başlamadı (başladıysa saatini yaz).

Kalırsa sebep ve sonraki adım:

```text



```

İmza / tarih: ______________________
