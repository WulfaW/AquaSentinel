# Competition checklist

Maps the official scoring (from the participant guide) to the things we have to deliver. Final score = jury (80) + Project Hub engagement (20). Prep files (verified vs unverified claims, test checklist, jury Q&A, schedule): [`yarisma/`](yarisma/).

## Jury: 80 points

| Criterion | Pts | What earns it | Deliverables |
|---|---|---|---|
| Write-up and documentation | 15 | Clear story from problem to results, with photos and video | Project Hub page: problem → idea → working principle → build steps → wiring → software logic → tests → results |
| Originality and creativity | 15 | A new approach to a known problem | Low-cost, open, edge-computed *Daphnia* biomonitor with autonomous physical response |
| Working prototype | 20 | Hardware and software working together reliably | Demo video of the full sequence; test data from baseline and pollutant runs |
| UNO Q usage | 10 | Clear role for the board, not just "it's included" | Linux: vision + cloud. MCU: real-time control + fail-safe. Bridge between them. LED matrix status. Explain this split explicitly. |
| Code and circuit diagram | 15 | Complete, tidy, understandable | This repo (linked); App Lab ZIP; schematic (KiCad or Fritzing, PDF + source) |
| Bill of materials | 5 | Accurate and matches what was really used | [hardware/bom.md](../hardware/bom.md); **Robotistan links for anything they sell** |

## Project Hub engagement: 20 points

| Metric | Pts | Rule |
|---|---|---|
| Respect (likes) | 10 | Ranked against all entries: top 10% → 10, next 15% → 8, next 25% → 6, next 25% → 4, last 25% → 2 |
| Views | 7 | Ranked the same way: 7 / 6 / 5 / 3 / 1 |
| Comments | 3 | Valid comments: 1–5 → 1, 6–10 → 2, 11+ → 3. Team members' own comments and spam don't count. |

Publish by **17 Jan 2027** (team report, official announcement pending verification) and share widely. Comments must be genuine questions or feedback.

## Project Hub upload checklist

- [ ] Title, cover image, short description, category
- [ ] Team members added; outside help credited under *Work attribution*
- [ ] *Devices & Components*: every part, exact model names, **Arduino UNO Q included**, Robotistan links
- [ ] Tools/machines (3D printer, soldering iron) and software (App Lab, Python, OpenCV, Supabase, Next.js)
- [ ] Story: problem → solution → working principle → build → wiring → software → tests → results
- [ ] *Code*: link to this repo (public by then) — **check no keys or secrets are in the history**
- [ ] *Arduino App Lab*: app ZIP named with project name and version
- [ ] *Downloadable files*: schematic, BOM, STL/STEP files
- [ ] *Documentation*: demo video, test data
- [ ] Preview, save, publish; keep the public link

## maker.robotistan.com submission (one email)

- [ ] Subject: `Arduino UNO Q Yarışması – [Takım Adı] Takımı – AquaSentinel Projesi`
- [ ] Project info **in Turkish**, identical to Project Hub: name, team, members, short description, category, components, hardware/tools, software/platforms
- [ ] Detailed description (email body or Word/PDF)
- [ ] One ZIP: `takimadi_proje_dosyalari.zip` containing `takimadi_kapak.jpg`, `takimadi_proje.jpg`, `takimadi_devre_semasi.jpg`, `takimadi_video.mp4`, `takimadi_blog.docx`, `takimadi_kod.zip`, `takimadi_app_lab.zip`, `takimadi_bom.xlsx`, `takimadi_3d_model.stl`
- [ ] File names: team-name prefix, lowercase, no Turkish characters, underscores instead of spaces
- [ ] Project Hub link at the end: `Arduino Project Hub Proje Linki: ...`

## Rules to remember

- Teams that don't finish must **return the kit**.
- Never publish API keys, passwords or tokens (Supabase keys go in `.env`, which is git-ignored).
- Don't list parts that weren't actually used.
