---
name: phloem-charts-and-dashboards
description: Make, fix or review saved charts and dashboards in the Phloem console (over the workspace's lake and run index) with the CLI or the MCP tools — verifying a chart before it is saved, choosing the chart kind for the question, units, comparing runs without an unreadable band, and drawing holes as gaps. Use before creating or changing any chart or dashboard in a Phloem workspace.
metadata:
  author: phloem
  version: "0.2.0"
---

# Charts and dashboards in the console

> Available from Phloem 0.1.155 for the `phloem chart` and `phloem dashboard` commands; the console and the MCP tools have it now.

Guide page: https://phloem.ai/docs/guides/design-charts-and-dashboards/

A chart is lake SQL plus a spec that says how its rows are drawn. A dashboard
is a set of charts with inputs every tile reads (a run, a window). Both re-run
each time they open.

## The commands

| Do | CLI | MCP |
|---|---|---|
| the vocabulary: kinds, marks, the rules a spec keeps | `phloem chart types [--kind K]` | `chart_types` |
| is it fit to show (nothing saved) | `phloem chart verify --sql … --spec … [--input …]`, or `phloem chart verify <chart>` | `chart_verify` |
| save a chart | `phloem chart create --name … --sql … --spec … [--input …] --yes` | `chart_create` |
| change one in place | `phloem chart update <chart> … --yes` | `chart_update` |
| its rows | `phloem chart run <chart> [--input NAME=VALUE]` | `chart_run` |
| make a dashboard with its charts | `phloem dashboard create --name … --chart <c> … [--input …] [--layout JSON] --yes` | `dashboard_create` |
| change one | `phloem dashboard update <dashboard> … --yes` | `dashboard_update` |
| what its inputs mean now | `phloem dashboard resolve <dashboard>` | `dashboard_resolve_inputs` |

Find before you make: `phloem chart list`, `phloem dashboard list --search …`
(`charts_list`, `dashboards_list`). Change a chart rather than making a second
one. Confirm every create, update and delete with the person first.

## A chart is refused until it has run

Saving runs the query first. A chart is refused unless it runs, returns rows,
and those rows have a column for every `ref` its spec names. `phloem chart
verify` asks the same question ahead of time and names what is wrong: the
query error, the zero rows, or the missing column. Verify every draft, fix
what it names, then create. Zero rows is an answer, not a chart: say what was
empty instead of saving it.

## Choose the encoding by the question

| The question | Kind |
|---|---|
| how a value moved over time | cartesian line, time on x from an epoch-ms column |
| did this run behave like the others | `overlay`: one row per sample with its run, aligned at each run's start |
| one value against another (response vs frequency) | cartesian with a numeric x, log axes where the quantity spans decades |
| counts per category | bars, the categories as a labels axis |
| how a reading spreads, and against its spec | `distribution` (one row per sample; never bin in SQL) |
| is the process stable | `control` |
| what state each thing was in, when | `timeline` |
| which few causes make most failures | `pareto` |
| how close each thing is to its limit | `bullet` |
| one number | stat, with its limits and a trend |
| what the numbers say | `note`, its values read from its own query |

Two measures in different units are two charts. There is no second y axis.

## Units, names, numbers

- Give the value its unit where the spec takes one (`phloem chart types
  --kind <k>` names the field), and name series by what they are: alias SQL
  columns to words (`AS "Chamber"`), never leave `f64` or a channel path as a
  legend.
- Keep a small value's digits (`3.2e-7`), label log axes as powers, and give
  time spans as `5m`, `1h 30m`.

## Comparing runs

- More than six runs on one chart is a band, not a comparison. `overlay` does
  this for you: the newest runs as lines, the rest as one median and range.
  For any other kind, limit the query to the runs that matter (the newest few,
  a run input the reader changes), or split by a fact with `"splitBy":
  "<column>"`.
- A test dashboard reads a `run` input (`--input run:run=newest,sequence=S`)
  so it shows the next run too. Never paste a run's id or times into SQL.

## Holes are gaps

Query the samples as they are. A missing sample must stay missing: never
`COALESCE` a reading to 0, never fill or interpolate in SQL. The chart
breaks the line at a gap and says how much is missing. A chart over a window
with no data says so. That is the answer, not a fault.

## Design rules

These hold for every dashboard, chart and notebook, whoever makes it. A rule
the device can check is checked: a Trellis dashboard's check answers
`T-DASH-UNIT`, `T-DASH-NAME`, `T-DASH-FIT`, `T-DASH-SERIES` and
`T-DASH-DEAD` as warnings. Clear every one before you call the work done.

1. **Every number carries its unit.** A value tile reads `4.2 bar`, never
   `4.2`. The unit comes from the channel's declaration; a count or a ratio is
   declared `plain`, on purpose. Never type a unit into a title to make up for
   a channel that has none.
2. **Names, not ids.** Titles, legends, notes and replies say what an
   engineer calls the thing: "Shroud, top", "Hottest thermocouple", "Shaker
   control". Never `tc1_c`, `hottest_thermocouple`, `shaker_control` or a
   channel path. An untitled panel is titled by its channel's name, so give a
   panel a title whenever that name is a code.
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
     limit as a band.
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
    number typed into a chart.
14. **Colour means status.** Red only for what needs attention now. No
    coloured backgrounds, no colour that is only decoration.

## Dashboards

- Order tiles as a reader asks: a note that says what matters, the numbers
  (stats with their limits), then trends and causes, then tables.
- More than about six tiles: group them in titled sections with `--layout`
  (`{"sections": [{"id": "sine", "title": "Sine survey"}], "row_height": 60,
  "tiles": [{"chart": "Resonance", "section": "sine", "w": 8}]}`). A tab is for
  a separate view, never for a long page.
- Name the same thing the same way in every tile's SQL (`device`, `sequence`,
  `channel`), so one filter and one pointer drive them all.
- Before you hand it over: every chart verifies, every tile has a title in
  words, and nothing reads `0.00` where the value is small.
