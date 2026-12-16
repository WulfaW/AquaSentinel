# Bill of materials

Status: **v3, ordering** (29 Nov 2026: safety hardware added after the independent review, valve and camera decided below). Robotistan links, prices and stock were checked on **27 Nov 2026** (from the pages' own product data); recheck stock at checkout.

Competition rule: if Robotistan sells the item, the link **must** point to Robotistan. Items Robotistan doesn't sell (or that don't fit our specs) are bought elsewhere and listed with their required spec.

One of each main part: only cheap consumables (resistors, diodes) come in packs. **Exception (v3):** one spare MOSFET module, because it is the part that switches the water and a burnt one would stop the demo.

## From Robotistan

| # | Item | Qty | Product | Unit TL | Purpose | Status |
|---|---|---|---|---|---|---|
| 1 | Arduino UNO Q | 1 | Competition kit (4 GB, ABX00173) | kit | Main board | received |
| 2 | Peristaltic pump | 1 | [12V Peristaltik Sıvı Pompası, Silikon Tüp, NKP-DC-S10 (Kamoer)](https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g): 12 V, 5 W (≈0.42 A), ≥80 ml/min, 3/5 mm tube | 426.52 | Move sample water through the flow cell; MOSFET #2 (D6), switched on/off (no PWM). Current not on the product page: measure it (wiring check E6) | to order (was out of stock on 8 Nov, check) |
| 3 | MOSFET driver module | 3 | [LR7843 MOSFET Sürücü Kartı](https://www.robotistan.com/lr7843-mosfet-kontrol-modulu): optocoupler input, 3.3–5 V trigger, 0–30 V load, 33 × 16 mm (seller's figures, not tested); screw terminals must be soldered on. Replaces the D4184 module, out of stock on 16 Dec (either works) | 52.44 | #1 valve (D5), #2 pump (D6), #3 spare | to order |
| 4 | Flyback diode | 1 pack of 10 | [1N4007 diyot paketi](https://www.robotistan.com/1n4007-1000v-1a-aksiyel-tipli-diyot-paketi-10-adet): 1000 V, 1 A; 2 used, one across the pump and one across the valve | 0.93 | Absorbs the coil's turn-off spike. Both loads are switched on/off a few times a minute (no PWM), so the slow 1N4007 is enough | to order |
| 5 | DC barrel jack | 1 | [Klemens çıkışlı DC female jack](https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack): 5.5×2.1 mm, center-positive | 9.88 | 12 V input | to order |
| 6 | Temperature probe | 1 | [Su geçirmez DS18B20](https://www.robotistan.com/su-gecirmez-ds18b20-dijital-isi-sensoru): 3.0–5.5 V, stainless 6×30 mm, 1 m | 69.13 | Water temperature (D2) | out of stock at Robotistan on 16 Dec: not ordered for now (the device runs without it). OneWire support on the UNO Q is a [known risk](wiring/README.md#design-notes); fallback is a waterproof 10 kΩ NTC probe |
| 7 | Resistor 4.7 kΩ | 1 pack | [1/4W 4.7K direnç paketi](https://www.robotistan.com/14w-4k7-direnc-paketi-10-adet) | 0.25 | DS18B20 pull-up | to order |
| 8 | Active buzzer | 1 | [85dB aktif buzzer (TMB12A05)](https://www.robotistan.com/12mm-aktif-buzzer-devreli-buzzer): 4–8 V, ≤30 mA | 12.35 | Local alarm (driven from 5 V via transistor, D7) | to order |
| 9 | Push button | 1 | [16 mm basmalı buton, sarı](https://www.robotistan.com/16mm-plastik-basmali-buton-sari-modeli): 16 mm mounting diameter, momentary | 11.11 | Manual alarm reset (D4). The red one is out of stock; the enclosure's Ø16.2 mm hole fits this | to order |
| 10 | NPN transistor | 1 | [BC337-40 TO-92](https://www.robotistan.com/bc337-to92) | 4.32 | Buzzer driver | to order |
| 11 | Resistor 1 kΩ | 1 pack | [1/4W 1K direnç paketi](https://www.robotistan.com/14w-1k-direnc-paketi-10-adet) | 0.25 | Transistor base resistor (D7) | to order |
| 12 | Resistor 10 kΩ | 1 pack | [1/4W 10K direnç paketi](https://www.robotistan.com/14w-10k-direnc-paketi-10-adet); 2 used | 0.25 | Pull-downs on D5/D6: valve and pump stay off while the MCU boots | to order |
| 13 | Electrolytic capacitor | 1 | [1000 µF 25 V kondansatör](https://www.robotistan.com/25v-1000uf-kondansator-paketi) | 9.26 | Across the 12 V rail at the MOSFET modules' power input (stripe to GND): smooths the supply dip when the pump starts so the UNO Q doesn't reset. The page may sell a pack | to order |
| 14 | Breadboard | 1 | [Orta boy breadboard, 400 holes](https://www.robotistan.com/orta-boy-breadboard) | 57.71 | Prototyping | to order |
| 15 | Jumper wires | 1 set | [40 pin M-F jumper, 20 cm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-200-mm) | 56.17 | Wiring | to order |
| 16 | PETG filament | 1 kg | [Fibromast 1.75 mm PETG, şeffaf](https://www.robotistan.com/fibromast-3d-175-mm-petg-filament-seffaf) | 743.79 | Flow cell frame, mounts, enclosure (clear lid shows the LED matrix) | default is PLA (team has no PETG): buy only if the PLA cell leaks or the box overheats |

**Robotistan subtotal:** ≈ 814 TL (rows 1–16) + ≈ 100 TL for rows 29–31 and 38 (≈ 1,558 TL with the filament); +52 TL for the spare module.

The voucher is 50 USD (≈ 2,500 TL at the central bank's 6 Nov rate; check its terms). Robotistan does not sell the valve, the camera, the OTG adapter or a 3 A supply (see below), so about 1,000 TL of it has nothing useful to buy here.

## From other suppliers

| # | Item | Qty | Required spec | Purpose | Status |
|---|---|---|---|---|---|
| 17 | Normally-closed valve | 1 | **Decision (29 Nov): do not buy a valve yet.** Robotistan has no 12 V push-pull solenoid in stock (only a 24 V one, which would give ~¼ of the force at 12 V) and no usable 12 V fluid valve; a home-made pinch valve is unproven. Ask [Royal Green's 12 V 1/4″ plastic NC valve (2,150 TL, 6 in stock)](https://royalgreen.com.tr/urun/12-volt-1-4-mavi-selenoid-valf/) three things: *direct-acting? works at 0 bar? any copper/brass wetted parts?* Buy it only if all three answers are good. If not, the **pump stops and its rollers close the tube** (the MCU already stops the pump in ALARM/FAILSAFE), and the valve is dropped as a safety claim. Rejected: direnc.net 2W-025-08 (brass, copper is toxic to Daphnia), pilot-operated valves (need ≥ 0.02 MPa). | Shut off water on alarm; MOSFET #1 (D5) | **on hold until the vendor answers**; test pump leak-through with the pump stopped (water level difference 5 cm) before claiming it closes |
| 18 | Camera | 1 | **Decision: keep the tablet (DroidCam stream) for the demo; buy the ESP32-CAM OV5640 as the fixed-focus-adjustable backup** ([Robotistan, ≈ 1,012 TL, in stock](https://www.robotistan.com/esp32-cam-wifi-bluetooth-gelistirme-karti-ov5640-kamera-modul)) + FTDI USB-serial adapter (≈ 99 TL) + its own 5 V 2 A supply (not from the 12 V rail). The app already reads a network stream (`StreamCamera`). Ideal part, if it ever comes in stock: UVC macro USB camera (Arducam B0468 by quote at AREMAK; Robotistan OV5640 USB camera 2,097–2,441 TL is out of stock). Cheap USB microscopes: field of view too small for the 45–50 mm cell. | Imaging the Daphnia | tablet in use; ESP32-CAM OV5640 (code 25288) + FTDI planned, **purchase approval pending** Robotistan's answer on focus distance and FPS, and the voucher terms (#51) |
| 19 | 12 V power supply | 1 | 12 V **3 A**, 5.5×2.1 mm center-positive plug. *Robotistan has no 3 A or larger supply in stock (checked 27 Nov); its 12 V 2 A leaves too little margin for pump + valve + board.* | Board (VIN), pump, valve | not sold by Robotistan (16 Dec): use a 12 V ≥ 2 A adapter from home; with no valve fitted this should be enough, not measured |
| 20 | USB-C OTG adapter | 1 | USB-C male → USB-A female, USB 2.0 or 3.x; not needed with a Type-C camera | Camera on the board's USB-C port | to order |
| 21 | M3 screws, nuts, washers | 38 + 30 nuts + 4 washers | One full device (default options, coupons excluded): 8 × M3 × 8 (cell clamp 4, camera carriage 1, brand plate 2, probe holder 1), 10 × M3 × 10 (enclosure lid 4, ESP32-CAM adapter 4, valve adapter 2), 12 × M3 × 12 (tray corners), 4 × M3 × 6–8 (UNO Q), 4 × M3 × 25 + 4 washers (enclosure ears → feet → base plate), 30 × M3 hex nuts ISO 4032 (5.5 mm AF). Parts inside the undrilled tray are taped. Per-part list: [`production/baski-tablosu.md`](production/baski-tablosu.md) §3 | Whole device | to find (check Robotistan first) |
| 22 | LED tracing pad | 1 | A5, USB-powered, dimmable, even illumination; **on its own USB charger, not on the 12 V rail**, so the backlight doesn't flicker when the pump starts | Bright-field backlight | to order |
| 23 | Silicone tubing | 1–2 m | Food-grade silicone, **3 mm ID × 5 mm OD** (matches the pump) | Fluid lines | to order |
| 24 | Barbed connectors | set | 3 mm barb T/Y and straight connectors; reducers for the valve size | Fluid lines | to order |
| 25 | Aquarium silicone | 1 | 100% silicone, aquarium-safe, **no anti-mould additive**; fully cured before contact with Daphnia | Seal flow cell windows | to order |
| 26 | Mesh | small piece | Nylon or stainless, ~200 µm opening (~70–80 mesh) | Keep Daphnia in the cell | to order |
| 27 | Glass microscope slides | 2+ | — | Flow cell windows | to find |
| 29 | Fuse | 3 | [5×20 mm 3 A cam sigorta](https://www.robotistan.com/5x20mm-16), 1.48 TL; inline holder not sold by Robotistan (find elsewhere or use a fuse-holder terminal block) | 12 V line, right after the barrel jack | to order |
| 30 | Main switch | 1 | [KCD4 geniş ışıklı anahtar 10A](https://www.robotistan.com/kcd4-genis-isikli-anahtar-sari-10a), 18.52 TL (rocker). Robotistan's 16 mm E-stops are sold out | Cut the **pump and valve** by hand (actuator branch only; the board stays powered so Linux is never cut). Lamp voltage and pinout are not on the page: wire only the two switching pins ([note](wiring/README.md#design-notes)) | to order |
| 31 | Terminal blocks | 6 | [KF2EDGV 5.08 mm 2-pin](https://www.robotistan.com/kf2edgv-508-2p), 8.09 TL | Pump, valve, supply, buzzer connections | to order |
| 32 | Schottky diode | — | **Dropped:** Robotistan has no 3 A Schottky in stock (only 10 A+ TO-220 parts); the 1N4007 in row 4 stays | — | dropped |
| 33 | 100 nF capacitors | 1 pack | Ceramic 50 V, one across each motor/coil terminal pair; 2 used | Switching noise | to find |
| 34 | Wire | 2 m each | 0.5–0.75 mm² red/black stranded; not found at Robotistan, any local electronics/hardware shop | Wiring | to find |
| 35 | Sample + waste containers | 2 | Food-safe, with lids; waste lower than the cell outlet | Sample in, waste out | to find |
| 36 | Spill tray | 1 | Any shallow tray under the whole rig | Catch leaks away from electronics | to find |
| 37 | Camera mount | 1 | Printed arm or stand holding the camera 7 cm above the cell | Fixed geometry (needed for mm/px calibration) | print |
| 38 | Perfboard | 2 | [4×6 cm](https://www.robotistan.com/4x6cm-cift-yuzlu-pertinaks-2) 27.17 TL and [5×5 cm](https://www.robotistan.com/5x5cm-cift-yuzlu-pertinaks) 24.08 TL (half-size is sold out) | Final build of resistors, transistor, diodes | to order |
| 39 | Enclosure | 1 | Printed from `hardware/enclosure`, PLA (PETG only if the PLA box passes 45 °C) | Electronics box | print |
| 28 | *Daphnia magna* culture + medium | — | — | Biological sensor | culture in hand (see [issue #3](https://github.com/WulfaW/AquaSentinel/issues/3)) |

## Fallback (only if VIN power + OTG camera fails the board test)

| Item | Qty | Product / spec | Unit TL |
|---|---|---|---|
| USB-C PD power adapter | 1 | [Raspberry Pi 5 27W USB-C Güç Adaptörü](https://www.robotistan.com/raspberry-pi-5-usb-c-guc-adaptoru) | 851.40 |
| USB-C hub with PD input | 1 | Externally powered, USB-C PD input (pass-through), ≥1 USB-A. *Not sold by Robotistan.* Avoid Apple's USB-C Digital AV Multiport Adapter. | — |

Power layout and the reasoning behind it: [docs/architecture.md](../docs/architecture.md#power).

## Review 1 Dec (no parts added or removed)

- Pump: "PWM" removed; it is switched on/off. Diode note: 1N4007 is enough without PWM.
- Main switch: it cuts only the pump/valve branch, as in the wiring table (the row said "all power").
- Seller claims that are **not verified** and get a physical check in [`wiring/README.md`](wiring/README.md#physical-checks-still-open): pump current (5 W ≈ 0.42 A), LR7843 module switching from a 3.3 V pin, KCD4 lamp voltage.
- Still undecided, so not treated as fixed anywhere in the wiring: valve model (#50) and camera (#51).

## Changes from v2 (29 Nov)

- From the independent review: spare MOSFET module, fuse, e-stop, terminal blocks, wire, containers, spill tray, camera mount, perfboard, enclosure (rows 29–39).
- Valve: on hold; Royal Green must answer three questions, otherwise the pump's occlusion is the only closure and the valve is dropped. Camera: tablet now, ESP32-CAM OV5640 + FTDI + 5 V supply as backup.
- The valve goes on the **inlet side**, before the pump: the pump is stopped in ALARM and FAILSAFE, never run against a closed valve.
- Unverified: pump page lists 3/5 mm tubing (marketed brand GROTHEN, check the seller's data), pinch-valve closing force, ESP32-CAM focus at 5–10 cm.

## Changes from v1

- No spares: one pump, two MOSFET modules (pump and valve), one probe.
- Diodes: 1N4007 pack (in stock) instead of 1N5819 (no stock data).
- Buzzer driver (BC337), 1 kΩ and 10 kΩ resistors and a 1000 µF capacitor now come from Robotistan.
- Button: the red 16 mm one is out of stock, the yellow one is the same 16 mm momentary model.
- Power supply: 3 A from another supplier (Robotistan only has 2 A in stock).
- The capacitor is row 19 of [`wiring/README.md`](wiring/README.md)'s connection table. Since 1 Dec the KiCad schematic (v2) and the Turkish guides (03, 09) show 1N4007 and all capacitors.
