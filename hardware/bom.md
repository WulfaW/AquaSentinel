# Bill of materials

Status: **v2, ordering**. Robotistan links, prices and stock were checked on **27 Nov 2026** (from the pages' own product data); recheck stock at checkout.

Competition rule: if Robotistan sells the item, the link **must** point to Robotistan. Items Robotistan doesn't sell (or that don't fit our specs) are bought elsewhere and listed with their required spec.

One of each main part, no spares: only cheap consumables (resistors, diodes) come in packs.

## From Robotistan

| # | Item | Qty | Product | Unit TL | Purpose | Status |
|---|---|---|---|---|---|---|
| 1 | Arduino UNO Q | 1 | Competition kit (4 GB, ABX00173) | kit | Main board | received |
| 2 | Peristaltic pump | 1 | [12V Peristaltik Sıvı Pompası, Silikon Tüp, NKP-DC-S10 (Kamoer)](https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g): 12 V, 5 W (≈0.42 A), ≥80 ml/min, 3/5 mm tube | 426.52 | Move sample water through the flow cell; MOSFET #2 (D6), PWM | to order (was out of stock on 8 Nov, check) |
| 3 | MOSFET driver module | 2 | [D4184 Mosfet Kontrol Modülü](https://www.robotistan.com/d4184-mosfet-kontrol-modulu): input 2.5–20 V (3.3 V logic OK), load up to 36 V / 10 A | 51.85 | #1 valve (D5), #2 pump (D6) | to order |
| 4 | Flyback diode | 1 pack of 10 | [1N4007 diyot paketi](https://www.robotistan.com/1n4007-1000v-1a-aksiyel-tipli-diyot-paketi-10-adet): 1000 V, 1 A; 2 used, one across the pump and one across the valve | 0.93 | Absorbs the coil's turn-off spike. The faster 1N5819 Schottky is nicer for the PWM-driven pump, but its page shows no stock | to order |
| 5 | DC barrel jack | 1 | [Klemens çıkışlı DC female jack](https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack): 5.5×2.1 mm, center-positive | 9.88 | 12 V input | to order |
| 6 | Temperature probe | 1 | [Su geçirmez DS18B20](https://www.robotistan.com/su-gecirmez-ds18b20-dijital-isi-sensoru): 3.0–5.5 V, stainless 6×30 mm, 1 m | 69.13 | Water temperature (D2) | to order. OneWire support on the UNO Q is a [known risk](wiring/README.md#design-notes); fallback is a waterproof 10 kΩ NTC probe |
| 7 | Resistor 4.7 kΩ | 1 pack | [1/4W 4.7K direnç paketi](https://www.robotistan.com/14w-4k7-direnc-paketi-10-adet) | 0.25 | DS18B20 pull-up | to order |
| 8 | Active buzzer | 1 | [85dB aktif buzzer (TMB12A05)](https://www.robotistan.com/12mm-aktif-buzzer-devreli-buzzer): 4–8 V, ≤30 mA | 12.35 | Local alarm (driven from 5 V via transistor, D7) | to order |
| 9 | Push button | 1 | [16 mm basmalı buton, sarı](https://www.robotistan.com/16mm-plastik-basmali-buton-sari-modeli): 16 mm mounting diameter, momentary | 11.11 | Manual alarm reset (D4). The red one is out of stock; the enclosure's Ø16.2 mm hole fits this | to order |
| 10 | NPN transistor | 1 | [BC337-40 TO-92](https://www.robotistan.com/bc337-to92) | 4.32 | Buzzer driver | to order |
| 11 | Resistor 1 kΩ | 1 pack | [1/4W 1K direnç paketi](https://www.robotistan.com/14w-1k-direnc-paketi-10-adet) | 0.25 | Transistor base resistor (D7) | to order |
| 12 | Resistor 10 kΩ | 1 pack | [1/4W 10K direnç paketi](https://www.robotistan.com/14w-10k-direnc-paketi-10-adet); 2 used | 0.25 | Pull-downs on D5/D6: valve and pump stay off while the MCU boots | to order |
| 13 | Electrolytic capacitor | 1 | [1000 µF 25 V kondansatör](https://www.robotistan.com/25v-1000uf-kondansator-paketi) | 9.26 | Across the 12 V rail at the MOSFET modules' power input (stripe to GND): smooths the supply dip when the pump starts so the UNO Q doesn't reset. The page may sell a pack | to order |
| 14 | Breadboard | 1 | [Orta boy breadboard, 400 holes](https://www.robotistan.com/orta-boy-breadboard) | 57.71 | Prototyping | to order |
| 15 | Jumper wires | 1 set | [40 pin M-F jumper, 20 cm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-200-mm) | 56.17 | Wiring | to order |
| 16 | PETG filament | 1 kg | [Fibromast 1.75 mm PETG, şeffaf](https://www.robotistan.com/fibromast-3d-175-mm-petg-filament-seffaf) | 743.79 | Flow cell frame, mounts, enclosure (clear lid shows the LED matrix) | skip if the team already has PETG |

**Robotistan subtotal:** ≈ 762 TL (≈ 1,506 TL with the filament).

The voucher is 50 USD (≈ 2,500 TL at the central bank's 6 Nov rate; check its terms). Robotistan does not sell the valve, the camera, the OTG adapter or a 3 A supply (see below), so about 1,000 TL of it has nothing useful to buy here.

## From other suppliers

| # | Item | Qty | Required spec | Purpose | Status |
|---|---|---|---|---|---|
| 17 | Solenoid valve | 1 | 12 V DC, **normally closed**, **direct-acting (0 bar minimum pressure)**, plastic food-grade body, 1/4″ or 6–8 mm barb, < 0.5 A. *Robotistan's two valves (3/4″, 978 TL; 1/2″, listed at 0 TL) are pilot-operated, need ≥3 psi and won't open on gravity flow.* | Shut off water on alarm; MOSFET #1 (D5) | to order |
| 18 | USB camera | 1 | **UVC** USB microscope camera with manual focus, close-up capable, ≥1080p preferred; a Type-C/OTG version plugs straight into the board. Avoid autofocus and wide-angle lenses (a fixed-focus webcam can't focus at the ~5–10 cm the 40 mm chamber needs). *Robotistan's USB cameras are out of stock or ≥ 5,000 TL.* | Imaging the Daphnia | to order |
| 19 | 12 V power supply | 1 | 12 V **3 A**, 5.5×2.1 mm center-positive plug. *Robotistan has no 3 A or larger supply in stock (checked 27 Nov); its 12 V 2 A leaves too little margin for pump + valve + board.* | Board (VIN), pump, valve | to order |
| 20 | USB-C OTG adapter | 1 | USB-C male → USB-A female, USB 2.0 or 3.x; not needed with a Type-C camera | Camera on the board's USB-C port | to order |
| 21 | M3 screws | 8 | 4 × M3 × 6–8 mm (UNO Q on standoffs), 4 × M3 × 10 mm (enclosure lid) | Enclosure | to find (check Robotistan first) |
| 22 | LED tracing pad | 1 | A5, USB-powered, dimmable, even illumination; **on its own USB charger, not on the 12 V rail**, so the backlight doesn't flicker when the pump starts | Bright-field backlight | to order |
| 23 | Silicone tubing | 1–2 m | Food-grade silicone, **3 mm ID × 5 mm OD** (matches the pump) | Fluid lines | to order |
| 24 | Barbed connectors | set | 3 mm barb T/Y and straight connectors; reducers for the valve size | Fluid lines | to order |
| 25 | Aquarium silicone | 1 | 100% silicone, aquarium-safe, **no anti-mould additive**; fully cured before contact with Daphnia | Seal flow cell windows | to order |
| 26 | Mesh | small piece | Nylon or stainless, ~200 µm opening (~70–80 mesh) | Keep Daphnia in the cell | to order |
| 27 | Glass microscope slides | 2+ | — | Flow cell windows | to find |
| 28 | *Daphnia magna* culture + medium | — | — | Biological sensor | culture in hand (see [issue #3](https://github.com/WulfaW/AquaSentinel/issues/3)) |

## Fallback (only if VIN power + OTG camera fails the board test)

| Item | Qty | Product / spec | Unit TL |
|---|---|---|---|
| USB-C PD power adapter | 1 | [Raspberry Pi 5 27W USB-C Güç Adaptörü](https://www.robotistan.com/raspberry-pi-5-usb-c-guc-adaptoru) | 851.40 |
| USB-C hub with PD input | 1 | Externally powered, USB-C PD input (pass-through), ≥1 USB-A. *Not sold by Robotistan.* Avoid Apple's USB-C Digital AV Multiport Adapter. | — |

Power layout and the reasoning behind it: [docs/architecture.md](../docs/architecture.md#power).

## Changes from v1

- No spares: one pump, two MOSFET modules (pump and valve), one probe.
- Diodes: 1N4007 pack (in stock) instead of 1N5819 (no stock data).
- Buzzer driver (BC337), 1 kΩ and 10 kΩ resistors and a 1000 µF capacitor now come from Robotistan.
- Button: the red 16 mm one is out of stock, the yellow one is the same 16 mm momentary model.
- Power supply: 3 A from another supplier (Robotistan only has 2 A in stock).
- The capacitor is row 19 of [`wiring/README.md`](wiring/README.md)'s connection table. The KiCad schematic and the Turkish build guide (`docs/ekip/03-kablolama.md`) still show 1N5819 and no capacitor.
