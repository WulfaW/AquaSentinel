# Çalışma kuralları

1. **Ortam Windows (PowerShell).** `git commit`, `git push`, python betikleri, ssh ile uzak karta bağlanma ve testleri kullanıcıya yaptırma; her zaman kendi Bash/Terminal aracınla doğrudan kendin çalıştır. Karta (`arduino@192.168.0.140`) ssh anahtarıyla şifresiz bağlanılır, şifre gerekmez.
2. **GitHub deposu kullanıcıya ait.** Herhangi bir değişiklikte PR açmayı teklif etme; onay beklemeden doğrudan `main` dalına commit edip pushla.
3. **Kısa ol.** Uzun açıklamalar ya da "şunu çalıştırır mısın" gibi adımlar verme; işi kendin yap, sadece sonucu ve varsa hatayı tek paragrafta özetle.

> Not (29 Kas 2026): kural 3 durum ve komut sonuçları içindir. Planlama, inceleme ve görev dağılımı gibi tasarım konularında kullanıcı **ayrıntılı** cevap istedi ("10 saniyelik cevap çok kısa"). Kullanıcı = **WulfaW** (depo sahibi); commit yazarı olarak görünen "Khan-Doruk" bu bilgisayarın git ayarıdır, kullanıcının kimliği değildir.

**Ayrıntılı durum, kararlar ve yapılacaklar: [`MEMORY.md`](MEMORY.md)** (her oturumun başında oku). Görevler: GitHub Issues, ana liste [#12](https://github.com/WulfaW/AquaSentinel/issues/12).

# Proje

AquaSentinel: *Daphnia magna* davranışını kamerayla izleyip su kirliliğini erken uyaran prototip (Arduino UNO Q yarışması, Robotistan Project Hub). **Son tarih ve yayın: 17 Ocak 2027 (30 Aralık'tan uzatıldı, 18 Ara).** Takım: WulfaW (yazılım, test, tedarik), Kerem (3B baskı, laboratuvar, biyoloji), Dorukhan (rolü belirsiz).

## Mimari (özet)

- **Linux tarafı** (`app/python/main.py`): kamera → renk tabanlı hayvan tespiti → izleme → 10 sn'lik pencere metrikleri → iki taraflı CUSUM dedektörü (uyarı 4, alarm 7, öğrenme 180 pencere = 30 dk) → Supabase telemetrisi ve Telegram. Kamera kaynağı: `camera_source` (ESP32-CAM OV5640 MJPEG, `:81/stream`; tablet/DroidCam yedek).
- **MCU tarafı** (`app/sketch/safety.h`, `sketch.ino`, STM32U585): durumlar NORMAL / ALARM / FAILSAFE, **açılışta FAILSAFE**. Linux'tan 2 sn'de bir heartbeat, **6 sn gelmezse FAILSAFE**. Pompa yalnızca NORMAL'de çalışır; ALARM ve FAILSAFE'te pompa ve valf kapalı. Çıkış **yalnızca cihazdaki düğmeyle**; alarm kilidi FAILSAFE boyunca korunur (Linux dönünce yeniden ALARM). Bridge fonksiyonları: `heartbeat`, `raise_alarm`, `set_pump`, `get_state`, `get_pump_quiet_ms`, `get_temperature`; **reset fonksiyonu yok** (`request_reset` 1 Ara'da kaldırıldı, #69). MCU donanım watchdog'u **yok** (UNO Q belgelerinde desteklenmiyor, bkz. `docs/architecture.md`).
- **Ek güvenlik (Linux):** donmuş kare tespiti, kamera yok (10 sn) / hayvan yok (30 sn) → izleme kaybı → valf kapanır; pompa durduktan sonra `window_s + pump_settle_s` (18 sn) dolmadan biten pencere yargılanmaz; akış sağlıksızsa (< 5 FPS ya da > 1 sn boşluk) pencere yargılanmaz, 30 sn sürerse izleme kaybı.
- **Dashboard** (`dashboard/`, Next.js 16.4.6 + Supabase `aqlsjwmlqecarfrqvooz`, Vercel `aquasentinel-wulfas-projects.vercel.app`; `aquasentinel-jet.vercel.app` de var, resmî adres seçilmedi). Ekip girişi ve `team_members` tablosu. **Panelden reset valfi açmaz:** kart isteği kaydedip onaylar (`REMOTE_RESET`, `REMOTE_RESET_ACK`), valfi yalnızca cihazdaki düğme açar.
- **Su yolu:** numune kabı → peristaltik pompa → akış hücresi → atık. Valf yok; akışı pompanın durması keser (suyla denenmedi).
- **Akış hücresi v2** (`hardware/flow-cell/`): alt cam yapıştırılı, **üst cam sökülebilir** (oluğa silikon şerit/0,8 mm kordon + 4 M3 vidalı kelepçe, kulaklarda somun yuvası). 4 ve 5 mm derinlik. STL: `hardware/flow-cell/stl/v2/` (hücre, kelepçe, 4 numune). İki hücre ve iki kelepçe basıldı, vidalar kuru provada uydu; cam, silikon ve su denenmedi.
- **Elektrik** (`hardware/wiring/README.md` tablosu doğrudur, KiCad resmi geride): 12 V ≥ 2 A → 3 A sigorta → kart VIN (hep açık) ve ana şalter (yalnızca pompa/valf hattı) → tek LR7843 MOSFET modülü (pompa D6; valf alınmadı, D5 boş), 1N4007 + 100 nF, 1000 µF, buzzer BC337 (D7), buton D4. DS18B20 (D2) alınmadı.

## Komutlar

```bash
CXX=".venv/Scripts/python -m ziglang c++" bash scripts/test-firmware.sh   # MCU kuralları (32 test, 2641 kontrol)
.venv/Scripts/python -m pytest -q                                          # 126 Python testi (python-docx openpyxl manifold3d trimesh matplotlib pyflakes kurulu olmalı)
cd dashboard && npm run typecheck && npm run build                         # dashboard
python hardware/flow-cell/flow_cell.py --preview                           # hücre STL'leri ve geometri kontrolleri
python scripts/deploy_board.py --host 192.168.0.140                        # karta yükle (ayarlar korunur)
codex exec -m gpt-6.2-sol -s read-only --skip-git-repo-check -c 'mcp_servers={}' -c 'features.plugins=false' -C <klasör> "<istek>"   # ikinci görüş
```

## Tuzaklar

- Bash'te `sleep` engelli: `until ...; do sleep 2; done` kullan. CI'da trimesh grafik motoru yok (`Manifold.decompose` kullan).
- DroidCam aynı anda tek istemciye yayın yapar (laptop penceresi açıksa kart bağlanamaz).
- ChatGPT/Codex incelemeleri **girdi**dir: bulguları depodan doğrula, yanlışsa söyle (Codex ve ChatGPT mesh numunesindeki hatayı ilk turlarda kaçırdı; STL'leri hesaplayarak kontrol et).
- Şifre, token ve anahtar yazma/gösterme; sipariş, ödeme, hesap açma kullanıcıdadır.
