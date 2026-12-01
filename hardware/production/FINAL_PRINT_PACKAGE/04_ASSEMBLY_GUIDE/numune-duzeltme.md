# Numune başarısız olursa: düzeltme rehberi

Her numune bir soruyu cevaplar. Başarısız olursa sırayla: **(1) ölçün ve fotoğraflayın**, (2) bedava/elde çözüm, (3) dilimleyici ayarı, (4) parametre değişikliği (dosyayı yeniden ürettirin), (5) satın alma yalnızca son çare ve **onayla**. Sonucu her zaman #55'e yazın: "geçti/kaldı + ölçü + fotoğraf". Genel tablo `docs/mekanik-denetim.md` §3 (depoda: docs/mekanik-denetim.md)'te; burada numune numune, karar sırasıyla var.

Parametre değişikliği gereken durumda ölçüyü yazmanız yeter: `flow_cell.py`'de karşılığı aşağıda verilen parametre değiştirilir, STL'ler ve bu paket yeniden üretilir. **Mevcut hücre dosyaları ölçüm gelmeden değiştirilmez.**

## P01 · Çerçeve uyum numunesi (lam cebi, oluk, delik hizası)

Önce ölçün: çerçeve dış ölçüsü (kulaklar hariç), cep iç ölçüsü, cep derinliği (cam yokken, kenardan derinlik ölçerle), lam kalınlığı, oluk genişliği.

| Belirti | Olası neden | Çözüm sırası |
|---|---|---|
| Lam cebe girmiyor | Lam 76 × 26 / büyük; ya da ilk katman taşması | Lam 76 × 26 ise `slide_76x26` setini basın. Ölçü doğruysa dilimleyicide "elephant foot compensation" 0,2 mm. Hâlâ sıkıysa `slide_clearance` 0,4 → 0,6 |
| Lam boşluklu, oynuyor | Lam küçük ya da cep büyük basılmış | ≤ 0,5 mm sorun değil (cam kelepçeyle tutulur). Daha fazlaysa `slide_clearance` 0,2 |
| Oluk kapanmış / dar | Aşırı akış, ütüleme (ironing) | Maket bıçağı / 1,5 mm matkap ucuyla elle açın; ütülemeyi kapatın; ilk katman çizgi genişliği 0,4 |
| Delikler kelepçeyle hizasız | Ölçek hatası (X/Y adımları) ya da kelepçe çarpılmış | İki parçayı üst üste koyup kaymayı ölçün. > 0,3 mm ise yazıcı kalibrasyonu; geçici çözüm delikleri 3,5 mm matkapla genişletmek |
| **Conta sıkışması tahminde düşük** | Cep derin ya da lam ince çıktı | Aşağıdaki hesap |

**Conta seçimi (Konu 3 tahmini, ölçüm değil):** cep derinliği, lam kalınlığı ve kordon çapı toleranslarının birlikte hesaplandığı 81 kombinasyonun 6'sında ezilme %10'un altında kalıyor, bu da sızıntı riski demek. Kendi parçanızla şöyle kontrol edin:

- Taşma = kordon çapı − oluk derinliği (0,5 mm) − (cep derinliği − lam kalınlığı). Kelepçe çerçeveye dayandığında kordonun ezilmesi ≈ taşma / kordon çapı.
- Hedef **%15–30**. 0,8 mm kordon, 1,0 mm lam ve doğru derinlikteki cep için ~%25.
- **< %10:** kordon yeterince ezilmiyor demektir (ince lam, derin cep ya da ince kordon). Camın altına pul/folyo koymayın: cam cep tabanından kalkar, hazne derinliği ve kelepçe teması değişir. Sırayla: 0,9–1,0 mm kordon deneyin (kelepçe hâlâ kenara oturuyorsa), ya da boncuğu daha yüksek çekin (48 sa kürlenme). Ölçüleri yazın; gerekirse `groove_depth` 0,5 → 0,4 ile yeni dosya üretilir.
- **> %40:** kordon fazla ezilir, kelepçe kenara oturmayabilir. Daha ince kordon ya da `groove_depth` 0,6.

## P02 · Kulak numunesi (somun yuvası, vida)

| Belirti | Çözüm sırası |
|---|---|
| Somun girmiyor | Havyayla ısıtıp bastırın (PLA'da kolay). Sürekli oluyorsa `nut_af` 5,9 → 6,1 |
| Somun yuvada dönüyor | Bir damla silikonla sabitleyin; ya da `nut_af` 5,9 → 5,8 |
| Vida dişlemiyor | Somun eğik oturmuş: çıkarıp düz bastırın. Delik daralmışsa 3,4 mm matkap |

## P03 · Elek yarığı numunesi

| Belirti | Çözüm sırası |
|---|---|
| Yarık kapalı / çok dar | 0,8 mm iğne ya da maket bıçağı ucuyla açın. Tekrarlarsa `mesh_slot_w` 0,8 → 1,0 (ağ + silikon için yeterli) |
| Yarık geniş, ağ oynuyor | Ağı yarığa koyup iki ucundan silikonla sabitleyin (rehber 04 §3 zaten böyle) |
| Taban ayrılmış | Eski dosyadır (30 Kas öncesi): depodaki güncel `coupon_mesh_slot.stl`'yi kullanın |

## P04 · Hortum dikeni numunesi (en riskli)

Bilinen risk: diken duvarı 0,7 mm, çıkıntılar tablanın 0,2–1,3 mm üstünde **havada başlıyor** (denetimde 4 yüzen parça).

| Belirti | Çözüm sırası |
|---|---|
| Diken sarkık, delik kapalı | Dilimleyicide **yalnızca dikenin altına** destek (support enforcer), z boşluğu 0,2. Delik kapandıysa 1,5 mm matkap ucuyla elle |
| Hortum takarken kırılıyor | Hortumu 1 dk ılık suda (< 40 °C) yumuşatın, dikene düz itin. Dikeni 0,15 mm katman, 5 duvar ile basın |
| Hortum kayıyor / sızdırıyor | Hortumun üstüne pamuk iplik ya da ince kablo bağı |
| Hiçbiri olmuyor | Hazır plastik hortum bağlantısı (PP/PE; **pirinç/bakır değil**, bakır Daphnia'ya zehirlidir) cebe silikonla yapıştırılır. Tasarım değişikliği + satın alma: önce sorun |

## P05/P06 · Hücre ve kelepçe (numunelerden sonra)

| Belirti | Çözüm sırası |
|---|---|
| Kuru delik testinde oluk dibinden ıslaklık (0,66 mm plastik) | %100 dolgu, +5 °C, akış %105 ile yeniden basın; olmazsa dışarıdan ince silikon kat + 48 sa bekletme testi yeniden |
| Cam kenarından sızıntı | Conta ezilmesi düşük: P01 hesabına dönün |
| Kelepçe ortada esniyor | 3 mm kelepçe (P06) kullanın. Konu 3 tahminine göre 5 mm hücrenin 2 mm kelepçesi 0,04–0,22 mm esneyebilir (kordon kuvveti varsayımlı). Gerekirse 3 mm kelepçe + M3 × 10 + kulak altına 1 mm lastik |
| Haznede kabarcık kalıyor | Dik tutup doldurun (çıkış yukarıda). Sürerse 5 mm hücre (P07/P08) |
| 48 sa sonra vidalar gevşemiş | PLA sünmesi: yeniden hafif sıkın, sızıntı testini tekrarlayın, sonucu yazın |

## P09/P10 · Kamera tutucu

| Belirti | Çözüm sırası |
|---|---|
| Hücre durdurucular arasına girmiyor | Basılı hücreyi ölçün; ±0,3 dışındaysa `stop_clear` 0,3 → 0,5 ile tabanı yeniden üretin. Acil çözüm: durdurucuları zımparalayın |
| Kızak kolonda oynuyor | Vidayı sıkın (ön duvar kolona yaslanır). Hâlâ oynuyorsa `sleeve_clear` 0,3 → 0,2 |
| Kızak kolona girmiyor | Kolonu 400 zımparayla hafifçe, ya da `sleeve_clear` 0,4 |
| Kolon eğik / tabla kalkmış | 5 mm brim, ilk katman yavaş; yazıcının Z yüksekliği ≥ 195 mm olmalı |
