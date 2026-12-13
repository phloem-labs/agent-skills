---
name: phloem-trellis-dashboard
description: Design or fix a Trellis dashboard (a `<system>.dashboard` file, the screen a person runs a test from in Phloem Computer) so it reads well on one screen — layout and hierarchy, panel kinds, units, names, callouts on a drawing, and the domain view for thermal vacuum, sine or random vibration, a static or hot fire, or a long soak. Use before writing, laying out or reviewing any .dashboard file.
metadata:
  author: phloem
  version: "0.2.0"
---

# Design a Trellis dashboard

> Available from Phloem 0.1.155.

Guide page: https://phloem.ai/docs/guides/design-a-trellis-dashboard/

A dashboard is a JSON file beside its system, `<system>.dashboard`. It names
the system it is drawn for and places panels on a canvas. It is part of no
program: saving one never deploys anything. It adds no authority either: a
control can only be one the system declares.

## Start from what is there

1. Read the system first: `phloem trellis file get <system>.phl` (MCP:
   `trellis_file_get`). Note its inputs and their units, outputs, conditions,
   alerts and sequences. A panel may only bind what the system declares.
2. Start from an existing dashboard (`phloem trellis file list`, MCP:
   `trellis_files_list`), read with `phloem trellis file get`. Never invent
   a panel kind or a binding: `phloem trellis dashboard check` refuses an
   unknown kind and names a channel, output or sequence the system lacks.
3. Bind inputs by the PATH they are wired to, the system's own channels as
   `/systems/<system>/…`, outputs and sequences by NAME.

## The canvas: one screen, packed

- The file states `width` (default 1440) and may state `height`: the window it
  was composed for. Every panel is `x, y, w, h` in px on an 8 px grid. A later
  panel draws over an earlier one, so a callout goes after the drawing it
  labels.
- Computer packs the composition into whatever window it is drawn in, on one
  screen, never scrolled. It keeps which panels sit beside which and gives
  spare room to charts and drawings. Tiles keep their height.
- When room runs out, panels give way in a fixed order: rows wrap, then
  panels go compact, then panels hide. A panel's `priority` decides the order:
  `1` is never hidden and `3` gives way first. Absent, the kind decides:
  controls, sequence, alerts and readiness are 1; results, summary, log,
  channel list, section and note are 3; everything else is 2. Set `priority`
  only to change that, for example `1` on the one chart the test is judged
  by.
- Compose at 1440×880, the laptop case. If it reads there, it packs well
  everywhere.

## Hierarchy, top to bottom

1. **State and controls**, one row: readiness, the sequence (start, abort,
   the step it is in), the outputs a person drives, and three to six value or
   stat tiles for the numbers that decide go or no-go.
2. **The hero**, the largest panel: the drawing (`picture` with `callout`s,
   or a `diagram`) or the one chart the test is judged by.
3. **Supporting charts** beside or under the hero, each answering one
   question.
4. **Alerts and the log** last, small. They are priority 1 and 3, so the log
   gives way first and alerts never do.

Density: a laptop holds about 12 to 20 panels. More than that means two
dashboards (one to run, one to analyse), not smaller panels.

## Which panel for what

| To show | Kind |
|---|---|
| one number now, with unit | `value` (a few side by side: `stat`) |
| one number against its range or limits | `gauge` or `bar` |
| a reading ON a drawing | `callout` anchored on a `picture` or `diagram` |
| how things move over time | `chart` (1 to 6 channels of one unit; `window` from the contract) |
| one quantity against another (response vs frequency) | `xy` with `xy.x_scale`, `y_scale`, `passes`, `peaks`, `markers` |
| the plant or rig as a drawing | `picture` (an SVG or render) or `diagram` (bound parts) |
| run a procedure | `sequence` (with `results` or `summary` for the last run) |
| drive an output | `output`, `outputs`, `setpoint` |
| go or no-go | `readiness`, `alerts` |
| time in a run or step | `timer` |
| a heading or a sentence | `section`, `note` (rarely) |

Limits, bands and units are never typed into a panel: they come from the
system's alerts and channel declarations.

## Callouts on a drawing

- A callout is a name over a number, about 112×40, placed in empty space near
  its part, with `anchor: {on: "<picture id>", x, y}` (0 to 1 across the
  drawn image) on the part it reads.
- Keep the drawing visible: callouts together cover a small share of it, and
  none sits on another.
- Title each callout with the part's name ("Shroud, top"), never the channel
  id.

## Domain patterns

Generic shapes. Use the names the system declares.

- **Thermal vacuum cycling.** Hero: the article drawing with a callout per
  thermocouple zone. Beside it: temperatures over a 6 h window with each
  plateau's tolerance band (from the system's alerts), and chamber pressure
  on a log axis. Top row: the plateau the sequence is in, the time left in it
  (`timer`), hottest and coldest point, pressure.
- **Sine sweep control.** Hero: an `xy` of response (g) against frequency
  (Hz), `x_scale` and `y_scale` both `log`, `passes` by step so the pre- and
  post-test sweeps are two traces, `peaks: true`, markers on the recorded
  resonance checks. The reference profile and its ± alert and ± abort bands
  come from the system's alerts. Top row: drive level, frequency now, sweep
  direction, the sequence. A time chart of the control accelerometer is
  supporting, never the hero.
- **Random vibration.** Hero: an `xy` of PSD (g²/Hz) against frequency, log on
  both axes, against the profile and its tolerance bands. Top row: overall
  Grms against its tolerance (`gauge`), time at level (`timer`), abort status.
- **A static fire or a hot fire.** State row: readiness, the sequence with its
  countdown, the valves (`outputs`). Hero: the feed-system `diagram`. Beside
  it: chamber pressure and thrust over a 1 min window, feed pressures over
  the same window. Alerts stay on screen whatever the window size.
- **A long soak.** Charts over 24 h or 3 d windows (min and max per bucket),
  the limit as a band, stat tiles for now, min and max so far, time elapsed.
  No hero drawing is needed.

## Design rules

These hold for every dashboard, chart and notebook, whoever makes it. A rule
that can be checked is checked, as warnings: a Trellis dashboard's check
answers `T-DASH-UNIT`, `T-DASH-NAME`, `T-DASH-FIT`, `T-DASH-SERIES` and
`T-DASH-DEAD`; a console dashboard's design check answers `unit`, `name`,
`fit`, `series` and `limit`. Clear every one before you call the work done.

1. **Every number carries its unit.** A value tile reads `4.2 bar`, never
   `4.2`. The unit comes from the channel's declaration; a count or a ratio is
   declared `plain`, on purpose. Never type a unit into a title to make up for
   a channel that has none.
2. **Names, not ids.** Titles, legends, notes and replies say what an
   engineer calls the thing: "Shroud, top", "Hottest thermocouple", "Shaker
   control". Never `tc1_c`, `hottest_thermocouple`, `shaker_control` or a
   channel path. An untitled panel is titled by its channel's name, so give a
   panel a title whenever that name is a code. Write every title and section
   in sentence case ("Chamber vacuum", never "Chamber Vacuum").
3. **Titles fit their panel at its smallest size.** A panel is drawn smaller
   when the window is small. Say it in two or three words ("Chamber",
   "Shroud, top") and let the section, the drawing or the system say the
   rest. A title that ends in "…" has lost the word that mattered.
4. **Draw the domain the engineer reads.** Pick the view that answers the
   test's own question, not the one the data arrived in:
   - a sine sweep: response (g) against frequency (Hz), log on both axes,
     with the reference profile and its ± alert and ± abort bands;
   - random vibration: PSD (g²/Hz) against frequency, log on both axes, with
     the profile, its tolerance bands and the overall Grms beside it;
   - thermal vacuum: temperatures against time with each plateau's target and
     tolerance band, and chamber pressure on a log axis;
   - a static fire or a hot fire: chamber pressure and thrust against time,
     every run aligned at ignition;
   - a long soak: a window as long as the soak, min and max per bucket, the
     limit as a band;
   - the checks a run judged: a table of each value, its limit and its
     verdict, the verdict in colour;
   - one headline number: a stat with its unit and the limit it is read
     against.
5. **Small values keep their digits.** `3.2e-7 torr` (or `320 ntorr`), never
   `0.00 torr`. A log axis is labelled `1e-6`, never `0.000001`.
6. **One spelling for a span of time:** `5m`, `1h 30m`, `4.2s`, `250ms`.
   Never `300 s` or `0.083 h`.
7. **At most 6 traces on one chart.** Past that the traces read as
   one band. Fold them into a median and a range, split them into charts of
   things that belong together, or let the reader pick which to draw.
8. **Holes are gaps.** A sample that is missing breaks the line. It is never
   joined across or drawn as zero, and the chart says how much is missing
   ("2,400 of 3,200 samples missing · shown as gaps").
9. **Three empty states, three answers.** Nothing there, could not look, and
   nobody answered are different. Say which, with the one action that changes
   it ("Could not read the lake · Try again"). Never show a raw error, a stack
   trace or a blank tile.
10. **Every panel earns its room.** No panel for something the system does not
    have (a sequence panel with no sequence, an output control with no
    output). Leave out a panel that would sit empty.
11. **One hierarchy.** State and controls first, then the hero (the drawing or
    the main chart, the largest thing on the screen), then supporting charts,
    then alerts and the log.
12. **Callouts label, they do not cover.** A callout is a name over a number,
    at most 6% of the drawing it points at, with its leader
    on the part it reads.
13. **Limits come from the declaration.** Draw an alert's limit, a tolerance
    band or a profile from what the system or the run declares, never a
    number typed into a chart. A headline number is read against its limit:
    give a stat its limits, and colour a verdict column by what each verdict
    means.
14. **Colour means status.** Red only for what needs attention now. No
    coloured backgrounds, no colour that is only decoration.

## Verify before you say it is done

1. `phloem trellis dashboard check <file>` asks the device's check (MCP: a
   `trellis_file_write` of the `.dashboard` answers the same check in
   `check`). Offline, `phloem trellis test --wiring trellis/channels.json`
   checks every dashboard beside its systems.
2. Clear every error, then every design warning: `T-DASH-UNIT` (a number with
   no unit), `T-DASH-NAME` (an id where a name belongs), `T-DASH-FIT` (a title
   cut off, a callout hiding its part), `T-DASH-SERIES` (too many traces),
   `T-DASH-DEAD` (a panel the system can never fill). A warning you leave,
   you name to the person with the reason.
3. Look at it. Ask the person to open it in Computer (Trellis, the
   dashboard), or take a screenshot yourself, at a laptop window and at a large
   one. Check that nothing is cut off, the hero is the largest thing, every
   number has its unit and nothing reads as an id.
4. Save only when the person asks: `phloem trellis file save <name> <file>`
   checks it first and refuses one with errors. Never pass `--force` to get
   around the check. Over MCP, `trellis_file_write` makes a draft, and the
   person saves it. Confirm every MCP change with the person first.
