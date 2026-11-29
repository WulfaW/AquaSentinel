# AquaSentinel: Living Sensors That Close the Tap on Toxic Water

> **Draft for Arduino Project Hub.** Paste section by section into the Project Hub editor.
> `[TODO …]` marks a photo, video or result still to come from the lab. Images are listed in [README.md](README.md).

---

## Project Hub fields

| Field | Content |
|---|---|
| **Title** | AquaSentinel: Living Sensors That Close the Tap on Toxic Water |
| **Short description** (one line) | Water fleas (*Daphnia magna*) as living toxicity sensors: an Arduino UNO Q watches them swim, spots stress in seconds and closes the water valve by itself. |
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

**Our question:** can a single Arduino board turn this proven biological principle into a small, low-cost, open device that not only *detects* toxic water but also *acts*, by shutting off the supply?

### The idea

A few Daphnia live in a thin glass flow cell. Sample water is pumped slowly through it, and a camera watches them from above. The UNO Q measures how fast and how actively they swim, every 10 seconds, and compares that with what is normal for these animals in clean water. When their behaviour changes persistently, it **closes the water valve**, raises a local alarm, and notifies the team.

`[TODO: short video clip or GIF: Daphnia swimming in the flow cell, with the tracking overlay]`

### How it works

![How AquaSentinel works](../images/how-it-works-en.png)

`[TODO: a labelled photo of the real setup, to go with the diagram]`

1. **Sense.** A peristaltic pump moves sample water gently through the flow cell. Water only touches the pump's tubing, and the flow is slow enough not to disturb the animals. A white LED panel underneath turns each Daphnia into a sharp dark silhouette.
2. **Measure.** A USB camera feeds the UNO Q's Linux side. Computer vision finds every animal by how much darker it is than the empty cell (so an animal that *stops moving* is still counted), follows each one from frame to frame, and every 10 s works out the median swimming speed, the share of animals that are active, and where they are in the cell.
3. **Decide.** During the first minutes in clean water, the detector learns what "normal" looks like. After that it scores every window against that baseline and adds up persistent deviations (a two-sided CUSUM). One odd window does nothing; a sustained slowdown, or the sudden hyperactivity some toxicants cause first, builds up evidence quickly.
4. **Act.** When the evidence crosses the alarm threshold, the UNO Q's microcontroller closes a normally-closed solenoid valve, sounds a buzzer, shows a warning on its built-in LED matrix, and the board sends a Telegram message with a camera image to the team. The live dashboard shows it all, in Turkish and English. Once the water is safe again, a team member resets the alarm with the button on the device (a dashboard request is recorded, but never opens the valve).

### Why the Arduino UNO Q

AquaSentinel uses both halves of the UNO Q for what each does best, and the split is a safety feature, not just a convenience:

| | Linux side (Qualcomm QRB2210) | Microcontroller (STM32U585) |
|---|---|---|
| **Job** | Camera, computer vision, anomaly detection, logging, uploads, Telegram | Valve, pump, buzzer, reset button, water temperature, LED matrix |
| **Why here** | Needs compute power and a network | Must react in real time and keep working no matter what |
| **Talks over** | Bridge (RPC): heartbeat every 2 s, alarm request, state and temperature queries | |

**Fail-safe by design:**
- The microcontroller expects a heartbeat from Linux every 2 s. If none arrives for 6 s (three missed in a row: a crash, a freeze, a reboot), it closes the valve on its own and blinks **FAIL**.
- It **boots** with the valve closed and only opens it after Linux is alive *and* a person has pressed reset.
- An alarm can never be cleared by software alone: reopening the water always needs a human.
- That human doesn't have to be in the lab. A signed-in team member can request a reset from the dashboard, but **the dashboard never opens the valve**: nothing on the network can tell whether the water is safe again, so the valve reopens only when someone presses the physical reset button on the device. Every remote request is logged with who asked and acknowledged by the device, and a request the device didn't pick up within 10 minutes expires.
- 10 kΩ pull-downs on the MOSFET inputs keep the valve closed even while the microcontroller is still starting up.
- **No watching, no water.** If the camera delivers no new image for 10 s (or keeps repeating a frozen one), or too few animals are visible for 30 s, the Linux side stops its heartbeat on purpose. The microcontroller then closes the valve, and the team gets a message saying why. When the view is back, the valve still waits for a human reset.
- If the device goes silent (power cut, network down), it can't report that itself. So the cloud database watches for it: after 5 minutes without data it messages the team on Telegram, and again when data is back.

![LED matrix states](../images/led-matrix-states.png)

*The microcontroller shows its state on the UNO Q's own 13 × 8 LED matrix: OK, a blinking warning triangle on alarm, FAIL in fail-safe.*

---

## Building it

### 1. The flow cell

The cell is a 3D-printed PETG frame closed by two standard glass microscope slides: the bottom one glued flat under the frame, the top one in a pocket. The water layer is 4 mm deep, so the animals stay in the camera's focal plane. Two strips of 200 µm mesh in slots keep the Daphnia in the 40 × 15 mm viewing chamber, while hose barbs for 3 mm tubing bring water in low and take it out high, to carry bubbles away.

![Flow cell sections](../../hardware/flow-cell/preview_d4.png)

- The model is **parametric** (Python, `manifold3d`): change the depth or chamber size and regenerate the STL. Every build checks itself: closed solid, open channels, enough plastic around the bores.
- It prints **without supports or bridges**, in about 10 g of PETG.
- **Materials are tested on the animals themselves:** before real measurements, the finished cell soaks in culture water for 48 h, and Daphnia in that water are compared with a control group.

`[TODO: photos: printed frame · gluing the slides · mesh in its slot · finished cell with tubing]`

### 2. Electronics and wiring

One 12 V supply powers everything: the UNO Q through its VIN pin, the pump and the valve through two logic-level D4184 MOSFET modules. The camera plugs straight into the board's USB-C port through an OTG adapter.

![Wiring schematic](../../hardware/wiring/kicad/aquasentinel.png)

| UNO Q pin | Connected to |
|---|---|
| D2 | DS18B20 water temperature probe (4.7 kΩ pull-up) |
| D4 | Reset button |
| D5 | MOSFET → 12 V normally-closed solenoid valve (+ flyback diode, 10 kΩ pull-down) |
| D6 | MOSFET → 12 V peristaltic pump (+ flyback diode, 10 kΩ pull-down) |
| D7 | NPN transistor → 5 V buzzer |
| VIN / GND | 12 V supply |

Everything sits in a **printed enclosure** away from the water:
- the camera's USB-C plugs straight through a cut-out in the wall
- cables enter low on the back, so they hang in drip loops
- vents sit under the lid's skirt
- the UNO Q's LED matrix glows through a 0.6 mm window in the clear lid

![Enclosure](../../hardware/enclosure/preview.png)

The schematic is a KiCad project and passes KiCad's electrical rules check with no errors or warnings.

`[TODO: photo of the finished wiring and enclosure]`

### 3. Software

All code is in the project repository `[TODO: public GitHub link]`.

| Part | What it does |
|---|---|
| **MCU sketch** | State machine (NORMAL / ALARM / FAILSAFE), heartbeat watchdog, valve and pump control, non-blocking DS18B20 reading, LED matrix, reset button |
| **Vision** (Python + OpenCV) | Detection against an empty-cell background, frame-to-frame tracking, behaviour metrics per 10 s window |
| **Anomaly detector** | Robust baseline (median and MAD), two-sided CUSUM; the alarm latches until a human resets it |
| **Telemetry** | Uploads every window to Supabase from a background thread and buffers in SQLite when offline. The board writes only through database functions that check a per-device secret. |
| **Dashboard** (Next.js) | Live state, speed with its normal range, activity, evidence score, temperature, camera image, event log, browser alerts, CSV download, Turkish / English. Team login to request an alarm reset (recorded; the valve opens only with the button on the device). |
| **Telegram** | The board messages the team on warning, on alarm (with the camera image), on fail-safe and when it's back to normal. The database adds a message when the device goes silent and when it's back. |
| **Lab tools** (laptop) | Replay a recorded video through the exact same pipeline, set the scale by clicking two points on a ruler, generate test videos with a known answer, and analyse long clean-water runs to choose the alarm thresholds |

![Dashboard](../../dashboard/screenshot-demo.jpg)

*The dashboard, here in demo mode with simulated data.* `[TODO: replace with a screenshot of the real device during a test]`

**A public page that can't open a valve.** Anyone, including the jury, can watch the live dashboard without an account. Writing is locked down in the database itself:
- The board can only add data through database functions that check its own secret. The database stores only a hash of that secret.
- Visitors can read measurements and events, nothing else.
- A reset request is accepted only from a signed-in account on the team list. The database checks that itself; hiding the button is just for clarity.

**How we kept it reliable:** every change runs automated checks:
- 90 Python tests check the vision pipeline against videos with known answers and the detector against long runs of clean-water noise. They also run the whole board app against stand-ins for the camera, the microcontroller, the database and Telegram, including:
  - a reset request from the dashboard, which is recorded but leaves the valve closed until the button on the device is pressed
  - the camera going blind or freezing, which closes the valve
  - the animals disappearing from view, which closes it too
- 56 database checks cover the security rules above, the reset commands, the offline alert and the nightly clean-up of old data.
- The microcontroller's safety rules are plain C++, so 26 tests run them on a laptop. They cover booting closed, the 6 s watchdog, no pump against a closed valve, the pump pulses, the latched alarm, reset only while Linux is alive, never reopening by itself, the `millis()` rollover after 49 days and the button debounce. We checked the core rules by deliberately breaking each one and watching its test fail.
- The dashboard is built.
- The firmware is compiled for the UNO Q.

---

## Testing and results

### Before the hardware: simulated data

We first validated the software on synthetic videos with a known truth: dark ellipses that swim at a set speed, some animals that never move, the light dimming, and a simulated pollutant that slows the swimmers and stops half of them.

| Check | Result |
|---|---|
| Measured speed vs truth (3.00 mm/s) | 3.00–3.01 mm/s |
| Animals detected, including still ones and after the light dims | all of them, in every window |
| Simulated pollutant arrives at 4:00 | **ALARM at 4:31**, after a ~25% slowdown |
| Clean-water noise, five independent 24 h runs | no false alarms |

We also built a **baseline report** tool. It replays the detector on a long clean-water recording and suggests thresholds. On a simulated 48 h run with a daily temperature swing, it showed that our first thresholds would raise about 3 false alarms a day, and that thresholds based on the measured noise give none while still catching a 30% slowdown within about a minute. **The final thresholds will come from our own baseline recordings.**

![Baseline report (simulated)](../images/baseline-demo.png)

### With the real system

`[TODO: fill in from the lab]`

- **Baseline:** `[TODO: X h of clean water, n animals, typical speed ± spread, temperature range, Q10, false alarms]`
- **Pollutant test (dose-response):** `[TODO: substance (e.g. NaCl as a reference toxicant), concentrations, time to alarm at each]`
- **Comparison with OECD 202:** `[TODO: 24/48 h immobilisation in the standard test vs. AquaSentinel's time to alarm]`
- **Fail-safe tests:** `[TODO: unplug Linux / kill the app → valve closes in ≤ 6 s; power loss → valve closed]`
- **Animal welfare:** `[TODO: survival after N days in the flow cell]`

`[TODO: demo video: normal flow → pollutant added → speed drops → ALARM → valve closes → Telegram message → reset]`

---

## Cost

| | |
|---|---|
| Arduino UNO Q | competition kit |
| Parts from Robotistan (pump, MOSFET modules, temperature probe, buzzer, button, wiring) | ≈ 904 TL, prices from 19 Oct 2026 |
| PETG filament, 1 kg (flow cell and enclosure use about 200 g) | ≈ 727 TL, or the team's own stock |
| Camera, valve, 12 V supply, LED pad, tubing and small parts from other suppliers | `[TODO: actual prices paid]` |
| Glass slides, mesh, Daphnia | lab stock |
| **Running costs** | **0 TL**: database, dashboard hosting and Telegram all run on free plans |

`[TODO: total, and a sentence comparing it with the price of commercial biological early-warning systems, with a source]`

## Safety and ethics

- *Daphnia magna* is an invertebrate commonly used in ecotoxicology. We kept the animals in culture conditions, used gentle flow, and tested every material that touches the water for toxicity first.
- Pollutant tests use low-hazard reference substances, with the lab supervisor's approval and the lab's waste disposal.
- 12 V and water are kept apart: the electronics sit in a separate enclosure, wires have drip loops, and the valve is normally closed so that losing power means water off.

## Limitations and next steps

- A behaviour change says "something is wrong", not *what* is wrong. A real installation would pair it with a lab analysis after each alarm.
- Swimming speed depends on temperature. The detector can compensate for it (Q10 normalisation to 20 °C). It's switched on once our baseline run has measured the animals' real Q10; in simulation it halves the alarm threshold needed and catches a 30% slowdown in 30 s instead of 55 s.
- Daphnia need care (feeding, replacing animals). A longer-term version would automate the exchange of animals.

## Team

`[TODO: names, universities, roles: biology & lab work / hardware & 3D printing / software]`

---

## Attachments checklist (Project Hub fields)

- **Devices & components:** see [`hardware/bom.md`](../../hardware/bom.md). Use Robotistan links wherever Robotistan sells the part. `[TODO: final quantities and models actually used]`
- **Tools & machines:** 3D printer, soldering iron, multimeter, `[TODO]`
- **Apps & platforms:** Arduino App Lab, Python, OpenCV, Supabase, Next.js, Telegram
- **Code:** link to the GitHub repository (public by then; check that no keys are in the history)
- **Arduino App Lab:** ZIP of the `app/` folder, named `aquasentinel_app_v1.zip`
- **Downloadable files:** schematic (`hardware/wiring/kicad/`: KiCad project + PDF), BOM, flow cell STL files
- **Documentation:** demo video, test data
