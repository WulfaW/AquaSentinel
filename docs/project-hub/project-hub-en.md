# AquaSentinel: Living Sensors for Early Water Warnings

> **Draft for Arduino Project Hub.** Paste section by section into the Project Hub editor.
> `[TODO …]` marks a photo, video or result still to come from the lab. Images are listed in [README.md](README.md).
>
> **Claims re-checked on 20 Dec 2026** against [`docs/yarisma/iddialar.md`](../yarisma/iddialar.md): the software is tested, **nothing is physically verified** — no parts ordered, nothing printed, no actuator or sensor wired. The story describes the design; before publishing, every hardware sentence must be backed by a test or removed.

---

## Project Hub fields

| Field | Content |
|---|---|
| **Title** | AquaSentinel: Living Sensors for Early Water Warnings |
| **Short description** (one line) | Water fleas (*Daphnia magna*) as living toxicity sensors: an Arduino UNO Q watches them swim, looks for persistent changes in their behaviour and is designed to switch off the sample pump by itself. |
| **Cover image** | `[TODO: photo of the finished device: flow cell under the camera, UNO Q with the LED matrix showing OK]` |
| **Category** | Social & Environmental Impact (*Sosyal ve Çevresel Etki*) |
| **Difficulty** | Advanced |
| **Team** | `[TODO: member 1]`, `[TODO: member 2]`, `[TODO: member 3]` |
| **Work attribution** | `[TODO: lab supervisor / anyone who helped]` |

---

## Story

### The problem

Most water quality sensors measure **one substance at a time**: pH, chlorine, nitrate, a specific metal. A pollutant nobody thought of, or a cocktail of substances that are each below their limit, passes straight through. By the time a lab result comes back, the water has already been used.

Living organisms don't have that blind spot. Many toxic substances change how small aquatic animals behave **within minutes**, long before they die. That's why *Daphnia magna*, the water flea, has been a standard test organism in ecotoxicology for decades (OECD Test Guideline 202). Biological early-warning systems built on this idea exist for water utilities, but they are large, expensive and closed.

**Our question:** can a single Arduino board turn this proven biological principle into a small, low-cost, open device that not only *detects* toxic water but also *acts*, by stopping the flow?

### The idea

A few Daphnia live in a thin glass flow cell. Sample water is to be pumped through it in short pulses while a camera watches them from above. The UNO Q measures how fast and how actively they swim, every 10 seconds, and compares that with what is normal for these animals in clean water. When their behaviour changes persistently, it **stops the pump** (and closes an inlet valve, if one is fitted `[TODO: keep the valve only if bought and tested]`), raises a local alarm, and shows it on a live dashboard.

`[TODO: short video clip or GIF: Daphnia swimming in the flow cell, with the tracking overlay]`

### How it works

![How AquaSentinel works](../images/how-it-works-en.png)

`[TODO: a labelled photo of the real setup, to go with the diagram. The diagram shows Telegram and the "device silent" alert: remove them if they are not set up]`

1. **Sense.** A peristaltic pump moves sample water through the flow cell; inside the pump the water only touches its tubing. The pump is meant to run in short pulses, because its full flow is too strong for the animals `[TODO: pulse setting confirmed with live animals]`. A white panel underneath lights the cell from behind: an LED tracing pad, or a second tablet showing a white screen `[TODO: the backlight actually used]`.
2. **Measure.** A camera feeds the UNO Q's Linux side over Wi-Fi: an ESP32-CAM OV5640 module in the build, with a tablet running DroidCam as the stand-in during development `[TODO: confirm once the camera is here and has been tried]`. Computer vision compares each frame with a picture of the empty cell, by brightness or by colour, so an animal that *stops moving* is still counted. It follows each animal from frame to frame, and every 10 s works out the median swimming speed, the share of animals that are active, and where they are.
3. **Decide.** During the first windows in clean water, the detector learns what "normal" looks like. After that it scores every window against that baseline and adds up persistent deviations (a two-sided CUSUM). One slightly odd window does little; a sustained slowdown, or the sudden hyperactivity some toxicants cause first, builds up evidence.
4. **Act.** When the evidence crosses the alarm threshold, the UNO Q's microcontroller stops the pump (and closes the valve, if fitted), sounds a buzzer and shows a warning on its built-in LED matrix. The live dashboard shows it all, in Turkish and English. `[TODO: keep only if the bot is set up and tried: the board also sends a Telegram message with a camera image to the team.]` Once the water is safe again, a person resets the alarm with the button on the device.

### Why the Arduino UNO Q

AquaSentinel uses both halves of the UNO Q for what each does best, and the split is a safety feature, not just a convenience:

| | Linux side (Qualcomm QRB2210) | Microcontroller (STM32U585) |
|---|---|---|
| **Job** | Camera, computer vision, anomaly detection, logging, uploads | Pump, valve, buzzer, reset button, LED matrix, water temperature (probe optional) |
| **Why here** | Needs compute power and a network | Must react in real time, independently of Linux |
| **Talks over** | Bridge (RPC): heartbeat every 2 s, alarm request, state and temperature queries | |

**Fail-safe by design** (these rules are tested in software; tests on the wired device belong under *Testing and results*):
- The microcontroller expects a heartbeat from Linux every 2 s. If none arrives for 6 s (a crash, a freeze, a reboot), it stops the water on its own and blinks **FAIL**.
- It **boots** with the water off and only starts it after Linux is alive *and* a person has pressed reset.
- It never restarts the water by itself, and **it has no reset function that Linux or the network could call**: only the physical button does it.
- An alarm stays latched through a fail-safe: if Linux freezes during an alarm and comes back, the board shows ALARM again. If the microcontroller itself restarts, the Linux app sends the alarm again.
- A signed-in team member can request a reset from the dashboard, but **the dashboard never restarts the water**: nothing on the network can tell whether the water is safe again. The request is logged with who asked and acknowledged by the device, and one the device didn't pick up within 10 minutes expires.
- **No watching, no water.** If the camera delivers no new image for 10 s (or keeps repeating a frozen one), the video stream stays too slow or broken for 30 s, or too few animals are visible for 30 s, the Linux side stops its heartbeat on purpose, and the microcontroller stops the water. When the view is back, it still waits for a human reset.
- 10 kΩ pull-downs on the MOSFET inputs are there to keep the pump and valve off while the microcontroller is still starting up `[TODO: confirm on the built circuit]`.
- `[TODO: keep only if installed and tried on the live database: if the device goes silent (power cut, network down), the cloud database messages the team on Telegram after 5 minutes, and again when data is back.]`

![LED matrix states](../images/led-matrix-states.png)

*The microcontroller shows its state on the UNO Q's own 13 × 8 LED matrix: OK, a blinking warning triangle on alarm, FAIL in fail-safe.*

---

## Building it

![The device as designed](../../hardware/assembly/renders/assembled_iso.png)

*The whole device as designed: sample and waste jars in the spill tray, the pump, the flow cell on its light cabinet, the camera on its column, and the electronics enclosure on the dry side. This is the CAD model — **nothing has been printed or assembled yet**. Dimensioned drawings are in [`hardware/assembly/drawings/`](../../hardware/assembly/drawings/).* `[TODO: replace with a photo of the built device]`

### 1. The flow cell

The cell is a 3D-printed frame closed by two glass microscope slides. The bottom one is glued flat under the frame; the top one is **removable**, is meant to seal against a silicone bead in a groove and is held by a printed clamp with four M3 screws, so the cell can be cleaned. The water layer is 4 mm deep (a 5 mm variant exists), so the animals stay close to the camera's focal plane. Two strips of about 200 µm mesh in slots keep the Daphnia in the 40 × 15 mm viewing chamber, and hose barbs are sized for 3 mm silicone tubing.

![Flow cell sections](../../hardware/flow-cell/preview_v2_d4.png)

- The model is **parametric** (Python, `manifold3d`): change the depth or slide size and regenerate the STL. Every build checks itself: closed solid, open channels, enough plastic around the bores.
- It is designed to print in PLA without bridges. The hose barbs are the riskiest detail, so small test coupons will be printed first `[TODO: material and supports actually used, print result, leak test]`.
- **Materials are to be tested on the animals themselves:** before real measurements, the finished cell soaks in culture water for 48 h, and Daphnia in that water are compared with a control group. `[TODO: result]`

`[TODO: photos: printed frame · gluing the bottom slide · mesh in its slot · clamped cell with tubing]`

### 2. Electronics and wiring

In the design, one 12 V, 3 A supply feeds the board and the actuators through a 3 A fuse (the backlight and the camera have their own supplies): the UNO Q through its VIN pin (always powered), and the pump and valve through a main switch and two LR7843 MOSFET modules (a third is a spare). The switch cuts the pump and valve by hand without cutting power to Linux. Each load has a flyback diode and a 100 nF capacitor, with a 1000 µF capacitor at the modules.

![Wiring schematic](../../hardware/wiring/kicad/aquasentinel.png)

`[TODO: replace the image with the v2 schematic export (fuse, main switch, capacitors)]`

| UNO Q pin | Connected to |
|---|---|
| D2 | DS18B20 water temperature probe (4.7 kΩ pull-up) — **not in the first build**: the part was out of stock and the device runs without it, logging no water temperature `[TODO: fit it and confirm it reads on the UNO Q, if one is bought]` |
| D4 | Reset button |
| D5 | MOSFET → 12 V normally-closed valve, if fitted (+ 1N4007 flyback diode, 10 kΩ pull-down) |
| D6 | MOSFET → 12 V peristaltic pump (+ 1N4007 flyback diode, 10 kΩ pull-down) |
| D7 | NPN transistor (BC337) → 5 V buzzer |
| VIN / GND | 12 V supply, after the fuse |

The electronics go in a **printed enclosure** that stands beside the spill tray, raised on feet:
- cables leave through notches on the side facing the tray, each with a zip-tie strain relief
- floor slots and high wall vents let air through
- a thin window in the lid is meant to show the UNO Q's LED matrix
- it is designed to be splash-resistant, not waterproof

![Enclosure](../../hardware/enclosure/preview.png)

The schematic is a KiCad project; a test checks that it agrees with the pin table, and KiCad's electrical rules check passes.

`[TODO: photo of the finished wiring and enclosure]`

### 3. Software

All code is in the project repository `[TODO: public GitHub link]`.

| Part | What it does |
|---|---|
| **MCU sketch** | State machine (NORMAL / ALARM / FAILSAFE), heartbeat timeout, pump and valve control, non-blocking DS18B20 reading, LED matrix, reset button |
| **Vision** (Python + OpenCV) | Detection against an empty-cell background, frame-to-frame tracking, behaviour metrics per 10 s window |
| **Anomaly detector** | Robust baseline (median and MAD), two-sided CUSUM; the alarm latches until a human resets it |
| **Telemetry** | Uploads every judged window to Supabase from a background thread and buffers in SQLite when offline. Detection and the pump/valve decision don't need the internet. |
| **Dashboard** (Next.js) | Live state, speed with its normal range, activity, evidence score, water temperature (when a probe is fitted), camera image, event log, browser alerts, CSV download, Turkish / English. Team login to request an alarm reset (recorded only). |
| **Telegram** `[TODO: keep only if set up]` | Messages on warning, alarm (with the camera image), fail-safe and back to normal |
| **Lab tools** (laptop) | Replay a recorded video through the same vision and detector code, set the scale by clicking two points on a ruler, generate test videos with a known answer, and analyse long clean-water runs to choose the alarm thresholds |

![Dashboard](../../dashboard/screenshot-demo.jpg)

*The dashboard, here in demo mode with simulated data.* `[TODO: replace with a screenshot of the real device during a test]`

**A public page that can't restart the water.** Anyone, including the jury, can watch the live dashboard without an account. Writing is locked down in the database itself:
- The board can only add data (readings, events, the camera image) through database functions that check its own secret. The database stores only a hash of that secret.
- Visitors can read the device's name and status, measurements, events and the latest camera image; they can't write any of them.
- A reset request is accepted only from a signed-in account on the team list. The database checks that itself; hiding the button is just for clarity.

**How we keep it reliable:** automated checks run on the code:
- 123 Python tests include the vision pipeline against videos with known answers and the detector against synthetic noise. They also run the board app against stand-ins for the camera, the microcontroller, the database and Telegram, including:
  - a reset request from the dashboard, which is recorded but never reaches the microcontroller
  - the camera going blind or freezing, which stops the heartbeat
  - the animals disappearing from view, which stops it too
- 59 database checks cover the security rules above, the reset commands, the offline alert and the clean-up of old data.
- The microcontroller's safety rules are plain C++, so 32 tests (2641 checks) run them on a laptop. They cover booting with the water off, the 6 s timeout, the pump pulses, the latched alarm, never restarting by itself, the `millis()` rollover after 49 days and the button debounce.
- The dashboard is built and the firmware is compiled for the UNO Q.

`[TODO: re-run the three test commands and update these counts just before publishing; last checked 20 Dec 2026]`

---

## Testing and results

### Before the hardware: simulated data

We first validated the software on synthetic videos with a known truth: dark ellipses that swim at a set speed, some animals that never move, the light dimming, and a simulated pollutant that slows the swimmers and stops half of them. **These are simulations, not measurements.**

| Check (simulation) | Result |
|---|---|
| Measured speed vs truth (3.00 mm/s) | 3.00–3.01 mm/s |
| Animals counted, including still ones | within one of the true number in every window |
| Light dimmed | no extra false animals |
| Simulated pollutant arrives at 4:00 (2 min learning, 10 s windows) | **ALARM at 4:31** |

False alarms are the open question. Our synthetic study shows that their rate depends strongly on how much one 10 s window resembles the next. So we quote no false-alarm rate until it is measured on long clean-water recordings of our own animals, and the thresholds will be set from those.

### First runs on the real board

On 28 November the vision app ran on the UNO Q with a tablet as the camera, watching our Daphnia (not in the finished flow cell), with no pump, valve or button connected. It recorded two runs of 448 and 195 windows at 9.2–17.5 processed frames per second (960 × 540). The detector also went to ALARM although no pollutant had been added on purpose. We have not established the cause (the number of visible animals fell; light, stress of the animals and a short learning period are among the candidates), so this is not a detection. It is why a long clean-water baseline comes first.

### With the finished system

`[TODO: fill in from the lab]`

- **Baseline:** `[TODO: X h of clean water, n animals, typical speed ± spread, temperature range, Q10, false alarms]`
- **Pollutant test (dose-response):** `[TODO: substance (e.g. NaCl as a reference toxicant), concentrations, time to alarm at each]`
- **Comparison with OECD 202:** `[TODO: 24/48 h immobilisation in the standard test vs. AquaSentinel's time to alarm; remove if not done]`
- **Fail-safe tests:** `[TODO: unplug Linux / kill the app → pump stops in ≤ 6 s; power loss; leak through the stopped pump; valve closes, if fitted]`
- **Animal welfare:** `[TODO: survival after N days in the flow cell]`

`[TODO: demo video: normal flow → pollutant added → speed drops → ALARM → flow stops → reset with the button]`

---

## Cost

| | |
|---|---|
| Arduino UNO Q | competition kit |
| Parts from Robotistan: pump, camera, MOSFET modules, buzzer, button, fuse, switch, wiring and small parts | one cart ≈ 2,540 TL (prices checked 16 Dec 2026; shipping free above 1,500 TL) `[TODO: amount actually paid]` |
| PLA filament | about 570 g of printed parts, 740 g with waste (estimate), from the team's own spool `[TODO: weight actually used]` |
| From home, school or a local shop | 12 V supply, backlight, sample and waste jars, spill tray, base board, glass slides, tubing, aquarium silicone, mesh `[TODO: anything that had to be bought]` |
| Valve and temperature probe | not ordered: the valve must open at zero pressure and is still being chosen, the DS18B20 was out of stock `[TODO: prices, if bought]` |
| Daphnia | `[TODO: source and price]` |
| **Running costs** | **0 TL** planned: database, dashboard hosting and Telegram have free plans |

`[TODO: total, and a sentence comparing it with the price of commercial biological early-warning systems, with a source]`

## Safety and ethics

- *Daphnia magna* is an invertebrate commonly used in ecotoxicology. `[TODO: how the animals were kept and handled, and the result of the 48 h material test]`
- `[TODO: only if done: pollutant tests used low-hazard reference substances, with the lab supervisor's approval and the lab's waste disposal.]`
- The design keeps 12 V and water apart: the electronics sit in a separate enclosure beside the spill tray, a fuse protects the wiring, and a manual switch cuts the pump and valve. A valve, if fitted, is normally closed.

## Limitations and next steps

- A behaviour change says "something is wrong", not *what* is wrong. A real installation would pair it with a lab analysis after each alarm.
- The microcontroller has **no hardware watchdog** in the current UNO Q sketch environment. The heartbeat catches a frozen Linux side, but not a frozen microcontroller; the manual switch is the backup.
- Without a valve, stopping the water relies on the stopped pump's rollers holding the tube closed `[TODO: measured leak-through]`.
- Swimming speed depends on temperature. The detector can compensate for it (Q10 normalisation to 20 °C, tested in simulation), but the first build has **no temperature probe fitted**, so the water temperature is neither logged nor compensated and the room has to be kept at a steady temperature instead.
- Speeds in mm/s depend on a scale calibration, and animals at different depths appear at slightly different scales.
- Daphnia are delicate and need care (temperature, feeding, replacing animals). A longer-term version would automate the exchange of animals.

## Team

`[TODO: names, universities, roles: biology & lab work / hardware & 3D printing / software]`

---

## Attachments checklist (Project Hub fields)

- **Devices & components:** see [`hardware/bom.md`](../../hardware/bom.md). Use Robotistan links wherever Robotistan sells the part. `[TODO: final quantities and models actually used]`
- **Tools & machines:** 3D printer, soldering iron, multimeter, `[TODO]`
- **Apps & platforms:** Arduino App Lab, Python, OpenCV, Supabase, Next.js, `[TODO: Telegram, if set up]`
- **Code:** link to the GitHub repository (public by then; check that no keys are in the history)
- **Arduino App Lab:** ZIP of the `app/` folder, named `aquasentinel_app_v1.zip`
- **Downloadable files:** schematic (`hardware/wiring/kicad/`: KiCad project + PDF), BOM, flow cell v2 STL files (cell and clamp)
- **Documentation:** demo video, test data
