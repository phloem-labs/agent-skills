---
name: phloem-charts-and-dashboards
description: Build, fix or review a dashboard of saved charts in the Phloem console, end to end over Phloem's MCP tools or the phloem CLI — find the channels and runs, draft each chart's lake SQL with the safe patterns, verify it, choose the encoding the engineer reads (sine, thermal, checks, headlines), lay the dashboard out the way the console packs it, then run the dashboard's design check and clear every warning. Use before creating or changing any chart or dashboard in a Phloem workspace.
metadata:
  author: phloem
  version: "0.2.0"
---

# Build a dashboard that reads

> Available from Phloem 0.1.155 for the `phloem chart` and `phloem dashboard` commands and the `channels_list` and `dashboard_check` tools; the console and the other MCP tools have it now.

Guide page: https://phloem.ai/docs/guides/design-charts-and-dashboards/

A chart is lake SQL plus a spec that says how its rows are drawn. A dashboard
is a set of charts with inputs every tile reads (a run, a window), laid out in
sections. Both re-run each time they open, so a dashboard that reads a `run`
input shows the next run without anyone editing it.

Confirm every create, update and delete with the person first. Find before
you make (`charts_list`, `dashboards_list`; `phloem chart list`, `phloem
dashboard list --search …`), and change a chart rather than making a second
one.

## The tools for each step

| Step | MCP tool | CLI |
|---|---|---|
| 1. list the channels | `channels_list` | `phloem reservoir channels --like …` |
| 1. list the runs | `runs_list` | `phloem runs list --sequence …` |
| 1. read the system and its sequences | `trellis_systems`, `trellis_system` | `phloem trellis systems`, `phloem trellis system <system>` |
| 1. query a few rows | `reservoir_query` | `phloem reservoir query "SELECT …"` |
| 2. the chart vocabulary: kinds, marks, the rules a spec keeps | `chart_types` | `phloem chart types [--kind K]` |
| 3. is the draft fit to show (nothing saved) | `chart_verify` | `phloem chart verify --sql … --spec … --input run:run=newest,sequence=S` |
| 3. save the chart | `chart_create` | `phloem chart create --name … --sql … --spec … --input … --yes` |
| 3. change one in place | `chart_update` | `phloem chart update <chart> … --yes` |
| 3. its rows | `chart_run` | `phloem chart run <chart>` |
| 5. make the dashboard with its charts, input and layout | `dashboard_create` | `phloem dashboard create --name … --chart … --input … --layout JSON --yes` |
| 5. change it (the whole tile list) | `dashboard_update` | `phloem dashboard update <dashboard> --layout JSON --yes` |
| 5. read it back | `dashboard_get` | `phloem dashboard get <dashboard>` |
| 5. which run it shows now | `dashboard_resolve_inputs` | `phloem dashboard resolve <dashboard>` |
| 6. how it reads | `dashboard_check` | `phloem dashboard check <dashboard>` |

A layout is JSON: `{"sections": [{"id": "thermal", "title": "Thermal"}],
"tiles": [{"chart": "Thermocouples against the setpoint", "section":
"thermal", "w": 8, "h": 5}, {"chart": "Lowest chamber pressure", "section":
"thermal", "w": 4, "h": 2}]}`. Its `tiles` are the whole set, in reading
order.

## The steps: from a question to a dashboard that reads

Follow the steps in order. Each step names what to do; the table of tools
above says which tool does it on your surface.

### 1. Understand the question and the data

- Say the question the dashboard answers in one line ("did this thermal
  vacuum run hold every plateau, and what did the unit draw?"). Each section
  of the dashboard will answer one part of it.
- **List the channels** the question needs, by a path substring, and note
  each one's unit. A channel with no unit is a number you must name a unit
  for in the spec.
- **List the runs** of the sequence and pick the newest finished one to
  draft against. The dashboard will read a `run` input, so it follows the
  next run without anyone editing it.
- **Read the system** that ran it: its sequences and their step channel
  (`/systems/<system>/sequences/<sequence>/step`, a text value per step).
  Steps give you time spans to group by ("Cycle 1 · hot dwell").
- Query a few rows first, then chart the same SQL.

### 2. Draft each chart's SQL with the safe patterns

Every chart reads its run only through the input placeholders
`$run_device`, `$run_id`, `$run_from` and `$run_to`, never a run or a time
written in. Use these shapes; they stay fast on a long run and never need a
window function.

**A bucketed time series**, one row per bucket per channel, named in words.
Bucket by a power of two microseconds so a run gives a few thousand points
per line (`262144` ≈ 0.26 s, `1048576` ≈ 1 s, `4194304` ≈ 4 s, `67108864` ≈
67 s):

```sql
SELECT b / 1000 AS t_ms,
       CASE path WHEN '/chamber/setpoint_c' THEN 'Setpoint'
                 WHEN '/unit/tc1_c' THEN 'TC1 baseplate'
                 ELSE 'TC2 radiator' END AS channel,
       v AS temp_c
FROM (
  SELECT CAST(CAST(t_us AS BIGINT) / 67108864 AS BIGINT) * 67108864 AS b, path, avg(v) AS v
  FROM samples
  WHERE device_id = $run_device AND t_us >= $run_from AND t_us <= $run_to
    AND path IN ('/chamber/setpoint_c', '/unit/tc1_c', '/unit/tc2_c')
  GROUP BY b, path
)
ORDER BY t_ms, channel
```

Draw it with one series and `"splitBy": "channel"`. Use `max(v)` for a
pressure or a peak, `min(v)` and `max(v)` both for a range, `avg(v)` for a
level.

**Two quantities on one bucket** (power from volts and amps, a response
against the sweep frequency): pivot each into its own column with
`max(CASE WHEN path = '…' THEN v END)` in an outer `GROUP BY b`. Pivot only
quantities you combine or plot against each other. One quantity across many
channels is `splitBy`, never a column per channel.

**Step spans**, then a range-join. The step channel's first and last time per
step text is that step's span:

```sql
WITH steps AS (
  SELECT text AS step, CAST(min(event_time) AS BIGINT) AS s_from,
         CAST(max(event_time) AS BIGINT) AS s_to
  FROM scalars
  WHERE device_id = $run_device AND event_time >= $run_from AND event_time <= $run_to
    AND path = '/systems/<system>/sequences/<sequence>/step'
  GROUP BY text
), tc AS (
  SELECT CAST(CAST(t_us AS BIGINT) / 4194304 AS BIGINT) * 4194304 AS b, path,
         min(v) AS lo, max(v) AS hi
  FROM samples
  WHERE device_id = $run_device AND t_us >= $run_from AND t_us <= $run_to
    AND path IN ('/unit/tc1_c', '/unit/tc2_c')
  GROUP BY b, path
)
SELECT steps.step, min(steps.s_from) / 1000 AS from_ms,
       min(tc.lo) AS lowest_c, max(tc.hi) AS highest_c
FROM tc JOIN steps ON tc.b >= steps.s_from AND tc.b + 4194304 <= steps.s_to
GROUP BY steps.step
ORDER BY from_ms
```

A bucket counts toward a step only when it lies wholly inside it
(`b >= s_from AND b + width <= s_to`). A step text that repeats (two "hot
dwell" steps) folds into one span, so the sequence should name each step
once ("Cycle 1 · hot dwell").

**A headline**: one row, one aggregate (`min(lo) AS lowest_torr`), drawn as a
stat with its unit and its limit.

**The run's checks**: one row per check the run judged, with its value,
unit, limit and verdict:

```sql
SELECT step, name AS "check", f64 AS value, unit, limit_text AS "limit", margin, verdict
FROM trellis_measurements
WHERE device_id = $run_device AND run_id = $run_id AND item = 'check'
ORDER BY event_time, ordinal
```

**The run and its neighbours**: the `runs` table, the same system and
sequence as the picked run, newest first, run fields read as
`field_values['<key>']`.

Never use a window function (`LAG`, `LEAD`, `ROW_NUMBER() OVER`) in a
chart's SQL. It reads every raw sample in order, which is slow over a long
run, and notebooks refuse it. A state that changes over time is a bucketed
`max(v)` drawn as a line or a timeline from step spans. Never fill a hole:
no `COALESCE` to 0, no interpolation.

Name every column in words with its unit last: `temp_c`, `lowest_torr`,
`energy_wh`, `first_mode_hz`, `fastest_c_per_min`. The check reads the unit
from that last word.

### 3. Verify each chart before you save it

Ask whether the draft (its SQL, its spec, its `run` input) is fit to show.
Nothing is saved. Fix what it names (the query's error, zero rows, a column
the spec draws that the rows lack), then save the chart. Zero rows is an
answer: say what was empty instead of saving an empty chart.

### 4. Choose the encoding by the domain

| What the engineer reads | The chart |
|---|---|
| a sine survey | response (g, or g/g as transmissibility) against frequency (Hz), log on both axes (`xScale`, `yScale`), one line per survey with `splitBy`, the tolerance as a band (`bands`: `limit` for a constant, `envelope` over two columns for a profile) |
| random vibration | the Grms the run judged per level as bars against the tolerance envelope, and the control error (dB) against time with its ± band |
| a thermal plateau | temperatures against time with the setpoint as one of the lines, and a table of each plateau: lowest, highest, mean and spread per thermocouple |
| chamber vacuum | pressure against time on a log y axis, and a stat of the lowest pressure with the vacuum limit as its `limits` |
| the checks a run judged | a table: value, unit, limit, verdict, with `status` saying what each verdict means (pass ok, fail critical) |
| one headline number | a stat with its `unit` and the `limits` it reads against |
| margins to a shutdown or a limit | a table with the highest value, the limit, its unit and the headroom in percent, coloured by a state column |
| which runs, by whom | a table of runs with their outcome and run fields |

Two quantities in different units are two charts. There is no second y
axis.

### 5. Lay the dashboard out

The console packs every section so it has no holes. What you save is the
intent; the packer decides the rest:

- **Saved order is reading order.** Tiles are read by their saved row, then
  column. Put first what answers the question.
- **Saved widths are intent.** Of 12 columns: a hero chart 8 or 12, a
  supporting chart 6, a stat 2 to 4. Spare width in a row is shared out.
- **Tables and stats take what their content needs.** A table is never drawn
  narrower than its columns and never taller than its rows; a stat is its
  number's height. Do not size them to match a chart.
- **Stats pair beside figures.** A stat or a small table next to a tall
  chart stacks in the room beside it: save the chart at 8 and the stats at 4.
- **Sections group by question**, in the order a reader asks them: the
  runs, then the headline behaviour, then its causes, then the checks. More
  than about six tiles always gets sections. A tab is for a separate view,
  never for a long page.
- **Sentence case, with units.** "Chamber vacuum", "Thermocouples against
  the setpoint", "Lowest pressure (torr)" only when the unit is not in the
  spec. Never Title Case, never an id.

Make the dashboard with its charts, its `run` input and its layout in one
call. To change it, give the whole tile list again; read it back first.

### 6. Check how it reads, and fix every warning

Run the dashboard's design check. It answers warnings, never errors: a tile
that breaks one still draws, but it does not read.

| Warning | What it means | The fix |
|---|---|---|
| `unit` | a number with no unit | `unit` on a stat, `yUnit` on a chart, a unit as the last word of a table column |
| `name` | an id, a channel path or a Title Cased name a reader sees, or a legend that would show a column | name it in words, in sentence case; a `label` per series |
| `fit` | a name longer than its tile's title bar | say it shorter, widen the tile, or move the detail into the label |
| `series` | more than 6 lines on one chart | fold them into a median and a range, split the chart, or draw fewer |
| `limit` | a headline stat with no limit, or a verdict column in no colour | `limits` on the stat from what the run or system declares; `status` on the table saying what each verdict means |

It also says what it could not look at (`not_checked`), such as a split chart
with no kept result to count its lines. Run that chart, then check again.
Done is: every chart verified, no warning left, and the dashboard read back
once.

### Worked example: a thermal vacuum campaign

One run of a campaign sequence at a time, picked by a `run` input whose
default is the newest run of that sequence.

| Section | Tile (name) | Kind | Width × height |
|---|---|---|---|
| Runs | Campaign runs | table of runs: outcome, unit serial, run fields | 12 × 3 |
| Thermal | Thermocouples against the setpoint | line, `splitBy: channel`, `yUnit: °C`, at most 6 lines (split hot and cold sides, or fold the rest) | 12 × 5 |
| Thermal | Spread across the unit | line of hottest minus coldest, `yUnit: °C` | 6 × 4 |
| Thermal | Fastest ramp per step | bars per ramp step, `yUnit: °C/min`, a `limit` band at the qualified rate | 6 × 4 |
| Plateaus | Each plateau, per thermocouple | table: stabilisation_min, dwell_h, dwell_min_c, dwell_max_c, dwell_spread_c | 8 × 5 |
| Plateaus | Energy per step | table: energy_wh, mean_power_w, highest_power_w | 4 × 5 |
| Chamber vacuum | Chamber pressure | line, `yScale: log`, `yUnit: torr` | 6 × 4 |
| Chamber vacuum | Lowest chamber pressure | stat, `unit: torr`, `limits: {hi: <vacuum limit>}` | 4 × 4 |
| Chamber vacuum | Below the vacuum limit | stat, `unit: h`, `limits: {lo: <hours the test asks for>}` | 2 × 4 |
| Checks | Checks the run judged | table with `status` on verdict | 12 × 4 |

The plateau table is the step-span pattern over the thermocouples, kept to
the dwell steps (`WHERE step LIKE '%dwell'`). Energy per step is the
two-quantity pivot (`max(CASE … bus_v …) * max(CASE … bus_a …) AS power_w`)
range-joined to the step spans, summed as `sum(power_w) * <bucket seconds> /
3600 AS energy_wh`.

### Worked example: a vibration qualification

One acceptance run at a time: sine surveys before and after, random levels
between.

| Section | Tile (name) | Kind | Width × height |
|---|---|---|---|
| Runs | Acceptance runs | table of runs | 12 × 3 |
| Table control | Sweep frequency and random level | two-quantity line, `splitBy` none, a `label` per series | 6 × 4 |
| Table control | Control error | line, `yUnit: dB`, a `limit` band at ±1.5 dB | 6 × 4 |
| Table control | Grms per level | bars per level, `yUnit: g`, an `envelope` band over tolerance_lo and tolerance_hi | 6 × 4 |
| Table control | Peak acceleration | line, `splitBy: accelerometer`, `yUnit: g` | 6 × 4 |
| Signature | Transmissibility per survey | small multiples, one per accelerometer: response against sweep_hz, log on both axes, `splitBy: survey`, `yUnit: g/g` | 8 × 5 |
| Signature | First mode and its shift | table: first_mode_hz, peak_g_per_g, shift_from_pre_pct, allowed_lo_hz, allowed_hi_hz, verdict, with `status` | 4 × 3 |
| Signature | Highest response | stat, `unit: g/g`, `limits` from the survey's allowed peak | 4 × 2 |
| Margins | Shutdown headroom | table: highest, shuts_down_at, unit, headroom_pct, state, with `status` | 12 × 3 |
| Checks | Checks the run judged | table with `status` on verdict | 12 × 4 |

The transmissibility rows are the two-quantity pivot (the sweep frequency
and each response on one bucket, `262144` µs) range-joined to the step spans,
kept to the sine survey steps and to the sweep's sine mode. The first mode is
the frequency at each survey's highest response: `max()` per survey, joined
back to its bucket for the frequency, then the shift against the
pre-survey's, in percent.

## Comparing runs

More than six runs on one chart is a band, not a comparison. `overlay` does
this for you: the newest runs as lines, the rest as one median and range,
each run aligned at its own start. For any other kind, keep the query to the
runs that matter, or let the reader pick the run with the dashboard's `run`
input.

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
