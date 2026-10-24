# Bill of materials

Status: **v1, ordering**. Robotistan links and prices were checked on **19 Oct 2026**; recheck stock at checkout.

Competition rule: if Robotistan sells the item, the link **must** point to Robotistan. Items Robotistan doesn't sell (or that don't fit our specs) are bought elsewhere and listed with their required spec.

## From Robotistan

| # | Item | Qty | Product | Unit TL | Purpose | Status |
|---|---|---|---|---|---|---|
| 1 | Arduino UNO Q | 1 | Competition kit (2 GB or 4 GB) | kit | Main board | awaiting delivery |
| 2 | Peristaltic pump | 1 | [12V Peristaltik Sıvı Pompası, Silikon Tüp, NKP-DC-S10 (Kamoer)](https://www.robotistan.com/12v-peristaltik-sivi-pompasi-silikon-tup-nkp-dc-s10g): 12 V, 5 W (≈0.42 A), ≥80 ml/min, 3/5 mm tube | 551.04 | Move sample water through the flow cell | to order |
| 3 | MOSFET driver module | 3 | [D4184 Mosfet Kontrol Modülü](https://www.robotistan.com/d4184-mosfet-kontrol-modulu): input 2.5–20 V (3.3 V logic OK), load up to 36 V / 10 A | 48.89 | Pump, valve, +1 spare | to order |
| 4 | Flyback diode | 3 | [1N5819 Schottky](https://www.robotistan.com/1n5819-diyot) | 2.96 | Across pump and valve (modules don't state one) | to order |
| 5 | DC barrel jack | 1 | [Klemens çıkışlı DC female jack](https://www.robotistan.com/klemens-cikisli-dc-female-barrel-jack-dc-female-barrel-to-wire-jack): 5.5×2.1 mm, center-positive | 9.66 | 12 V input | to order |
| 6 | Temperature probe | 1 | [Su geçirmez DS18B20](https://www.robotistan.com/su-gecirmez-ds18b20-dijital-isi-sensoru): 3.0–5.5 V, stainless 6×30 mm, 1 m | 76.65 | Water temperature | **out of stock 19 Oct**: buy elsewhere if it doesn't return. OneWire support on the UNO Q is a [known risk](wiring/README.md#design-notes); fallback is a waterproof 10 kΩ NTC probe |
| 7 | Resistor 4.7 kΩ | 1 pack | [1/4W 4.7K direnç paketi](https://www.robotistan.com/14w-4k7-direnc-paketi-10-adet) | 0.24 | DS18B20 pull-up | to order |
| 8 | Active buzzer | 1 | [12 mm aktif buzzer (TMB12A05)](https://www.robotistan.com/12mm-aktif-buzzer-devreli-buzzer): 4–8 V, ≤30 mA | 12.07 | Local alarm (driven from 5 V via transistor) | to order |
| 9 | Push button | 1 | [16 mm basmalı buton, kırmızı](https://www.robotistan.com/16mm-plastik-basmali-buton-kirmizi-modeli): momentary | 10.86 | Manual alarm reset | to order |
| 10 | Breadboard | 1 | [Orta boy breadboard, 400 holes](https://www.robotistan.com/orta-boy-breadboard) | 36.09 | Prototyping | to order |
| 11 | Jumper wires | 1 set | [40 pin M-F jumper, 20 cm](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-m-f-jumper-kablo-200-mm) | 51.91 | Wiring | to order |
| 12 | PETG filament | 1 kg | [Fibromast 1.75 mm PETG, şeffaf](https://www.robotistan.com/fibromast-3d-175-mm-petg-filament-seffaf) | 727.27 | Flow cell frame, mounts, enclosure | skip if the team already has PETG |

**Robotistan subtotal:** ≈ 1,631 TL (≈ 904 TL without filament).

## From other suppliers

| # | Item | Qty | Required spec | Purpose | Status |
|---|---|---|---|---|---|
| 13 | USB camera | 1 | **Ask the lab first** for a USB microscope camera. Otherwise a **UVC** USB microscope camera with manual focus, close-up capable, ≥720p. Avoid autofocus and wide-angle lenses. | Imaging the Daphnia | ask lab |
| 14 | Solenoid valve | 1 | 12 V DC, **normally closed**, **direct-acting (0 bar minimum pressure)**, plastic food-grade body, 1/4″ or 6–8 mm barb, < 0.5 A. *Robotistan's valves are pilot-operated, need ≥3 psi and won't open on gravity flow.* | Shut off water on alarm | to order |
| 15 | 12 V power supply | 1 | 12 V **3 A**, 5.5×2.1 mm center-positive plug. *Robotistan's 12 V 2 A adapters are out of stock.* | Board (VIN), pump, valve | to order |
| 16 | USB-C OTG adapter | 1 | USB-C male → USB-A female, USB 2.0 or 3.x | Camera on the board's USB-C port | to order |
| 17 | NPN transistor + 1 kΩ | 1 | BC337 or 2N2222 (TO-92) | Buzzer driver | to find (check Robotistan first) |
| 17b | 10 kΩ resistor | 2 | 1/4 W | Pull-downs on D5/D6: valve and pump stay off while the MCU boots | to find (check Robotistan first) |
| 17c | M3 screws | 8 | 4 × M3 × 6–8 mm (UNO Q on standoffs), 4 × M3 × 10 mm (enclosure lid) | Enclosure | to find (check Robotistan first) |
| 18 | LED tracing pad | 1 | A5, USB-powered, dimmable, even illumination | Bright-field backlight | to order |
| 19 | Silicone tubing | 1–2 m | Food-grade silicone, **3 mm ID × 5 mm OD** (matches the pump) | Fluid lines | to order |
| 20 | Barbed connectors | set | 3 mm barb T/Y and straight connectors; reducers for the valve size | Fluid lines | to order |
| 21 | Aquarium silicone | 1 | 100% silicone, aquarium-safe, **no anti-mould additive**; fully cured before contact with Daphnia | Seal flow cell windows | to order |
| 22 | Mesh | small piece | Nylon or stainless, ~200 µm opening (~70–80 mesh) | Keep Daphnia in the cell | to order |
| 23 | Glass microscope slides | 2+ | — | Flow cell windows | lab stock |
| 24 | *Daphnia magna* culture + medium | — | — | Biological sensor | see [issue #3](https://github.com/WulfaW/AquaSentinel/issues/3) |

## Fallback (only if VIN power + OTG camera fails the board test)

| Item | Qty | Product / spec | Unit TL |
|---|---|---|---|
| USB-C PD power adapter | 1 | [Raspberry Pi 5 27W USB-C Güç Adaptörü](https://www.robotistan.com/raspberry-pi-5-usb-c-guc-adaptoru) | 842.55 |
| USB-C hub with PD input | 1 | Externally powered, USB-C PD input (pass-through), ≥1 USB-A. *Not sold by Robotistan.* Avoid Apple's USB-C Digital AV Multiport Adapter. | — |

Power layout and the reasoning behind it: [docs/architecture.md](../docs/architecture.md#power).
