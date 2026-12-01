# Dashboard ve Supabase güvenlik denetimi (1 Aralık 2026)

Kapsam: `dashboard/` (Next.js), `dashboard/supabase/*.sql`, kartın yükleme kodu
(`app/python/aquasentinel/telemetry.py`, `main.py` içindeki komut işleme) ve canlı Supabase
projesi `aqlsjwmlqecarfrqvooz`. Canlı veritabanında **yalnızca okuma** yapıldı (Supabase
güvenlik danışmanı + `select` sorguları); hiçbir tablo, fonksiyon veya ayar değiştirilmedi.

## 1. Gizli bilgi taraması

- Tüm git geçmişi (134 commit, tüm dallar) tarandı: Supabase secret/service_role anahtarı, JWT,
  Telegram bot token'ı, GitHub/AWS/Google/Tailscale anahtarı, özel anahtar, parola içeren
  bağlantı adresi, `device_key` değeri.
- **Sonuç: gerçek bir sır yok.** Bulunanların hepsi yer tutucu: `dashboard/.env.example`
  içindeki `sb_publishable_…` (kısa, tek karakter tekrarı), README ve testlerdeki
  `device_key` örnekleri. `scripts/check-secrets.sh` de temiz (`No secrets found in 134 commits`)
  ve CI her PR'da çalıştırıyor.
- Publishable anahtar ve proje adresi zaten tarayıcıya giden herkese açık değerlerdir; güvenlik
  RLS ve fonksiyon yetkilerine dayanır (aşağıda).
- Anahtar döndürme (rotation) **gerekmiyor**.

## 2. Yetki modeli (doğrulandı)

| Nesne | anon (ziyaretçi) | authenticated (girişli) | Kontrol |
|---|---|---|---|
| `readings`, `events`, `snapshots` | okur | okur | RLS `public read`, yazma yetkisi yok |
| `devices` | `key_hash` hariç okur | aynı | sütun yetkisi |
| `team_members`, `device_watch` | göremez | göremez | yetki ve politika yok |
| `commands` | göremez | yalnız ekip üyesi okur | RLS `is_team_member()` |
| `ingest`, `upload_snapshot`, `fetch_commands` | çağırır | çağırır | içeride cihaz sırrının SHA-256'sı karşılaştırılır |
| `request_reset` | çağıramaz | yalnız ekip üyesi başarılı olur | fonksiyon içinde `is_team_member()` |
| `check_devices_offline`, `thin_old_readings` | çağıramaz | çağıramaz | yalnızca pg_cron |

Bu kurallar `schema.test.mjs` ile (PGlite üzerinde, Supabase rolleriyle) test ediliyor.

**Supabase danışman uyarıları ve değerlendirmesi**

- *"anon SECURITY DEFINER fonksiyon çalıştırabiliyor"* (`ingest`, `upload_snapshot`,
  `fetch_commands`, `is_team_member`): **bilerek böyle.** Kartın Supabase hesabı yok; kimliği
  cihaz sırrıyla kanıtlanıyor. Yanlış sırla çağrı hata verir ve hiçbir şey yazmaz (testli).
- *`rls_auto_enable()`*: depoda değil, Supabase'in yeni tablolarda RLS'yi açan olay tetikleyicisi
  (`ensure_rls`). Tipi `event_trigger` olduğu için API'den çağrılamaz; dokunulmadı.
- *`team_members` RLS açık ama politika yok*: **bilerek**, tablo API'ye tamamen kapalı.
- *Sızdırılmış parola koruması kapalı* (HaveIBeenPwned): ücretli plan özelliği olabilir; ekipte
  2 hesap var, güçlü parola yeterli.

## 3. Reset akışı (MCU son karar verici)

Panelden `request_reset` → `commands` satırı (10 dk geçerli, tekrar tıklama kuyruk yapmaz) →
kart `fetch_commands` ile alır → `REMOTE_RESET` + `REMOTE_RESET_ACK` olayı yazar.
**Kart hiçbir Bridge çağrısı yapmaz, valf açılmaz**; valfi yalnızca cihazdaki düğme açar
(`main.py` `handle_commands`, MCU tarafı `safety.h`). Sunucu tarafında valfi açabilecek bir
komut tipi yok (`commands.type` yalnızca `RESET`, CHECK kısıtı).

Notlar (değişiklik gerektirmez):
- `fetch_commands` komutu teslim anında "tüketildi" işaretler. Kart izleme kaybındayken
  komut kartın belleğinde bekler ve izleme dönünce kayda geçer; valfi etkilemediği için sorun yok.
- Canlı veride eski sürümden kalma 1 adet `REMOTE_RESET_REFUSED` olayı var; panel bunu hâlâ
  doğru gösteriyor.

## 4. Veri bütünlüğü

**Düzeltildi (bu PR):**
1. **Yinelenen kayıt.** Kart bir partiyi gönderip yanıtı alamazsa (15 sn zaman aşımı) aynı
   partiyi tekrar yollar; sunucu ilkini kaydetmişse satırlar iki kez yazılıyordu. 48 saat testi
   gibi uzun kayıtlarda bu, ortalamaları ve olay sayılarını bozar. Artık `readings (device_id, ts)`
   ve `events (device_id, ts, type)` benzersiz; `ingest()` tekrarları sessizce atlar. Şema
   yeniden çalıştırılınca eski kopyalar (varsa) temizlenir. Canlı veride şu an kopya **yok**.
2. **`received_at`.** `ts` kartın saati; kesinti sonrası tampondan gelen ölçümler geç gelir. Yeni
   sütun sunucunun alış zamanını tutar: canlı ile sonradan yüklenen veri ayrılabilir, kart saati
   kayması görülebilir. Eski satırlarda boş (bilinmiyor) kalır.
3. **Realtime kopması.** Bağlantı koptuğunda aradaki ölçümler ve **alarm olayları** panele hiç
   gelmiyordu (sayfa yenilenene kadar). Artık yeniden bağlanınca seçili aralık yeniden yüklenir.
4. **Geç gelen ölçümler.** Tampondan gelen eski ölçüm listenin sonuna eklenip "son ölçüm" gibi
   görünebiliyordu; liste artık zamana göre sıralı tutuluyor.

**Demo verisi gerçek veriye karışmıyor (doğrulandı):** normal demo modu Supabase ayarları
olmadan derlenen sitede açılır; canlı sitede `?demo` ile **sunum modu** da aynı demoyu açar
(Supabase istemcisi verilmez, ekip girişi ve reset kapalı). İkisi de tamamen tarayıcıda üretilir, veritabanına yazmaz, uyarı
sesi/bildirimi tetiklemez (`useAlerts` demoda boş liste alır) ve "DEMO MODU · SİMÜLE VERİ"
bandı görünür. `vision/laptop_board.py` varsayılan olarak ayrı `laptop-test` cihazına yükler.

**Canlı veritabanı durumu (okuma, 1 Aralık 14:40 UTC):** tek cihaz `lab-1`; 1.162 ölçüm
(27 Kas 17:18 – 28 Kas 13:35 UTC), son veri alışı 29 Kas 16:11 UTC (o günden beri kart veri
göndermiyor); kopya ve gelecek tarihli satır yok; boyut 12 MB; `aquasentinel-thin-readings`
zamanlayıcısı kurulu, **çevrimdışı uyarısı (`offline-alert.sql`) kurulu değil** (Vault'ta
Telegram sırları yok, #59 ile birlikte).

Bilimsel kullanım için uyarı: 27–28 Kas kayıtları denemelerdir (MCU sürekli FAILSAFE, 28 Kas
alarmları phototaxis kaynaklı). Baseline analizine alınmamalı; gerçek deney başladığında
zaman aralığı not edilmeli.

## 5. Eksik veri ve bayat telemetri (doğrulandı)

- Son ölçüm 60 sn'den eskiyse (veya kart saati 60 sn'den fazla ileriyse) panel tüm durumları
  "çevrimdışı / bayat değer" gösterir; valf ve pompa "bilinmiyor" olur (`presentation.ts`).
  Eski bir "açık" durumu güncelmiş gibi gösterilmez.
- Kamera görüntüsü 2 dk'dan eskiyse "bayat" etiketi alır.
- Sunucu tarafında 5 dk sessizlikte Telegram uyarısı hazır ama kurulmadı (yukarıda).

## 6. Kullanıcının yapması gerekenler (canlı ayar, onay gerekir)

1. **Şemayı uygula:** Supabase → SQL Editor → `dashboard/supabase/schema.sql` dosyasının
   tamamını çalıştır (tekrar çalıştırmak güvenli, testli). Uygulanmazsa kart eskisi gibi çalışır;
   yalnızca kopya engeli ve `received_at` devreye girmez.
2. **Yeni kayıtları kapat:** Authentication → Sign In / Providers → "Allow new users to sign up"
   kapalı olmalı. Reset yetkisi e-posta adresine bağlı; açık kayıt + kapalı e-posta onayı, ekibe
   henüz eklenmemiş bir adresin başkası tarafından alınmasına izin verebilir. (Bu ayar SQL ile
   okunamıyor; şu an 2 hesap var, ikisi de ekipte.)
3. Telegram kurulunca `offline-alert.sql` (#59).

## 7. Kalan riskler

- Cihaz uçlarında hız sınırı yok; biri yanlış sırla çok çağrı yapabilir (veri yazamaz, yalnızca
  yük). Sır uzun ve rastgele olduğu sürece tahmin edilemez.
- Kamera görüntüsü herkese açık (tasarım gereği, kamu demosu). Laboratuvarda kişi görüntüsü
  çıkmamasına dikkat.
- Content-Security-Policy başlığı yok (diğer güvenlik başlıkları var). Sitede kullanıcı içeriği
  gösterilmediği için düşük risk; Next.js satır içi betikleriyle sınamadan eklenmedi.
- Fiziksel doğrulama: gerçek kartla reset → `REMOTE_RESET_ACK` → düğme → `MCU_NORMAL`
  zinciri ve realtime yeniden bağlanma henüz canlı denenmedi (#54, #60).
