# Rice Map Handoff

Last updated: 2026-10-22 by Claude Code

## Log

- 2026-12-23 (Claude): Fertilizer prices had been frozen since 8 Dec because Firecrawl shut down its v1 API
  (HTTP 410). `fetch_fertilizer_prices.py` now calls `/v2/scrape` with `maxAge: 0` (v2 otherwise serves pages
  cached up to 2 days). Both parsers were checked against the live source pages with a mocked Firecrawl response;
  v2 with the real key is untested until the workflow runs. Not fixed: `parse_date()` hardcodes the year
  2569/2026, so co-op dates will be wrong from 1 Jan 2027.

- 2026-12-12 (Claude): The EVI data-source note showed `_meta.month` ("2026-09", the first month of a
  30 Sep–31 Oct window). It now uses `eviPeriodLabel()` like the other EVI labels, and the highlighted
  calendar row uses the window's middle month. Inline scripts parse; no browser check this session.

- 2026-12-12 (Claude, follow-up): Same class as the miller case in 4 more places: files re-committed every run
  even when the source is frozen (TREA FOB via `usd_thb`, dam via `fetched_at`, ThaiWater water level and rain
  stations via fetch-time `updated_at`, SMAP soil moisture and MOD13Q1 EVI via `updated` = run day). The freshness
  monitor now has a second layer, `SOURCE_DATE_CHECKS`, reading each file's real data date (the miller check moved
  into it). Limits: FOB 16d, dam 4d, median station `dt` 1d, soil `period_end` 16d, EVI 75d. `--selftest` added
  (not run in CI). Already guarded, left alone: FIRMS, storms, GSMaP, Mekong, fertilizer, OAE.

- 2026-12-12 (Claude): The miller half of `prices-live.json` could freeze unnoticed: `fetch_miller_prices.py`
  returned exit 0 when a PDF was found but could not be parsed, and the freshness monitor reads only the
  file's commit age, which the owner's daily OAE push keeps fresh. Now the empty-extract, too-few-provinces and
  out-of-range paths `exit 1`; no-new-PDF and already-stored stay exit 0. `check_data_freshness.py` also
  reads `provincial_prices.updated_at` (`JSON_FIELD_MAX_AGE_DAYS`, 10 days for long holidays). Tested with
  stubbed PDFs and a faked old date. Known, unchanged: Bueng Kan has no district outline. No browser check
  this session (scripts only).

- 2026-12-04 (Claude, repo-wide ponytail audit): All 10 proposed cuts are done and pushed, in two commits.
  `1272fd64`: removed the Firecrawl fallback for OAE prices (fertilizer prices still need
  `FIRECRAWL_API_KEY`), `check_syntax.js`, `--strict`, unused `riceutils.py` options, unused CSS and the zoom
  wrappers. `7f63a88a`: `rice-data.js` is gone and `rice-data.csv` is the only copy; `estimate_2569.py`
  replaces the two old estimate scripts; no hardcoded FOB price. The old and new pipelines give the same
  770 rows, and all 19 layer buttons work without console errors.
  `7f63a88a` came from a second Claude session that the owner forked from this one (confirmed in its
  transcript and the git reflog). Both sessions share this worktree, so run `git status` and `git log`
  before editing.
  The no-retry OAE script works: the 4 Dec 14:13 run ended with "✅ push แล้ว" (`8dd7d77a`). When reading
  `%LOCALAPPDATA%/rice-map-oae.log`, "ไม่มีอะไรเปลี่ยน" means the fetch failed (a successful run always
  changes `updated_at`). Price lines no longer show `[direct]`.
  **Next:** test the PWA install and the share button on a real phone; hotspots use NOAA-20 until
  Suomi-NPP returns (switches back by itself); in mid/late December, compare the 3-day and 4-day hotspot
  persistence filters again.

- 2026-12-04 (Claude): Trimmed three things from the 27 Nov work. `local-oae-refresh.sh` pushes once, with no
  retry loop: a rejected push is simply redone by the next daily run. `sw.js` no longer deletes old caches
  (one cache name, overwritten network-first), so `rice-map-v1` never needs a bump. `applyHash` matches the
  province name in one pass. Also: GSMaP resumed (data to 1 Dec), and the OAE task pushed with the new
  script on 1 and 3 Dec.

- 2026-11-27 (Claude): Bug check plus small features. All of it is pushed (`c051b37`..`58b35ce`).
  (1) `local-oae-refresh.sh` no longer uses `push-verified.sh`. That script resolves `data/*.json`
  conflicts as "ours", and `prices-live.json` also carries the miller cron's prices, so a conflict would
  have overwritten fresh miller prices with old ones. It now does a plain push, and on rejection starts
  over from the latest `origin/main` and re-fetches OAE (up to 5 tries). The 16 Nov entry below is
  out of date on this point. The first run with the new script is the 28 Nov 12:00 task: check
  `rice-map-oae.log` for "✅ push แล้ว".
  (2) OAE now keeps 56 weeks of `history` (`HISTORY_WEEKS`; 49 did not always reach the same week last
  year). The farm-gate card draws a sparkline and a YoY ▲▼% from it.
  (3) Share button on the province card (`shareView`: Web Share, then clipboard, then a message; no
  `prompt()`, which the embedded browser lacks). `#sel=` now also accepts the Thai province name.
  (4) PWA: `manifest.webmanifest`, `sw.js` (network-first, cache `rice-map-v1`; bump it when SHELL
  changes) and `icons/`, also linked from `farmer.html`. Not yet tested on a real phone.
  (5) Map colours: on alerts and hotspots, value 0 ("normal" / no hotspots) is now uncoloured
  (`isNeutral`). `scaleT` clamps to 0..1, which fixes black NaN insets, and the insets use the main
  map's min/max.
  (6) GSMaP (`JAXA/GPM_L3/GSMaP/v8/operational`) stopped publishing at 2026-11-18 05 UTC, yet
  `rain-gsmap.json` was rewritten every run with the same old week, so the freshness monitor saw it
  as fresh. Now `fetch_rain_gsmap.py` skips the write when the source is more than 2 days behind
  (`source_stalled`), so the monitor turns red after 3 days. `fetch_agri_warnings.py` drops GSMaP
  older than 3 days (`gsmap_stale`), which removes stale-rain warnings for Chumphon, Phuket and
  Ayutthaya. Both resume by themselves when JAXA does.
  Checked, no change needed: the Suphan Buri flood is real (Song Phi Nong stations at 102–106 % of
  bank, falling), and Bangkok is "watch" because of tide season. The red near Bangkok on the map is
  Nakhon Pathom and Samut Prakan.

- 2026-11-16 (Claude): OAE weekly prices (`fetch_oae_prices.py`) failed daily 2–16 Nov: Cloudflare in front
  of `agriapi.nabc.go.th` now blocks Firecrawl and Jina as well as the GitHub runner; only a Thai IP gets
  through. The owner chose to fetch from their own PC: `scripts/local-oae-refresh.sh` runs daily from the
  Windows Task Scheduler job "RiceMap OAE refresh" in a private clone (`%LOCALAPPDATA%
ice-map-oae`, log
  next to it as `rice-map-oae.log`) and pushes with `push-verified.sh` — the owner gave standing approval for
  this one data push. The GitHub workflow is now a weekly watchdog: green while `_meta.updated_at` is within
  10 days, red once the PC stops refreshing. The freshness monitor cannot see this file's OAE half (miller
  crons commit `prices-live.json` daily) — the watchdog covers it. Dam cron moved to 03/06/09 UTC on 12 Nov
  after GitHub's 6–10 h delays pushed runs past Bangkok midnight; 14–15 Nov all three runs committed.

- 2026-11-06 (Claude): NASA's Suomi-NPP 7-day file froze at 2026-11-02 05 UTC (still frozen on 6 Nov), so
  the hotspots cron failed 3–4 Nov. `fetch_firms_hotspots.py` now tries `SOURCES` in order (SNPP, then
  NOAA-20, same VIIRS 375 m CSV) via `first_good()`; the used one is in `_meta.satellite`/`_meta.source`
  and the map note reads `_meta.source` (`2110234`). Cron since then is green on NOAA-20. It switches back
  by itself when SNPP resumes — no action needed, but expect a small count shift (different overpass time).
  Persistence filter re-checked on NOAA-20 (28 Oct–3 Nov): ≥4 days would only add back 7 Saraburi points,
  54 % at night (kilns) → keep `PERSIST_MIN_DAYS = 3`; re-check mid/late December at peak burning.
  Also: dropped the 16 redundant `window.X = X` exports in index.html (top-level functions are already
  global; every button click-tested) and the district toggle now updates `aria-expanded`.

- 2026-10-27 (Claude): stale-check found the corner badge using `S.year >= "2568"` (said "ประมาณการ 2568"
  on OAE data) and biomass/households/straw falling back to the rice map title — fixed (`2ee4e85`). Then added
  the hotspots "all points ↔ rice fields only" toggle (`S.hotspotRice`, not in the URL hash; `hotspotsValueOf`
  returns `crops.rice` when on, only if `_meta.landuse` exists) and moved actions/cache to v6 (Node 24).

- 2026-10-22 (Claude): Pushed the 21 Oct cleanup (`e0570d3`); push-verified.sh stopped on a
  modify/delete conflict (cron had just rewritten `alert-scoreboard.json`, our commit deletes it — the
  script's auto-resolve only handles content conflicts), resolved by hand with `git rm`. Not worth a
  script change: nothing writes that file once the new update-rain.yml is live. Then: (1)
  `fetch_disease_risk.py` no longer zero-fills provinces it could not fetch (0 reads as "no risk" on
  the card); they are omitted and listed in `_meta.missing`, and more than half missing exits 1
  without writing — verified by injecting a failed batch / total outage / an empty province.
  (2) ranking-list bar moved to a full-width second row (CSS only); as a 4th grid column it got
  0–40 px in the ~230–280 px right panel.

- 2026-10-21 (Claude): Ran /ponytail-audit, then the owner said "handle all". Done in 3 commits:
  `c9953f0` scripts — `riceutils.http()` (requests Session + urllib3 Retry on 429/5xx/timeout,
  waits 0/30/60/120/240 s) and `open_meteo(url, points, **params)` replace 6 hand-rolled Open-Meteo
  retry loops (4 different policies) and 2 ThaiWater ones; `num2`/`loc` moved to riceutils; deleted
  `score_alerts.py` + `alert-scoreboard.json`; 16 unused imports. Every changed fetcher was run live
  and its output schema compared with the committed file. `a568eac` UI — **two real bugs found while
  checking "dead" code**: (1) `1da884c` (19 Aug, NDVI cleanup) deleted the whole if/else that
  rendered the province ranking list, so the right panel showed a "Top 10" title over an empty list
  on every layer for 2 months — restored; (2) `selectProvince` on riceEvi waited for
  `window.NDVI_DISTRICT`, which nothing sets since `c55c1d8`, so `loadDistrictData().then(selectProvince)`
  recursed forever and froze the page on `#layer=riceEvi&sel=…` — fixed. Lesson: a CSS class or
  table with no reader may be orphaned by a bad deletion, not dead; check `git log -S` first.
  Plus `rainBars()`, tooltip helpers, and dead code. Third commit — per-layer captions (badge, title,
  desc, ranking sub-line, default tab, spark caption, year pill) moved into each layer's config entry;
  131 `S.layer ===` branches → 52. Verified by snapshotting 58 states (21 layers × rice × 2 years:
  every caption, tooltip, ranking list and detail card) before/after and diffing in the browser —
  only the intended fixes differ: biomass badge read "OAE ข้อมูลปี biomass", and the rain/water
  station layers never set their ranking title/sub-line so they kept the previous layer's text.

- 2026-10-20 (Claude): Land-use cache key is no longer manual. `build_landuse_grid.py --fingerprint` reads
  only each LDD zip's central directory (HTTP Range, ~4 s for 77) and hashes every province's map year plus
  `CLASSES`/`RES`; the workflow keys the cache on that, so a new LDD map or a classification change rebuilds
  on its own. restore-keys falls back to the previous grid; cache restore/save are split so a failed build
  never stores an old grid under a new key. LDD down → key `unknown`, old grid is used, no build attempted.

- 2026-10-20 (Claude): `hotspots` now splits each province's count by the crop under the point (rice /
  sugarcane / cassava / corn / other crop / forest / industry / other / unmapped) using LDD's 1:25,000
  present-land-use maps (77 provinces, survey years 2563–2568 — the 2563 ones include Chiang Rai, Phrae,
  Uttaradit, Nakhon Sawan). Map value is still "every point"; the split is extra (`provinces.*.crops`,
  `landuse_year`, `_meta.landuse`). Licence is CC BY-NC-ND, owner accepted it on 2026-10-20 — so the rasterised grid
  (`data/source/landuse_grid.npz`, 0.00125°, uint8 class + year bands) must **never be committed**; it
  lives in the Actions cache and `build_landuse_grid.py` rebuilds it (~3 GB
  download, one province at a time) only on a cache miss, with `continue-on-error` so a failed build
  just means `_meta.landuse: null`. (Superseded same day: the key is now `ldd-landuse-grid-<fingerprint>`, see the entry above.) Crop = majority of 3×3
  cells (~400 m ≈ one VIIRS pixel). Chose LDD over GLAD 2020 after comparing on Lop Buri's 16 points.
  First CI run after this push does the full build — check its log for "✅ … 77" and the grid size.

- 2026-10-19 (Claude): Fixed the 9 `/code-review` findings on `hotspots`. Script now drops low-confidence
  points and "persistent" heat sources (same ~1 km cell incl. 3×3 neighbours on ≥3 dates — Saraburi cement
  kilns were #5), trims the FIRMS 7×24h file (8 UTC dates) to 7 dates anchored on the newest date with
  Thai-bbox points (newest UTC date is usually partial), and refuses if any window date has zero in-bbox points.
  Points <0.05° from a Thai polygon edge aren't counted but are reported per nearest province
  (`near_border_unassigned`). `_meta` keys changed: `excluded`, `unplaced`, `window.days` replace
  `in_thailand_bbox_outside_provinces`. UI: no rank for 0-count provinces, spark caption, border note.
  Known cost of the persistence filter: adjacent paddies burned on 3 different days get dropped too.

- 2026-10-16 (Claude): Added the `hotspots` layer (NASA FIRMS VIIRS active fires per province, last 7 days).
  Owner picked "count every point, no rice-field filter", which also removed the Earth Engine dependency. The
  source is FIRMS's public regional CSV (SE Asia 7d, ~87k rows, **no MAP_KEY needed** — an earlier note in this
  thread said a key was required; that applies to the API, not these files). Points are bbox-filtered to Thailand
  then assigned with `_point_in_geom` against `thailand-data.js`; 83 of 169 in-bbox points fall in neighbouring
  countries or the sea and are reported separately in `_meta`. The script refuses a short/old file rather than
  writing zeros. Season context: only 86 hotspots in 28 provinces now; the November–December burning season is
  what this is for. Every label says lower bound / not proof of straw burning.

- 2026-10-06 (Claude): Closed the item the 2 Oct audit left open. `build_rice_dataset.py` is stage 1
  of the rice-data chain and rebuilds from zero, so run alone it would have dropped 560 live rows
  (420 rows of OAE 2568-edition data, 140 trend estimates) with no message. It now refuses unless
  `--full-chain` is given, naming the count and the four commands to run. Guarding on the data, not
  on the missing `oae_stats_latest.pdf`, because anyone who drops that PDF in would lose the rows
  silently. Verified: a bare run exits 1 and leaves the files untouched; `--full-chain` without the
  PDF fails before writing; the self-test also pins `update_rice_data.SOURCE` into the guard's list.
  The script has no cron or CI step, so nothing else changes.

- 2026-10-02 (Claude): Applied the ponytail-audit cuts. Deleted `rice_mills_distance_analysis.xlsx`
  (plus its `.gitignore` exception) and `data/mills-geocode-cache.json`, neither referenced anywhere;
  deleted `build_oae_rice_data.py` after moving the PDF-text helpers `build_naprang_data.py` actually
  imported into that file (verified source-identical). The previous audit kept the old builder only
  for that import, which is now gone. Replaced three copies of the rice-data dual write with
  `riceutils.write_rice_data()`, proven byte-identical on the committed rows. Dropped the unset
  `RUBBER_ASSET` config and two never-called functions in `index.html`.
  Also removed the forecast-bias calibration path, off since 20 Aug: `load_forecast_bias()`, the
  `fc_bias` parameter, the always-zero `forecast_bias_correction_mm` field, and the "what if
  calibration were on" simulation in `score_alerts.py`, which had been recording "bias in effect
  81mm" when no bias was in effect. That drops `heavy_calibrated` (last value precision 0.405, recall
  0.443) from the scoreboard; plain `bias_mm` stays as the measurement. Ran old and new code on the
  same inputs: identical warnings for all 77 provinces and an identical scoreboard apart from the
  removed fields. All seven self-tests pass; the page loads and switches layers by click with no
  console errors.

- 2026-10-01 (Claude): Closed the last open item from the cloud review of `index.html` (30 findings,
  29 already merged in PR #31-34). The 2568 rows in `rice-data.csv`/`rice-data.js` come from the
  statistics book's `2568f` column, which is OAE's own forecast, but all 140 carried the same
  `source_note` as real data — "Official OAE data Table 1.4" — and the page prints that string in
  the province tooltip. The web page already disclosed the estimate elsewhere; the data file did
  not. Fixed at the generator (`source_note_for()` rewrites the phrase only for forecast columns)
  and backfilled both files, 140 rows each. 2566 and 2567 are untouched and still say Official.

- 2026-10-01 (Claude): The `[warn]` lines PR #33 added to `fetch_trea_fob.py` turned out to be
  hiding a real bug. TREA's page nests a table inside a table, `find_all('td')` is recursive, and
  the outer wrapper row therefore carries every cell of the inner table — its text contains
  "Thai Hom Mali Rice - Premium", so it matched the substring test and took the last non-empty
  cell of the whole table. Reproduced it: `jasmine_fob` came back 479, the white-rice price,
  against a correct 1,190, with only a `[warn]` printed and the file written as usual. Production
  has been right by DOM order alone — the inner rows happen to be processed after the wrapper and
  overwrite it — not because the parser separates the rows. Fixed by skipping any row that
  contains a nested table, one line, with a self-test that pins the nested case to 1,190 / 479.

- 2026-09-25 (Claude): Checked the Daily News front page of 26 Sep (DDPM warning four Chao Phraya
  provinces; Chao Phraya dam releasing 1,750 m³/s) against the layers. All four are coloured and the
  gauges match the article station by station: Hua Wiang bridge in Sena reads 117.7% of bank and the
  paper names it, Khlong Bang Luang and Ban Bang Luang Dot in Bang Ban read 110.9% and 109.7% and
  the paper names both. Ayutthaya has four gauges over bank, Ang Thong 4 of 4 high, Sing Buri 6 of 6,
  Suphan Buri three over bank against the reported five flooded districts.
  **Chai Nat settles the 22 Sep decision.** It was the province the new brim rule did not catch,
  because its 99% gauge had been flat for 40 h, and the rule was deliberately left strict rather than
  loosened to force one named province in. Three days later the water actually arrived and the
  ordinary count rule caught it properly: 4 of 5 gauges high, 80%. The brim gauge is still creeping
  (99.0 → 99.7, under the 2-point bar) and still does not fire. Leaving the threshold alone was right.
  **Pattaya answers the 22 Sep accuracy test.** Chon Buri had road flooding 50 cm–1 m from an hour of
  rain, with no river over bank — the gauge layer shows nothing, correctly, while the rain layer reads
  medium (243 mm forecast against a 110 mm weekly normal, 2.2x). That is the flood mechanism the
  overbank test could not see, and it is concrete evidence for keeping the two layers separate and
  keeping the rain layer's name: it catches rain-driven flooding that gauges miss.
  No code changed.

- 2026-09-25 (Claude, owner-approved): 2569 estimates now re-base on the latest OAE year (2568)
  with avg YoY 2566–2568, and `estimate_2568_2569.js` recomputes existing `estimated_trend` rows on
  every run (140 rows changed). Note 2568 in the data is OAE's *forecast* column (2568f) from the
  2568 statistics book. OAE's own national 2569/70 forecast (Jun 2569) is −2.52% production; our
  white+jasmine trend gives +0.5%. OAE provincial-by-variety forecasts could not be downloaded
  (oae.go.th blocked from the sandbox) — importing them would beat any trend line.

- 2026-09-25 (Claude, later): Found that 2569 price colouring/ranking/YoY/profit read `entry.price`
  (a trend-estimated CSV value) while tooltips showed the live range; fixed the overlay and the
  clear-prices stage, re-ran it (30 `price` cells). Official 2568 was labelled "estimated"; straw
  2569 lacked the second crop. **Open decision (owner):** `estimate_2568_2569.js` projects 2569 from
  2567 (`^2`) and skips rows that already hold estimates, so 2569 has never been re-based on the
  official 2568 figures (e.g. Songkhla white 2568 = 53,386 t official, 2569 est = 68,278 t). Changing
  that rewrites ~140 forecast rows, so it was left for the owner to approve.

- 2026-09-25 (Claude): Reviewed the cron scripts in `scripts/`. Fixed the storm bearing (it was
  reversed 180°; a South China Sea storm read "west"), GDACS errors that wrote "no storms", and
  GSMaP turning missing values into 0 mm (now needs 24 hourly images/day and all 77 provinces, or
  keeps the old file without failing the rain workflow). Added "don't overwrite with a partial fetch"
  guards to rain stations, mill prices, dams, TREA FOB and the fertilizer `updated` label. New
  self-tests: `fetch_rain_gsmap`, `fetch_storm_alerts`, `fetch_trea_fob` (wired into their workflows).
  Not verified against live sources: GDACS, TREA and GEE are unreachable from the test sandbox, so the
  GEE and HTML paths were exercised with fakes built from the committed data. Not reviewed: the manual
  `build_*` / `update_rice_data.py` pipeline.

- 2026-09-24 (Claude): Bug hunt over index.html (self-tests, freshness, and a Playwright sweep of every
  layer × year × rice type × 5 provinces checking for undefined/NaN/"ปี <layer>"). Main fix: the
  live-price overlay overwrote `entry.source` with "mill_pdf", so `isEstimated()` was false for every
  province with a live price and the 2569 estimate tag vanished there. Also fixed "ปี biomass" in the
  Top 10 subtitle, unlabelled projected yield in profit 2569, a forced 2566 year carrying over from
  households, unescaped external names, missing `rainstation` in `yearsForLayer()`, and no
  `hashchange` listener. The Python scripts beyond their self-tests were not reviewed this round.

- 2026-09-24 (Claude): Audited every layer's captions against the code. Fixed three: `households`
  and `straw` fell through to the default OAE Table 1.4 / rice-type captions (households is a fixed
  2566 snapshot from `farmer_households.csv`; straw sums all rice types and ignores `S.rice`), and
  the `mills` detail card + sparkline hardcoded "23 Apr 2026" while `_meta.updated` is 8 May.
  Then fixed `floodExtent`: severity 1 is now called "เฝ้าระวัง" (it includes the no-bank-reference
  rapid-rise rule), and `summaryMode: "count"` is implemented (it was summing severities, so the
  card read "ท่วม" instead of a province count). `alerts` had the same shape (titled "provinces with
  warnings" but showed a word for the average level) and now counts too.

- 2026-09-22 (Claude): Checked the Daily News front page of 23 Sep (RID warning #3 to 11 Chao
  Phraya provinces; flash floods in Phitsanulok and Chaiyaphum) against the layers. 8 of the 11
  provinces were already coloured, Phitsanulok read overbank at Bang Krathum (102.5%), and the
  gauge below the Chao Phraya dam climbed 57% → 72% in 40 h, matching the reported release.
  The check exposed a gap between the two existing rules: the count rule needs 3 stations and 30%
  of a province, the surge rule needs a +20-point jump, and a lone gauge creeping slowly to the
  brim satisfies neither. Five provinces sat at 95–99.4% of bank showing nothing, Chai Nat among
  them while RID was warning it. Added a third rule: one gauge ≥95% of bank that is still rising
  ≥2 points off its own 40 h low. The rise term matters — a plain ≥95% rule adds 5.5 provinces per
  snapshot and pins Tak and Nakhon Nayok permanently (their bank references look set low); with it,
  +1.4 per snapshot, and on today's data exactly two: Chaiyaphum and Chanthaburi. Chai Nat still
  does not show, because its 99.3% gauge has been flat at ~98% for 40 h — left that way rather than
  loosening the rule to hit one named province.

- 2026-09-21 (Claude): Looked into what the 1 Oct run of `update-weather-forecast.yml` will do.
  Answer: nothing — `base_years` is derived from the season year, which does not move until
  1 Jun 2027, so all 77 records stay current and the run fetches 0. Nobody needs to watch it.
  But the check found the next bug: the resume cache compared only `rain_normal_method`, so when
  the window does roll on 1 Jun 2027 every province would be reused while `_meta.base_years` was
  rewritten to 2022–2026 — the label would claim a year range the numbers never came from, the
  same failure as 11 Sep. Reuse now requires the method *and* the year set to match (`is_current()`,
  covered by `--selftest`). Measured against the live file: 77/77 current today, 0/77 once the
  window is simulated forward.

- 2026-09-21 (Claude): Checked the Naew Na front page of 21 Sep (Phang Nga flash floods in three
  districts; Saraburi evacuating Muak Lek) against the layers. **Phang Nga is the clearest hit so
  far**: the measured-gauge layer read near-overbank at 11:22 Thai on 18 Sep and overbank from
  18:00 that evening, peaking at 4 stations over bank, and stayed flooded until midday 20 Sep —
  about 2 days 19 hours before the paper went to press. The gauges that carried it sit in Takua Pa
  and Kapong, two of the three districts the DDPM later named. The forecast layer flagged Phang Nga
  เฝ้าระวัง on 16 Sep but toggled normal/low four times before the gauges took over, so it is the
  measured layer that held the signal, not the forecast.
  **Saraburi was missed, and could not have been caught.** The flood was 13 houses at Ban Tha Sao,
  moo 13, tambon Muak Lek. Our only gauge on the Muak Lek creek is at Wat Tha Rahat in Wang Muang
  district — flat at 22–24% of bank all week — and the Pa Sak gauges in Muang Saraburi peaked at
  48% on 19 Sep. The 7-day forecast never rose above 177 mm against a 201 mm threshold. This is the
  sub-district blind spot already in Deferred Decisions, one village rather than one valley; no
  threshold reaches it.
  Of the 10 central provinces plus Bangkok that DDPM put on notice for the Chao Phraya release, the
  measured layer currently flags 6 (Suphan Buri, Ayutthaya, Lop Buri, Pathum Thani, Samut Prakan,
  Bangkok). That list is preparatory for a 27 Sep peak, not provinces flooded today, so the five it
  does not flag are not false negatives. No code changed.

- 2026-09-20 (Claude): The OAE price workflow went red for the first time — Firecrawl answered 500
  on the white-paddy scrape while jasmine succeeded seconds later, a transient on Firecrawl's side,
  not OAE's. Nothing was lost: the script starts from the existing file, withholds `updated_at`
  when a product fails, and the commit step never ran. Gave the Firecrawl call urllib3's `Retry`
  (3 attempts, 5/10/20 s, on 429 and 5xx) through the session it already uses, rather than a
  hand-rolled loop. `fetch_fertilizer_prices.py` hits Firecrawl too but keeps the previous row and
  exits 0, so it was left alone.

- 2026-09-18 (Claude): Checked the Matichon 19 Sep clipping — the Department of Mineral Resources
  warned 15 provinces of landslides and flash floods for 17–19 Sep. Comparing it exposed a live bug
  first: the 17 Sep evening forecast run hit a 503 on two batches, saved 64 of 77 provinces, and the
  flood-risk layer dropped the other 13 (Tak, Trat, Ranong, Trang among them). Fixed in
  `fetch_rain_forecast.py` (long backoff on 5xx, second retry round, never write an incomplete file)
  with a self-test wired into CI. On the complete 17 Sep snapshot the layer does **not** match the
  DMR list: 4/15 caught, precision 12% against a 19% base rate, and listed provinces were warned
  less often (27%) than unlisted ones (45%). No rain signal we have matches it either — ranking by
  our ratio, raw 7-day mm or the heaviest day each gets 3–5 of 15 — and the forecast put 11 of the
  15 at or below their September normal. The DMR list is a landslide list driven by terrain, the
  same valley-scale blind spot recorded in Deferred Decisions; it is not evidence for moving the
  thresholds. The measured-gauge layer had three of the 15 near bank (Phetchabun, Phitsanulok,
  Chanthaburi).

- 2026-09-17 (Claude): Rewrote `CLAUDE.md` so it adds only what `AGENTS.md` lacks — the self-test
  commands, reading just the newest `HANDOFF.md` entry plus Deferred Decisions, UI verification
  through real clicks, and the push rule. Added the two layer-checklist traps behind the
  "ปี biomass" bug to `AGENTS.md` (a caption branch per layer; `yearsForLayer()` sentinels), fixed
  its first line that addressed "Codex", and pointed README's dev-commands link at `AGENTS.md`.
  The three `--selftest` scripts were never run by anything; each workflow now runs its script's
  self-test as the first step, so broken logic fails the job instead of committing wrong
  thresholds. Checked all touched scripts for 3.12-only syntax since CI is on 3.11; none found.
  Pushed as 8e26516 and triggered all three workflows by hand on 17 Sep 2026: each self-test step
  passed on CI (Python 3.11) and each run committed data normally; `weather-forecast.json` on
  origin still carries the v3 normals for 77/77 provinces.

- 2026-09-15 (Claude): `/code-review` found two real bugs in the p90 normal I shipped on 11 Sep,
  and both held up when checked. First, the aggregation order was wrong. The forecast takes the
  p90 across a province's points for each day and then sums the week; `weekly_normal()` summed
  each point's month first and took the p90 afterwards. The p90 of six points is the mean of the
  top two, which is subadditive, so the second order is always lower — refetched with the right
  order, the normal rose by a median 1.26x (September range 1.00–1.36x). The baseline had been
  21% low, which is over-warning, the very thing it was meant to fix. On identical inputs
  (15 Sep forecast) high risk goes 8 → 5 and normal 24 → 44; 30 provinces drop a level, none
  rise. The bias figures I had reported (1.28x, 0.97–2.16x over 10 provinces) were measured with
  the same wrong order; over all 77 in September it is 1.38x, 1.00–2.54x, now corrected in code
  and docs. Second, a province was saved as soon as `weekly_normal()` returned anything, with no
  check that all five years and every sample point came back, and the saved record carries the
  method stamp so it would never be refetched. `points_complete()` now requires 5 years × every
  point, and `fetch_weather_forecast.py --selftest` covers both the order and the completeness
  rule. Not yet validated: with 44 of 77 provinces now "normal" I have no current DDPM warning
  list to check the corrected layer against — the 3 Sep comparison was made on a broken baseline.

- 2026-09-11 (Claude, later): Ran the full stale-check sweep that had never completed, and
  cleared the two smaller pending items. The sweep found four real bugs, all of the same
  shape: a green workflow producing a file whose label no longer matches its contents.
  The worst is `weather-province.json`. Its resume cache skips any province that already has
  a value but never checked whether the *date window* had moved, so after the first complete
  run it rewrote only `_meta` forever. The season label advanced every month — 2026-06-01 to
  06-01, then 07-01, 08-01, 09-01 — while every number stayed the completed 2025 season, Nan
  at 1557.8 mm over 183 days under a label claiming a one-day window. It had been wrong since
  21 April. The monitor could not see it because the file *was* committed monthly. The cache
  now keys on the window, and the script refuses to write a file whose `days_covered`
  disagrees with its own `_meta.season`; replayed over the last eight versions, that assert
  catches all four bad ones and passes all four good ones.
  Fixing that exposed a second bug it had been masking: the climate card compared
  rainfall-to-date against the *full-season* normal. With frozen full-season data the
  comparison happened to be like-for-like; with live data it read −24% to −74% for every
  province, which would have labelled the whole country "severe drought" in the middle of the
  wet season. It now compares against the normal for the same elapsed window, which gives
  +20% to −24%, and returns an em dash rather than a guess when the monthly normals are absent.
  Third: the flood-risk baseline I shipped this morning was still measured the wrong way.
  `rain-forecast.json` summarises a province with the p90 of up to 6 sample points, on purpose,
  to catch orographic rain a centroid misses — but the normal it was divided by was measured at
  the centroid alone. Across 10 provinces and 5 years that inflates the ratio by a median 1.28x
  and, worse, unevenly: 0.97x for Trat, flat terrain, against 2.16x for Nakhon Si Thammarat,
  coast to mountain inside one province. Uneven bias distorts the ranking between provinces,
  which is the entire content of a choropleth. The normal is now computed with the same p90 over
  the same sample points, and `percentile()` moved into `riceutils.py` so the two cannot drift
  apart. A centroid-measured monthly normal is kept alongside it for the climate card, whose
  actuals are centroid-measured too — each consumer gets the baseline that matches how its own
  numerator was sampled.
  Fourth, smaller and user-visible: the biomass layer was the only one of 18 without its own
  caption branch, so it inherited the default, which credited OAE for a DEDE power-plant
  registry and ended with the literal words "ปี biomass" — `yearsForLayer` returns the layer
  name as a sentinel for layers with no yearly series. Clicked through all 18 layers to confirm
  nothing else leaks.
  Also hardened the class rather than the instance where I could. `fetch_weather_forecast.py`
  now stamps `rain_normal_method` on every record, because I hit exactly the trap it prevents:
  changed the method from centroid to p90, reran, and got "Reusing 77, fetching 0" with the file
  unchanged. And the Open-Meteo archive backoff went from 3 tries at 2 s to 30/90/180/300 s,
  since 429 is the normal answer to a heavy request and the quota does not reset in two seconds.
  Passes that found nothing, so nobody needs to re-check them: monitor coverage (the three
  unwatched files are documented with reasons and each reason holds), secrets (both referenced
  are set), the hardcoded-fallback checker (0 contradictions), doc counts (18 workflows, 20
  layers, 18 buttons — all match), and dead config (the two button-less layers are the
  deliberate ones).

- 2026-09-11 (Claude): Went after the three items left pending and two of the three turned
  out to rest on a premise that does not hold. The "northern blind spot" was supposed to be
  caused by northern provinces having high normal rainfall, making a 1.5x threshold a high
  absolute bar. Measured it: the northern low threshold averages 85.7 mm against 86.0 mm for
  the rest of the country. There is no northern penalty. What there is, is a much larger
  error underneath it. The flood-risk baseline was the Jun–Nov rainfall total divided flat
  by 26 weeks, and monsoon rain is not flat — Mae Hong Son's weekly normal is 115 mm in
  September and 21 mm in November. The flat baseline understates the peak months by 1.1–1.9x,
  so a 1.5x multiplier was firing *below* the month's actual normal (Nakhon Ratchasima in
  September: 1.5 / 1.92 = 0.78x of normal). That is the same "warns below normal" bug I
  reported fixed on 4 Sep, returning through the baseline instead of the multiplier. Measured
  from the files that actually shipped over 53 days: 69.6 of 77 provinces warned per day, 90%.
  `weather-forecast.json` now carries `rain_normal_weekly_mm` per month and
  `province_flood_thresholds()` uses the current month. Replaying the real script over 10 days
  on identical inputs: high risk 24.7 → 5.9 provinces/day, normal 13.8 → 31.5, multipliers
  untouched. The six provinces that move *up* are all in the deep south, where the season
  peaks in Nov–Dec and the flat baseline had been hiding a real anomaly.
  Two bugs found while doing it. `fetch_weather_forecast.py` answered a 429 by writing `null`
  over all 77 provinces — it retried 3 times at 2 s for a request covering 40 locations and
  183 days, got 3 of 5 years, and wiped the file the whole alert layer depends on. It now
  backs off 30/90/180/300 s and keeps the previous record when a refetch is incomplete. And
  the surge rules in `fetch_flood_status.py` compared each gauge to its own previous maximum
  without checking that a previous maximum existed: on the second run after an empty history,
  a replay fires 14 provinces at once, nearly all estuary gauges doing an ordinary 2 m tide.
  The `[WARN]` on a missing history file claims the surge check is skipped; `len(past) >= 8`
  makes that claim true. Cost over a 24-day replay: 113 → 100 hits, with Mae Sai (+30.1 pct
  points) and Mae Hong Son (+1.06 m) on 7 Sep still caught.
  On the remaining msl key collisions: there are 2 today, not 6, and the 182 seen on 9 Sep
  were an upstream glitch (282 gauges republishing a 6-day-old reading). I tested a staleness
  guard against 20 snapshots and it changed nothing — 18 surges either way, none from a stale
  record — so I did not add one. The northern blind spot is not closable by this layer: to
  flag all six provinces you need a multiplier of 1.1, which flags 72 of 77. The honest fix
  was to say so in the UI, which the alerts layer description now does, pointing the reader
  at the measured-gauge layer instead.

- 2026-09-09 (Claude): Checked a second front page (Khao Sod 10 Sep: DDPM warns 71
  provinces, Pang Mu in Mae Hong Son being cleaned up) and it forced a correction to
  what I wrote the day before. I had said Mae Hong Son was "an upstream limitation
  that no threshold can fix". That was wrong. The Pang Mu gauge — the village named
  in the story — is in our data and recorded the flash flood in full: 193.89 → 194.86 m
  in about 13 hours, with Ban Tha Pong Daeng rising 1.06 m at the same time. What is
  missing for those gauges is the *bank reference*, not the *data*, and comparing a
  gauge to its own recent past needs no bank reference. Added a second surge rule for
  the 43% of gauges that publish raw level only: >=1.0 m above the gauge's own max over
  the previous ~40h. Measured four thresholds over 14 days (0.5 m → 5.6 provinces/day,
  0.75 → 2.7, 1.0 → 1.7, 1.5 → 0.6 but misses Mae Hong Son). Provinces flagged this way
  are labelled "rising fast", never "near overbank", in the JSON, the tooltip and both
  languages — we do not know where their bank is and must not imply we do.
  Two defects found while wiring it up. First, `HISTORY_KEEP` was 16 while the rule had
  been calibrated with a window of 8; the longer window raises the prior maximum, which
  shrank Tha Pong Daeng's rise from +1.06 to +0.93 m and silently dropped it below the
  threshold. The window is now 8, with a comment saying it must not be moved without
  re-measuring. Second, the station key was name-only and collides on 187 keys; one is
  genuinely dangerous — "Phitsanulok|Bang Rakam|Bang Rakam" holds five records from two
  agencies at two coordinates with percent-of-bank 63.78 / 62.98 / 10.57, so any change
  in the API's ordering would manufacture a 53-point surge. The key now includes lat/lon
  (dangerous collisions: 0; keys stable across snapshots: 99.6%). Reported honestly: that
  fix changed no current output, because the API's ordering happens to be stable today —
  it closes a trap rather than a live bug, and Phitsanulok's five hits were verified to be
  a real event (five Yom-river gauges up 1.1-1.8 m on 28 Aug).
  Also compared our flood-risk layer against the reconstructed DDPM list: precision 98%,
  recall 86%, one false positive. Six of the ten misses are northern mountain provinces
  (Nan, Phayao, Chiang Rai, Chiang Mai, Phrae, Mae Hong Son) — the same blind spot as the
  gauge layer, and for the same reason: steep terrain, flash floods, high normal rainfall
  making a 1.5x threshold a high bar.
  A workflow-based audit of this pipeline was attempted and died on the session usage
  limit with all six agents failing; the audit above was done by hand instead.
- 2026-09-08 (Claude): Checked the flood layer against a Daily News front page
  (flash flood in Mae Hong Son, Mae Sai's flood wall overtopped) and it matched
  none of the three provinces named. Diagnosed each separately rather than
  assuming one cause. Nan was correct — that story was compensation for an
  earlier flood, not current flooding. Mae Hong Son is structurally invisible:
  7 of its 8 gauges publish no bank reference at all (`level`/`pct` null), and
  nationally 610 of 1,403 gauges (43%) are in that state, so they can never
  meet any threshold however high the water. Chiang Rai was the real defect —
  the Mae Sai gauge went 48% → 90.5% of bank (0.46 m to spare) and **our own
  data recorded every step of it**, but my "3+ gauges AND 30% of the province"
  rule is built for basin-wide flooding and structurally cannot see a
  single-river event; Chiang Rai has 29 gauges and only 1-2 went high.
  Added a surge rule: one gauge at >=70% of bank that is >=20 points above its
  own previous ~48h maximum. Comparing against the previous *maximum* rather
  than the previous reading is what makes it work — tidal river-mouth and
  sluice-gate stations swing 10% → 94% every day but never exceed their own
  prior peak, so they never fire. Measured three candidates over 10 days of
  real history: "any gauge >=90%" added 10.7 provinces/day with the same
  provinces recurring daily, "rose >=20 points in 24h" added 4.4/day of which
  half were tidal, and this rule adds 1.0/day with no tidal false positives.
  Replayed the real code against the 7 Sep peak snapshot: it flags Chiang Rai
  and only Chiang Rai. New `data/water-level-history.json` (150 KB) holds 16
  readings per rated gauge and is seeded from git history so the rule works
  now rather than in 48 hours; it is committed by the water-level workflow and
  monitored for staleness. The tooltip explains a surge-flagged province
  explicitly, since such a province shows 0 overbank and 0 high gauges and
  would otherwise look like a bug.
  Two things worth knowing: `id` in `water-level.json` is a *reading* id, not a
  station id — ThaiWater issues a new one every fetch, so tracking a gauge by
  `id` silently matches nothing and looks like "no events" (this cost me a
  false negative mid-investigation; `station_key()` and AGENTS.md now record
  it). And the layer's coverage limit is now stated on the page itself: 794 of
  1,404 gauges (57%) carry a bank reference.
- 2026-09-04 (Claude): Fixed the flood-risk alert layer, which had been warning
  all 77 provinces every day. Root cause was not the relative-threshold design
  added on 20 Aug but its multipliers: the lowest tier fired at 0.5x a
  province's normal weekly rain, i.e. BELOW normal, so in the wet season almost
  everything qualified. Measured over 14 days of real data (21 Aug - 3 Sep):
  "normal" averaged 1.9 provinces/day out of 77 and "high risk" 29.6/day. Swept
  six candidate multiplier sets against that history and against the DDPM
  bulletin of 3 Sep (55 provinces warned for 4-7 Sep, from a newspaper clipping
  the owner supplied) and picked 1.5/2.0/3.0 because it wins on both principle
  (an alert should fire above normal, not below) and measurement: "normal"
  returns to 20 provinces, "high risk" drops to 14, and precision against the
  DDPM list rises 71% -> 84% at the watch level, with the layer flagging 57
  provinces where DDPM itself named 55. Recall falls 100% -> 87%, which is the
  point: the old 100% came from warning everyone.
  The change surfaced two bugs that were invisible while "normal" never fired:
  the normal card reported the fixed fallback threshold instead of the
  province's own, and — more seriously — the map showed "normal, no risk" for
  provinces our own gauge layer said were flooding (Uthai Thani on 4 Sep:
  forecast 82mm under its 89mm threshold, but a gauge already overbank, because
  rivers rise from upstream rain). `fetch_agri_warnings.py` now reads the
  existing `flood-status.json` (no new API call) and floors those provinces,
  citing the gauges in the message. The script's `_selftest` went red on its
  own when the constants changed — it had been asserting against the fallback
  constants rather than the thresholds passed in; it now takes explicit
  thresholds and additionally asserts `NORMAL_MULT_LOW > 1.0` so this specific
  bug cannot come back silently.
  A re-check pass afterwards found a third latent bug the same way: the flood
  risk detail card guards on `level !== "none"` but the normal level is
  `"normal"`, so it renders for those provinces — and contradicted itself three
  ways in one card (status badge "Watch", warning heading "Low dam level" from
  a ternary with no `normal` branch, red alert tint) while its own body read
  "normal rainfall, no risk". Invisible while nothing was ever normal; now on
  15-20 provinces a day. Fixed to a green ✅ "Normal" card, which also repaired
  a pre-existing English bug where the warning heading fell back to the raw
  type word ("dam"). A/B timed the layer sweep against origin/main to be sure
  the shared detail-card edit cost nothing: 1577ms vs 1564ms across ten layers
  including the 4,412-marker station layer. (An earlier apparent hang was an
  exhausted tab from repeated reload/toggle loops, not the code — a fresh tab
  reproduced neither.)
  Housekeeping: this worktree had been parked on `claude/busy-lewin-54da15` at
  an old commit with 10 commits not on main. Their content (dam layer, water
  level, language toggle, etc.) was verified already present on main — merged
  by another route, so the SHAs differ. Rather than reset that branch, work
  moved to a fresh `fix/alert-thresholds` branch cut from origin/main, leaving
  the old branch intact.
- 2026-08-28 (Claude, follow-ups 3): Removed the `tmdRain` layer entirely (21 →
  20 layers, 19 → 18 workflows) after measuring it against the layer sitting
  next to it. It was not merely redundant, it actively contradicted: over the
  same 48h window across 77 provinces, TMD averaged 6.0mm and Open-Meteo
  31.4mm, r = 0.21, and their top-5 wettest provinces shared no province at all
  (Chanthaburi: TMD 5.6mm vs OM 104mm). Scored both against 4,273 ThaiWater
  rain gauges in 76 provinces: TMD MAE 7.0 / r 0.39 (dry-biased, mean 4.0), OM
  MAE 10.3 / r 0.41 (wet-biased, mean 14.6), measured 7.8 — comparable ranking
  skill, and both missed Ranong's real 85mm. One day of ground truth is not
  enough to crown a winner, which is exactly the point: neither is accurate
  enough to be allowed to contradict the other in the UI. Three more findings
  that made the call easy: the "(detailed)" label was wrong — TMD returns 77
  items for 77 provinces, i.e. ONE point per province, while Open-Meteo samples
  6 and takes p90, so TMD was the coarser of the two on a province choropleth;
  `TMD_DATA` fed nothing but its own layer (Open-Meteo feeds the flood-risk
  layer and the accuracy scoreboard); and 98% of its 204KB file was hourly data
  the UI never read — we were storing the one thing TMD could do that
  Open-Meteo cannot, and not showing it. Verified by baseline diff rather than
  eyeballing: captured note/rank/yearButtons/legend/value-count/tooltip for
  every layer before and after through the real `setLayer()` path — exactly one
  layer disappeared and all 20 survivors are identical on all six fields, which
  is what proves the ternary chains I cut branches out of are still intact.
  Stale `#layer=tmdRain` deep links degrade correctly (whitelist rejects it,
  falls back to the default layer, keeps the province selection, rewrites the
  hash). The repo owner still needs to delete the now-unused `TMD_API_TOKEN`
  secret in GitHub Settings — an agent should not touch secrets.
- 2026-08-28 (Claude, follow-ups 2): Cleared the Node.js 20 deprecation warning
  GitHub was printing on every run — `actions/checkout@v4`→`v7` (19 sites) and
  `actions/setup-python@v5`→`v7` (18 sites). Did not guess the target versions:
  read `runs.using` out of each tag's own `action.yml` (checkout moved to node24
  at v5, setup-python at v6, both are at v7 now), then read the release notes for
  every major being skipped and checked the two real breaking changes against this
  repo — v7 checkout blocks fork-PR checkout on `pull_request_target`/`workflow_run`
  (neither trigger is used here) and v7 setup-python dropped the `pip-install`
  input (this repo pip-installs in a separate step). The diff is 37 `uses:` lines
  and nothing else; all 20 YAML files parse; proved it live by dispatching a real
  run. Note `check-data-freshness.yml` has checkout but no setup-python — that is
  pre-existing and fine, it uses the runner's preinstalled Python. Also wrote the
  `bkk_today()` rule into `AGENTS.md`'s Important Constraints so it stops being
  tribal knowledge, including the distinction that matters: date *labels* use
  `bkk_today()`, date *logic* stays on runner time, and the four deliberate sites
  are commented — don't "fix" them.
- 2026-08-28 (Claude, same session, follow-ups): Swept `date.today()` → the
  existing `bkk_today()` across 16 scripts. Cron jobs firing 17:00–24:00 UTC
  are already the next day in Bangkok, so every "updated" label they wrote was
  a day behind. Deliberately NOT a blanket replace — 4 remaining sites are date
  *logic*, not labels, and are correct as runner time: the upper bound of the
  Open-Meteo date range (a Thai date would request a future day), season-year
  arithmetic, forecast-window matching against UTC GSMaP, and a news pubDate
  fallback whose sibling line converts to UTC. All 4 now carry a comment saying
  so, because they look identical to the bug that was just fixed. Added
  `bkk_now()` for the dam `fetched_at` timestamp, and dropped the `date`/
  `datetime` imports this orphaned. Smoke-tested `fetch_storm_alerts.py` and
  `fetch_dam_water.py` live (dam `fetched_at` came back 11:09 Bangkok vs 04:09
  UTC — the bug reproduced and is fixed), then reverted their data files so the
  commit stays code-only. Also took an actual screenshot of the new flood layer
  (via the Playwright MCP; the in-app Browser pane can't composite when it
  isn't displayed) and it exposed a real problem the DOM checks had missed:
  the palette's pale-cream `lo` end made 13 of the 14 flagged provinces nearly
  invisible on the dark map — fine for a layer with a real gradient, wrong for
  one with two levels where almost everything sits at the floor. `lo` is now
  solid orange. Gitignored `.playwright-mcp/` and `.lighthouse-report.json`.
- 2026-08-28 (Claude): Replaced the GISTDA satellite flood layer with a
  gauge-based one and removed GISTDA from the repo entirely. The layer key
  (`floodExtent`), global (`FLOOD_DATA`), and button position are unchanged;
  only its data source and semantics changed. Why: checked the layer against
  real news before trusting it and it failed three ways at once — the scene
  had been stale 3 days (upstream publishes no capture date at all, verified
  as an upstream property, not our bug), it entirely missed the Nan flash
  flood that was the biggest flood story of the week (flash floods recede
  before the next satellite pass), and it coloured Chaiyaphum as flooded while
  the news there reported a drought emergency. New pipeline:
  `scripts/fetch_flood_status.py` → `data/flood-status.json`, derived from the
  `water-level.json` we already fetch (no new API calls), chained as a step
  inside `update-water-level.yml` rather than its own cron — a separate job
  would read a staler station file than the one just committed. Colour comes
  only from measured gauges: severity 2 (flooding) = at least one gauge
  overbank; severity 1 (near overbank) = 3+ high gauges AND 30%+ of that
  province's gauges. News (Google News RSS, per-province) is attached as
  summary text and never drives colour — headlines lie (the Chaiyaphum drought
  story contains the words "flood"). Measured before shipping: 14/77 provinces
  flagged, and the Chao Phraya group it produced (Ayutthaya, Lopburi,
  Suphanburi, Samut Prakan, Bangkok) matches the DDPM warning list issued the
  day before. A first threshold attempt flagged 47/77 and was rejected as the
  same "warn everything" failure the rain alerts had just been fixed for.
  Two real bugs found and fixed during verification: ThaiWater calls Bangkok
  "Bangkok" while the map uses "Bangkok Metropolis" (it silently never
  coloured), and ThaiWater ships Myanmar stations that were being aggregated
  as a province — both fixed by keying on `PROVINCE_TH_EN` instead of the
  API's `province_en`. Also fixed a pre-existing cosmetic bug this inherited:
  word-valued formats (`alertLevel`, now `floodLevel`) had the unit appended,
  reading "เสี่ยงสูง ระดับ"; `embedsUnit()` now suppresses it for both.
  Removed: `scripts/fetch_gistda_flood.py`, `update-gistda-flood.yml`,
  `data/gistda-flood.json`, the GEE flooded-rice estimate (it could never be
  more accurate than the flood extent feeding it), and the now-unused
  `updatedVerbTh/En` layerMeta option. Layer count stays 21; workflows 19→
  actually unchanged in count for data purposes (18 write data). Verified
  in-browser through the real `setLayer` path: 14/14 provinces resolve to map
  polygons, tooltips/legend/rank/notes correct in both languages, other
  layers' legends unaffected, console clean. `python
  scripts/fetch_flood_status.py --selftest` covers the threshold logic.
- 2026-08-25 (Claude): Stale-check sweep. Fixed one real monitor gap —
  `tmd-forecast.json` (new file below) was never added to
  `scripts/check_data_freshness.py`'s `MAX_AGE_DAYS`, so a silently-broken TMD
  pipeline would never have gone red; added it (limit 1 day, matches its 6h
  cron). Also fixed three stale docs: `AGENTS.md`'s "Current layers (18)" list
  (missing `profit` and `tmdRain`, real count is 20; the "profit button is
  hidden" note was also wrong — it has had a button since the ponytail-audit
  below), `AGENTS.md`'s "17 workflows" (real: 19, 18 of which write data),
  `README.md`'s "~16 workflow" (→ 19), and `CHANGELOG.md`'s "Known issues"
  entry on absolute alert thresholds (said "intentionally not fixed" — it was
  fixed 20 Aug, see below). Everything else checked clean: no missing secrets,
  0/42 fallback literals contradict their data file, all 20 layer captions
  reset correctly when switching (`dataSourceNote` probed through the real
  `setLayer` path), no orphaned `layerMeta` entries.
- 2026-08-20/21 (Claude): Added the 20th layer, `tmdRain` — "48h detailed rain
  forecast" from the Thai Meteorological Department (TMD NWP API), 2km
  resolution, updated every 6h. Backend: `scripts/fetch_tmd_forecast.py`
  fetches per-region (6 calls, not per-province) since the docs disagreed with
  the actual response key twice during testing (real key is `WeatherForecasts`,
  matching neither of the two spellings TMD's own docs use — code now accepts
  all three). Frontend wired through the existing config-driven `valueFn`/
  `palette` merge block plus the ~17 spots that still need a per-layer case
  (dataSourceNote, tooltip, rankTitle, yearButtons override, etc. — same
  pattern as `gsmap`/`forecast`). Verified live in-browser: 77/77 provinces
  color, deep-link `#layer=tmdRain` loads cold, console clean, 19-layer
  baseline unaffected. Requires GitHub secret `TMD_API_TOKEN` (set by the repo
  owner, not by an agent). Explored district-level (649-843 amphoe) rain
  granularity as a follow-up per user request — built and tested
  `fetch_rain_forecast.py`/`fetch_rain_gsmap.py` district variants, but the
  user reverted it after comparing against a real flood event (Nan, 19 Aug):
  GSMaP satellite rain at district resolution still badly underestimated the
  reported peak (measured ~35-65mm/day vs ~200mm+ reported on the ground) —
  a satellite-resolution ceiling that administrative-boundary granularity
  doesn't fix. Nothing from that exploration is in the codebase.
- 2026-08-20 (Claude): Flood-alert threshold changed from a fixed 30/60/120mm
  national threshold to 0.5x/1.0x/2.0x of each province's own seasonal-normal
  weekly rainfall (`weather-forecast.json` ÷ 26 weeks), because the fixed
  threshold was flagging 67-84% of provinces simultaneously in wet season and
  was unfair across provinces (120mm = 1.2x Trat's normal week but 2.8x Nakhon
  Ratchasima's). See `province_flood_thresholds()` in
  `fetch_agri_warnings.py`. Same day: reverted the forecast-bias auto-
  calibration added 4 Aug — once enough score windows accumulated to measure
  it, it made both precision (25.4%→12.7%) and recall (87.3%→77.8%) worse
  simultaneously, not a normal trade-off. `load_forecast_bias()` now always
  returns 0.0; the scoring machinery (`score_alerts.py`) still runs in case
  there's ever enough data to reconsider.
- 2026-08-19/20 (Claude): Ponytail-audit cleanup across the repo (~-1,660
  lines net, several commits). Removed 4 orphaned layers with no button
  (`ndvi`/`rain`/`rainfall`/`drought` — the NDVI data pipeline was deleted
  entirely, ~288 lines) and all their dead render branches in `index.html`
  (36 leftover `if (layer === "ndvi") …` sites found across the detail card,
  rank title, source note, and district drill-down). Gave `profit` a button
  instead of deleting it (no equivalent layer replaces it). Consolidated
  duplicated mask/phenology code and tuning constants into `riceutils.py`
  (previously required editing two files in sync — a threshold change once
  slipped and only one file got it). Fixed a real bug found along the way:
  `eviPeriodLabel()` had a self-referential fallback line that caused
  infinite recursion whenever `rice-evi.json` hadn't finished loading yet —
  intermittently blanked the entire map (`RangeError: Maximum call stack`).

- 2026-07-15 (Claude): Restored scripted regeneration of the official 2568 rice data,
  closing the reproducibility gap found during the pipeline trace below. Recovered
  `data/oae_extracted.json` (committed OAE 2568 Table 1.4 extraction) from commit
  85dd87e, and restored portable `scripts/extract_oae.py` (PDF → json refresh) +
  `scripts/update_rice_data.py` (json → rice-data.{csv,js}, reads authoritative csv,
  writes both, LF). Verified: update_rice_data.py reproduces the committed csv
  byte-for-byte and the 2568 js rows exactly; it also synced js to csv (cleared 60
  stale estimated 2569 price cells). Full ordered pipeline now documented in AGENTS.md.
- 2026-07-15 (Claude): Ponytail audit cleanup + rice-data pipeline trace.
  Removed dead code: `extract_pdf_prices.py` (orphan — its `process-pdf-prices.yml`
  never existed; prices come from fetch_miller_prices/fetch_oae_prices) and the dead
  `data/prices/` PDF-drop folder; `fetch_rice_mills_api.py` (abandoned DIT-API path,
  mills reverted to Excel via build_rice_mills.py). Then traced the two "duplicate"
  rice-data builders — they are NOT duplicates: `build_rice_dataset.py` is the real
  base builder (emits source=oae_stats_table_1_4, present in live data), while
  `build_oae_rice_data.py`'s main() is superseded (source=oae_pdf_direct, absent) but
  it is a live parse-helper dependency of `build_naprang_data.py` — do not delete it.
  Also found the official 2568 rows (oae_stats_2568_table_1_4) were added by a MANUAL
  commit (85dd87e) with no generating script, so no builder can fully regenerate
  rice-data.csv/js — running the base builder erases 2568. Documented all of this in
  AGENTS.md + DATA_SOURCES.md. Also fixed a UX issue: selecting a naprang layer while
  Jasmine is active now auto-switches to White Rice (jasmine has no second crop).
- 2026-07-14 (Claude): Alert scoreboard — `scripts/score_alerts.py` measures 7-day
  rain-forecast accuracy against GSMaP satellite actual, matched by exact date
  window (forecast for D..D+6 scored ~7 days later when GSMaP covers the same
  dates; unmatched = never scored, no guessing). Runs as a step in
  update-rain.yml (forecast+gsmap fresh in one run); writes
  `data/alert-scoreboard.json` (rolling over last 60 windows). Sidebar card
  🎯 shows heavy-alert precision/recall, any-rain accuracy, MAE/bias; hidden
  until the first window matures (~7 days, rolling=null). Verified: confusion/
  rollup unit math, end-to-end scoring (fc=actual → MAE 0, precision 1.0),
  idempotent re-run, card shows/hides correctly, null-precision edge → "—".
- 2026-07-13 (Claude): URL hash state — the app now reads `#layer=…&rice=…&year=…&reg=…&sel=…`
  on load (`applyHash`, whitelist-validated against layerMeta/RICE_TYPES/REG_KEYS/allEN)
  and writes it back on every state change (`syncHash` in rerender + selectProvince,
  `history.replaceState`, defaults omitted so the base URL stays clean). Shareable
  deep links, e.g. `#layer=forecast&sel=Trat`. Verified in Playwright: inbound apply,
  click→hash update, garbage hash rejected without errors.
- 2026-07-10 (Claude): Added data-freshness monitor. `scripts/check_data_freshness.py`
  compares each data file's last git-commit age against a per-file threshold
  (~3x its cron cadence); `check-data-freshness.yml` runs it daily at 12:00 UTC.
  A stale file fails the run, and GitHub's failure email is the alert — no
  issue-management code. 19 files monitored; manual/static files excluded.
  Verified: live run all-fresh (exit 0) and simulated-stale exits 1.
- 2026-07-09 (Claude): Applied /ponytail-review cuts, all behavior-preserving:
  stdlib `statistics.quantiles` replaces the hand-rolled percentile in
  `fetch_rain_forecast.py` (proved identical on 4,500 random cases, p85/90/95,
  2-6 points); dropped the unread `n_pts` field from rain-forecast output;
  deleted a dead no-op ternary in `fetch_rice_news.py`; removed the constant
  per-item `icon` field (renderer hardcodes it); inlined the never-passed
  `grid` param in `load_sample_points` (sample points verified byte-identical
  to main). Live rice-news run + JS syntax + py_compile all green.
- 2026-07-09 (Claude): Corrected stale facts in `AGENTS.md` — it had been copied
  from an older `CLAUDE.md` and no longer matched the repo. Fixed: line count
  (~3,800 → ~8,200), workflow count (8 → 14), the "no นาปรัง data" constraint
  (naprang-data.js exists and drives the naprang/naprangArea layers), the JSON
  data-file list (23 files), the `thailand-data.js` global (`THAILAND_GEO`, not
  `THAILAND_SVG_DATA`), and added the current 18-layer list. Docs-only, no code.

## Read First

- `AGENTS.md` is the shared repository guide for both Codex and Claude Code.
- This file is the shared work log and queue.
- Run `git status --short` before editing. Do not overwrite another agent's uncommitted changes.
- Complete and verify one queue item at a time. Commit it before switching agents.
- Update this file after each completed item or important decision.

## Cleanup Checkpoint

The following cleanup was completed as one checkpoint:

- Removed obsolete root scripts: `extract_oae.py` and `update_rice_data.py`.
- Removed `SESSION_LOG.md`; this file replaces it as a concise operational log.
- Removed tracked scratch and research artifacts already covered by `.gitignore`.
- Replaced the obfuscated credit re-injection and `MutationObserver` in `index.html`
  and duplicate `body::after` content with one static `.credit` element.
- Consolidated five duplicate optional-data loaders into `fetchLayerData` while
  preserving each layer's refresh behavior.
- Removed commented-out hidden-layer buttons. The supporting data code remains
  intentionally because province detail and district drill-down use it.
- Replaced the duplicated 102-line `CLAUDE.md` with a pointer to shared instructions.
- Added `HANDOFF.md`.
- Added `AGENTS.md` as the shared repository guide.

Verification completed:

```text
node scripts/check_syntax.js  -> JS syntax OK
git diff --check             -> passed
GET /index.html              -> HTTP 200 on local server
Playwright layer smoke test  -> biomass, water level, rain stations, soil moisture passed
Browser console              -> no errors
Province detail              -> Nakhon Sawan cards and async data rendered
CSV export                   -> rice-map-white-2567-all.csv downloaded
Mobile viewport              -> 390x844 screenshot checked; no overlap or overflow found
Python compile               -> all scripts passed compileall
Workflow YAML                -> all 14 files parsed successfully
```

Local preview started at `http://localhost:8888`.

## High-Risk Decisions

These items were traced on 2026-07-09. Do not reopen them as cleanup work without
new requirements or measurements.

### Hidden map layers: keep supporting code

`soilMoisture` and `riceEvi` had their layer buttons removed on 4 Sep 2026 at the
owner's request — explicitly "remove the entry, do not delete it". Everything else
about them is intact and must stay: the cron pipelines, `layerMeta`, `valueFn`,
palette, tooltips, the province-detail cards (both render for every province on
every layer), and `#layer=soilMoisture` / `#layer=riceEvi` deep links, which were
verified still working. `index.html` carries a comment at the removal site saying
the same thing.

Historically the buttons for `rainfall`, `drought`, `ndvi`, and `rain` were also
absent; those layers have since been deleted outright, and `profit` was given a
button. The standing rule that produced this section still holds: **do not delete
a layer's JavaScript because no button references it** — province details and
district drill-down consume the same data. A safe removal requires a product
decision to retire the visible cards too.

### Data loaders: consolidated

Biomass, water-level, rain-station, soil-moisture, and disease data now use
`fetchLayerData`. `fetchDamData` remains separate because it refreshes map and detail
state even when the request fails. Browser smoke tests passed for the selectable
loader-backed layers.

### GitHub Actions: keep separate

The 18 data workflows share one commit step via ./.github/actions/commit-data, and differ in schedules, Python versions,
dependencies, GEE secrets, scripts, generated files, and commit behavior. A reusable
workflow would centralize failure risk and still need most values as parameters.
Keep them separate unless CI maintenance becomes a measured problem.

### Rice data: CSV only (reverses "keep both", 4 Dec 2026)

`rice-data.js` was a 565 KB fallback every visitor downloaded. The service worker now precaches
`rice-data.csv`, which covers a failed load on repeat visits, so the JS copy was removed.

### Station snapshots: keep full datasets

The water-level and rain-station layers render individual station points, and the UI
supports showing all rain stations. Do not replace these files with province
aggregates. Field trimming may be reconsidered only after payload/load-time
measurements and a schema-level consumer test exist.

## Deferred Decisions

- Do not automate the provincial-commerce fertilizer rows. Proposed 8 Oct 2026 (some offices, e.g.
  Chiang Rai, publish a text PDF "weekly market news" with a fertilizer table); the owner declined.
  They stay hand-entered in `STATIC_ROWS` of `fetch_fertilizer_prices.py`. To refresh them by hand,
  search each office's own archive: POST `https://<prov>.moc.go.th/th/content/category/getarticles/id/<cat>`
  with `pageIndex=1&searchText=ปุ๋ย` (cat 161 = news, 3570 = market news) — far better than web search.
- Isan jasmine mill prices cannot be widened past the 9 provinces already shown. Checked 7 Oct 2026,
  after the owner asked for 3 more. The Thai Rice Millers Association PDF lists exactly 9 Isan
  provinces for jasmine (Buri Ram, Nakhon Ratchasima, Roi Et, Khon Kaen, Yasothon, Udon Thani, Ubon,
  Si Sa Ket, Surin) and the parser drops none. Other sources: the OAE weekly API holds national rows
  only (all 803 jasmine rows are `TH00`; `province_code` is ignored); DIT's daily PDFs are national;
  the Maha Sarakham commerce office PDF is a one-off file behind a hashed URL. The one real lead is
  NABC `daily-prices/product` (`ข้าวเปลือกเจ้าหอมมะลิ 105`), single-mill daily quotes for 6 Isan
  provinces — only Amnat Charoen (18,333 on 6 Oct) is new. Not wired in because the levels are not
  on the association's basis: over 19 shared days NABC minus the association midpoint was -2,574
  (Yasothon), +1,042 (Si Sa Ket), +700 (Roi Et), -416 (Khon Kaen), -53 (Buri Ram), and NABC states
  no moisture. One province on that scale would sit on the same colour ramp as the others while off
  by up to a thousand baht. The owner declined adding it (7 Oct 2026) — do not propose it again. The
  ask turned out to be about the sidebar card: it showed the first 3 provinces in file order, all
  white-rice, so every card read "Jasmine: -"; fixed by showing 3 white + 3 jasmine provinces from
  the data already on hand.
- Do not build a road-flooding layer from the Department of Highways. Checked on 1 Oct 2026:
  DOH publishes no documented open API for live road flooding — the government catalogs carry
  only static datasets such as road length, the live view exists solely inside the Highway
  Traffic app, and the actual flooded-road reports go out on Facebook. The only route left is
  an undocumented internal endpoint, which fails the same test that ruled out the
  bangkokflood.netlify.app aggregator the same day: no contract, silent breakage. Revisit only
  if DOH publishes a real API.
- Do not surface per-province water-gauge data age in the UI. Proposed on 21 Sep 2026 after
  finding 309 of 1,107 stations more than 36 h stale; the owner declined. Stale stations carry
  `level: null` and are already excluded from the severity counts, and no province is stale in
  full, so nothing goes blind silently.
- Do not build a disease/pest risk map layer. The owner declined it on 20 Sep 2026 after it
  was proposed. `disease-risk.json` keeps feeding the province detail cards as it does today;
  do not propose promoting it to a layer again.
- Keep the single-file `index.html` architecture unless a concrete maintenance or
  performance problem justifies a build system.
- Do not add npm, a bundler, or a framework for cleanup alone.
- Do not remove visible data cards merely because their map-layer buttons are hidden.
- The flood-risk layer cannot see a flash flood in one valley, and no threshold will make it.
  To flag all six northern provinces DDPM warned on 7 Sep 2026 you need a 1.1x multiplier,
  which flags 72 of 77. The layer's own description now says this and points at the
  measured-gauge layer. Closing that gap needs sub-province rainfall, not a different number.
- Resolved, do not re-propose: the p90-forecast vs centroid-normal asymmetry. Since 11 Sep 2026
  (`ccc7cc37`) `rain_normal_weekly_mm` is itself the p90 of the same sample points
  (`NORMAL_PCTL` must equal `PCTL` in `fetch_rain_forecast.py`), and the centroid normal lives
  separately in `rain_normal_weekly_centroid_mm` for `weather-province.json`. Checked again on
  27 Nov 2026: all 77 records carry `p90-daily-sample-points+centroid-v3`.
- `score_alerts.py` / `alert-scoreboard.json` were deleted on 21 Oct 2026: the sidebar card went on
  21 Jul, the forecast-bias calibration it fed went on 2 Oct, and nothing read the file. It scored the
  rain *forecast* at a fixed mm cut-off, never the alert levels. Recover it from git (commit
  `c9953f0`'s parent) if forecast accuracy needs measuring again.

## Handoff Protocol

Before switching agents:

1. Run `--selftest` for each script you touched and `git diff --check`.
2. Record browser checks and any known failure here.
3. Commit the completed queue item with a narrow message.
4. Leave unrelated generated-data changes out of that commit.
5. Tell the next agent: "Read AGENTS.md and HANDOFF.md, then continue the first
   unfinished queue item."
