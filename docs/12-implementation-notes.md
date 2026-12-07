# 12 — Implementation Notes (all phases)

The hand-off note doc 10 §1 asks for: where the build departs from the documents, where
the documents were silent and what was chosen, and what is not done. Review this before
starting Phase 2; spec gaps should be closed **in the docs**, not only in code.

---

## 0. The game moved to Godot (this supersedes the Flutter notes below)

The shipped game is now `game/`, a Godot 4.5.1 project; the Flutter app (`app/`) was
removed. What changed and why:

| Before | Now | Why |
|---|---|---|
| Flutter app drawing a 2D overhead plan | Godot 3D restaurant (`game/scripts/scene/`) built from the outlet's tables and stations, driven tick by tick by the sim | Players found the 2D plan did not feel like a game |
| Simulation in Dart (`packages/sim_core`) used directly by the app | The same simulation ported line for line to GDScript (`game/sim/parts/*.gdp` → `sim.gd`); the Dart package stays as the reference with its tests | Godot needs it in-engine; keeping Dart as the reference lets CI prove the port exact |
| Commands as Dart classes | Commands as dictionaries with the same field names (`{"type": "BuyRestaurant", "offerIndex": 2}`); `type_` where the Dart field was itself called `type` | No class per command in GDScript |
| Dart `List.sort` order | `game/sim/dsort.gd`, Dart's sort ported exactly | Ties must land in the same order or the random stream diverges |
| Kenney mini characters | Figures built in code (`person.gd`): adult proportions, faceless, outfits by role | The toy characters read as a children's game |
| No audio files | Synthesised music and ambience (`game/tools/make_audio.py`) next to the existing effect sounds | No licences to manage |

**Parity guarantee.** `packages/sim_core/tool/trace.dart` and `game/tools/trace.gd` play the
same scripted games; `game/tools/compare.py` compares full state every prep and close.
CI runs three of them (including the chain stage) and fails on any difference.
Sections 1–6 below describe the Flutter build and are kept for history.

---

## 1. Decisions that depart from doc 08

| Doc says | Built | Why |
|---|---|---|
| Flame `GameWidget` for the restaurant view | An animated overhead plan of the restaurant at night, drawn with a `CustomPainter` and a `Ticker` (`app/lib/ui/scene/`): steel stations with flames and steam, the pass under heat lamps, linen tables with candles, the entrance and the till, lit by a baked light layer (warm pools over tables, darker late in the evening). People are drawn from above (shoulders, hair or toque, no cartoon faces) and turn the way they walk; staff and customers walk along the aisles to wherever the simulation puts them, carry plates, show mood and patience bubbles; coins fly to the till, walk-outs leave in a puff, the light warms in the evening | No Flame dependency or image assets; the scene reads the same `ServiceState` the old tile grid did, and tapping a bubble or table sends the same commands. Preview in a browser with `flutter build web -t tool/preview_service.dart` |
| Riverpod `Notifier` | `ChangeNotifier` + `InheritedNotifier` (`GameScope`) | One controller, no extra package; same data flow (`send(Command)` → `sim.apply` → notify) |
| `strings_<locale>.json` for all text | English text inline in widgets and in content JSON (`name`, incident `title`/`text`/`label`); term cards in `data/terms_en.json` | Localisation is Phase 4 (task 4.5). Moving text to keys is mechanical once a second language is wanted |
| — | Web build keeps saves in memory | Only used for previews; phones use files with atomic rename |
| — | `deprecated_member_use` silenced in `app/analysis_options.yaml` | Flutter 3.50 deprecates `package:flutter/material.dart` in favour of the separate `material_ui` package; migrating is a small follow-up, not worth a new dependency mid-phase |
| Sound effects | Setting exists; no audio files yet; light haptics on queue / rush / treat | Doc 07 §7 assets are not drawn or recorded yet |

## 2. Spec gaps (`SPEC-GAP` in code) and what was chosen

| Where | Gap | Chosen |
|---|---|---|
| 02 §7.2 fatigue | +12 per worked day and −30 per day off nets +42 a week; everyone hit 100 in two weeks (40% slower, constant burnout) | Overnight recovery `FATIGUE_OVERNIGHT = 8`; doc 02 §7.2 updated; balance-log entry 13 |
| 02 §6.8 wait score | Whether the door wait counts toward `totalPatienceLimitTicks` | It does: a party's limit for `waitTable` is added on arrival (otherwise every door wait cost twice) |
| 02 §6.5 | A party for whom nothing on the menu can be cooked | They leave as a walk-out "waiting for food" |
| 02 §8.2d | Is a bill walk-out "lost"? | No — they paid (§6.3); lost = never seated + left before food |
| 04 §6 starting hygiene | Not given per tier | Excellent 90, Best 85, Good 75, Bad 62, Worst 52 (`START_HYGIENE`) |
| Staff limit | Not given | `MAX_STAFF = 16` |
| Objective rewards | Booked where? | Outside operating profit (like inherited debt), so a reward never hides a cost |
| Gas running low (05 #24) | "Set randomly, 5%/day" | `GAS_LOW_CHANCE = 0.05` rolled at prep |
| Skimming (05 #6) | Chance vs certainty | Certain: 3% of the day's sales while an undetected cashier with honesty < 40 works (doc 05 wording) |

## 3. Simplified incident options

All 41 catalogue incidents exist (plus two follow-ups, `inc_flood` and
`inc_licence_fine`). Some options are modelled more simply than the catalogue reads:

- `inc_competitor_opens` (b) price promotion: demand stays at ×1.0 and the discount is
  charged as half a day's sales, instead of a real −10% on prices for 14 days.
- `inc_poaching` (b) promise promotion: a 50% resignation follow-up after 28 days.
- `inc_day_off_request` (b): the extra busy shift in return is not scheduled.
- `inc_supplier_deal` (a): no penalty for missing the weekly minimum.
- `inc_licence_overdue` (b): one 50% fine after 7 days instead of 25% every week.
- `inc_tax_audit` (b): "lose your rest day" is −40 energy.
- `inc_critic_visit` (a): the owner is busy for a few ticks; their tasks are not auto-queued.
- `inc_rowdy_table` (b): the lost bill is a flat 40 coins.
- `inc_delivery_late` (a) and `inc_shortage_seasonal` (b) tell the player to open the
  order screen rather than opening it.

## 4. Balance (doc 06 §4)

Measured with `packages/sim_core/tool/balance.dart`; numbers and the bots' exact
behaviour are in `docs/balance-log.md` entry 13. Good tier, competent bot, is inside its
bands, and so are Excellent and Best. Bad and Worst were unwinnable at first and were
tuned in balance-log entry 14 (78% and 40% survival now). The *chores* band (60–80% survival) also fails: a bot that never hires or answers
cards loses staff it never replaces, and the per-tick service shows how fast that
empties a restaurant. Whether the band or the rules should move is a design decision
for the next tuning pass (task 0.22 continues).

## 5. Not done from the Phase 1 task list (doc 09)

- 1.15 sound; motion is reduced-motion aware but there are no audio files.
- 0.20 `explain` covers demand, rating, satisfaction, day profit, cash, staff happiness,
  cleanliness, energy, a dish's margin and company value. The "sum of factors equals
  the value" test exists implicitly for demand (the same function computes both) but not
  as a separate test per target.
- 0.21 the bot report prints survival, stage-2 week, walk-outs, profit and incident rate;
  no CSV yet.
- 1.17 device test pass and release-build checklist (`docs/release-checklist.md`) need a
  real phone. The release Android manifest has no INTERNET permission (debug/profile
  keep it for hot reload, as Flutter generates them).
- Playtest gate after Phase 1: not run. It is the next step, before Phase 2.

## 6. Phases 2–4 (added in the second pass)

Built: several outlets ticking in lockstep, owner travel and presence, managers (grades,
profiles, sub-skills, potential, prep duties, working the till, absence cover, requests,
coaching, learning, neglect, skimming and audit, stock/upkeep/people mastery), the outlet
market (takeovers at ×0.4) and building from scratch (site, size, fit-out), transfers,
promotion to manager, renovation, listing/selling/closing, crisis and the failing-outlet
situation, badges and chain perks, formats 1–3 (neighbourhood, high street, office
district with takeaway and delivery), Stage 4 (central kitchen, bulk contract) and
Stage 5 (second brand, franchising, ending — doc 13). Phase 4: Chinese, Mexican, Indian
and Mixed cuisines with three cuisine-specific situations each.

Simplifications and gaps:

| Where | Doc says | Built |
|---|---|---|
| Formats 4–8 (doc 11 §C) | Build only after format 3 is playtested | **Not built — doc 11 §E's own rule.** The market offers formats 1–3 |
| Manager day off | Not specified | Managers work every day the outlet opens (`dayOff = 7`) and do not gain fatigue |
| Manager traits (doc 02 §15.14) | Six traits | Not generated |
| Building from scratch (§15.9) | Choose each machine new / second-hand / leased; hire the team during the fit-out | Standard new kitchen for the cuisine; an opening crew is recruited automatically (the player can fire, hire and transfer) |
| Lease terms (§15.9) | 1 / 3 / 5-year terms with break fees | Medium terms only; closing costs 4 weeks' rent |
| Manager incident decisions (§15.4) | Success chances shifted by skill | Manager picks by stance (frugal / balanced / quality) within the spending limit; no chance shift |
| Phone penalty (§15.4) | −0.10 on chance effects | Not applied |
| Over-portioning under neglect (§15.5) | Extra units per recipe line | Not applied (slower work and less cleaning are) |
| Deputies, deals, supplier-relationship mastery (§15.16) | Mastery extras | Price negotiation, slower wear, crew development and retention are built; deputies and weekly deals are not |
| Loan interest | Per outlet | Booked against the first restaurant |
| Regional manager, brand reputation number | Stage 4 | Not built; the average rating is shown instead |
| Manager hiring rule (§15.10) | "Same conditions the competent bot uses" | Three cooks, two servers, one of everything else |

Balance of manager-run outlets (balance-log entry 18): an unvisited Veteran-run Good
outlet makes +2.8k a week with 9% losing weeks, which passes doc 06; a Trainee-level
manager loses 0.5k. The gap between them (3.4k) is still above doc 06's 1,000–2,500 band.
Either the band should widen or the weak-manager rules (rota mistakes, ordering error,
neglect) should soften further; that is a design call.

**Office-district outlets lose money even with a Veteran manager** (entry 18; owner-run not measured): lunch demand ×2.5
on a 14-table room, and takeaway at the till (doc 11 §C.1) is not built. Fix this before
offering the format to players.
