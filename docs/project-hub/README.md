# Project Hub write-up (drafts)

Drafts of the competition write-up, filled in with everything already built. The rest is marked `[TODO …]` (EN) or `[YAPILACAK …]` (TR) for photos, videos and lab results.

| File | For |
|---|---|
| [`project-hub-en.md`](project-hub-en.md) | **Arduino Project Hub** story (English), plus the Project Hub fields and attachments checklist |
| [`maker-robotistan-tr.md`](maker-robotistan-tr.md) | **maker.robotistan.com**: the e-mail per the guide's template, the detailed Turkish description in the required order, and the ZIP file list |

Both texts tell the same story. **When you change one, change the other**: the guide requires the Robotistan submission to match Project Hub.

## Why this matters

Documentation is the biggest part of the score that doesn't depend on the hardware working:

| Jury criterion | Points | Covered by |
|---|---|---|
| Write-up and documentation | 15 | The story, from problem to results |
| UNO Q usage | 10 | "Why the Arduino UNO Q" table and fail-safe section |
| Code and circuit diagram | 15 | Repository link, schematic, pin table |
| Bill of materials | 5 | `hardware/bom.md` → Project Hub components |

## What the texts may claim

Every claim must match a line in [`../yarisma/iddialar.md`](../yarisma/iddialar.md). The flow cell is **v2** (3D-printed frame, glass slides, removable top slide with clamp); the old acrylic render (`hardware/flow-cell/renders/akis_hucresi_parcalar.png`) shows a design that is not being built, so don't publish it. The ESP32-CAM is the primary camera. Telegram alerts reach the group. Verify the separate "device silent" alert before including it. D5 is reserved. The pump is unwired and flow after shutdown has not been tested. Check diagrams against the actual build.

## Images

Already in the repo:

| Image | File | Used for |
|---|---|---|
| System diagram, EN / TR | `docs/images/how-it-works-en.png`, `how-it-works-tr.png` (from `docs/images/how_it_works.py`) | How it works |
| Flow cell sections | `hardware/flow-cell/preview_v2_d4.png` | Building: flow cell |
| Wiring schematic (KiCad) | `hardware/wiring/kicad/aquasentinel.png`, PDF next to it | Building: electronics |
| LED matrix states | `docs/images/led-matrix-states.png` | Why the UNO Q |
| Dashboard EN / TR | `dashboard/screenshot-demo.jpg`, `dashboard/screenshot-demo-tr.jpg` | Software |
| Annotated camera image | `dashboard/public/demo-snapshot.jpg` | Software / how it works |
| Enclosure | `hardware/enclosure/preview.png` | Building: electronics |

Still needed from the lab (`[TODO]` in the drafts):

- [ ] Cover: the current build with the LED matrix as it appeared during the demo
- [ ] Tracking overlay from a live run, if available. Otherwise show the dry fit and the safety demo, explicitly labelled as animal-free.
- [ ] Building the flow cell: printed frame, gluing, mesh, finished cell with tubing
- [ ] Finished wiring and enclosure
- [ ] Dashboard screenshot from the real device during a test
- [ ] Demo video: show the actual response. If no live animals are available, say so and film the safety demo (FAILSAFE, buzzer, Telegram). [Shot list, Turkish narration and English subtitles](../ekip/05-demo-videosu.md)
- [ ] Wiring schematic re-exported as v2 (`python hardware/wiring/kicad/generate.py --export`, needs KiCad)
- [ ] Team photo
- [ ] Report only completed runs. State explicitly if baseline and pollutant tests were skipped.

## Building the submission files

One command builds every file both platforms ask for, named as the participant guide (step 9) requires:

```bash
python scripts/build_submission.py --team "Takım Adı" --members "Ad Soyad, Ad Soyad, Ad Soyad" --media PATH --hub-url https://projecthub.arduino.cc/...
```

- **`--media`**: a folder with `kapak.*` (cover), `proje.*` (finished device), `video.*`, and any other photos. The other photos become `_foto_01.jpg`, `_foto_02.jpg`, … in name order.
- **`dist/<takim>_proje_dosyalari.zip`** is for the Robotistan e-mail:
  - generated from the repo: the BOM as a Turkish spreadsheet, `_blog.docx` from the Turkish write-up with its images, the code ZIP (the last commit), the App Lab ZIP, the schematic as PDF and JPG, and the STL models
  - copied from `--media`: the photos and video
  - every file name gets the team prefix, lowercase, with no Turkish characters or spaces
- **`dist/projecthub/`** holds the App Lab ZIP and the downloadable files for Project Hub, versioned (`aquasentinel_app_v1.zip`, …).
- **`dist/eposta.txt`** is the e-mail subject and text with the team's details filled in.
- **`dist/EKSIKLER.txt`** lists the media files that are still missing and every `[YAPILACAK]` left in the write-up.

It refuses to ship a ZIP that contains `config.json`, `.env`, device keys or the upload buffer. Over 25 MB, share the ZIP as a Drive link instead of an attachment.

## Checklist before publishing

- [ ] Team name, members and roles filled in, in both files
- [ ] Every `[TODO]` / `[YAPILACAK]` replaced or removed
- [ ] Cost table: the prices actually paid, the total, and a sourced comparison with commercial early-warning systems
- [ ] Test numbers (Python tests, database checks) still match CI
- [ ] Every hardware sentence is backed by a physical test in `iddialar.md`, or removed; text, images and BOM match what was built
- [ ] Repo public, link added. `scripts/check-secrets.sh` (also run by CI on every PR) must report no keys or secrets in the history
- [ ] `scripts/build_submission.py` run with the final team name, media and Project Hub link; `dist/EKSIKLER.txt` lists no missing file and no placeholder
- [ ] App Lab ZIP, schematic (`hardware/wiring/kicad/`: KiCad project + PDF), BOM, STL attached
- [ ] Robotistan links in the components list wherever Robotistan sells the part
- [ ] Published by **17 Jan 2027** (team report, check the official announcement): engagement points (Respect, views, comments) are ranked against other teams
