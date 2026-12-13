---
name: phloem-notebook
description: Author or fix a Phloem cloud notebook (an analysis over a set of test runs, in the console) — its cells and how they react to each other, run sets and the run picker, lake SQL that the lake can run, Over time and X–Y charts, holes in the data, and cached answers. Use before writing or editing a notebook's text, or when asked to analyse many runs side by side.
metadata:
  author: phloem
  version: "0.2.0"
---

# Author an analysis notebook

> Available from Phloem 0.1.155 for the `phloem notebook` commands; the console and the MCP tools have it now.

Guide page: https://phloem.ai/docs/guides/analyse-runs-in-a-notebook/

A notebook is one text in percent format: cells, each opened by a header line
`# %% [kind] id=<name>`. The console runs it against the workspace's lake.

## Read and write it

| Do | CLI | MCP |
|---|---|---|
| find one | `phloem notebook list --search <words>` | `notebooks_list` |
| read it, with its rev and diagnostics | `phloem notebook get <notebook>` (`--text` for the text alone) | `notebook_get` |
| make one | `phloem notebook create --title <title> --file <file> --yes` | `notebook_create` |
| save a new text | `phloem notebook update <notebook> <file> --base-rev <rev> --base <file you started from> --yes` | `notebook_update` |

Always `get` before `update`, and pass the rev you read. A stale save is
merged per cell when you give `--base`, and refused otherwise. Confirm every
create and update with the person first.

## Cells: names in, names out

| Kind | Defines | Reads |
|---|---|---|
| `params` | each `name = …` line | names its calls take (`pick(runs, …)`) |
| `sql` | its id, as a table | `$name` placeholders; any cell id named as a table |
| `chart` | its id | its `from=<cell id>` (in the header) and its `runs="…"` |
| `markdown` | its id | `{name}` and `{cell.rows}` in its text |
| `python` | top-level names | names other cells define |

- A name two cells define is an error on both. A loop is an error on every
  cell in it.
- Running a cell runs what it needs first, then re-runs everything that reads
  it, in order.
- A control is a value: picking a run, changing a number or a chart's form
  rewrites the text and runs the cell. Typing is not a run: the cell shows
  "Edited · not run" until ⌘⏎ or ▶.
- A slow or costly cell can be manual: `run=manual` in its header (the cell's
  ⋯ menu, **Run only when I run it**). It shows "Inputs changed · runs on
  Run" instead of re-running.
- The page header has **Run stale (n)** and **Run all**. Python cells do not
  run yet ("Runs in a later version"): put the analysis in SQL.

## Runs: a run set, then a picker

```text
# %% [params] id=inputs
runs = run_set(project="pack line", sequence="cycle_test", outcome="passed", since="2026-11-01")
pair = pick(runs, value=["<run id>", "<run id>"])
limit = number(420, unit="psi")
```

- `run_set` takes `project`, `sequence`, `device`, `outcome`, `since`,
  `until` (a date, `2026-11-01`, or a date and time). It resolves to the
  newest runs that match.
- A SQL cell reads a set through its placeholders, never pasted ids:
  `$runs_from`, `$runs_to` (the window that holds every run),
  `$runs_ids`, `$runs_devices` (lists: `array_has($runs_ids, run_id)`). A bare
  `$runs` is refused.
- `pick(runs, value=[…])` is the run picker: the reader ticks runs, and its
  name binds `$pair_ids`, `$pair_devices`, `$pair_from`, `$pair_to`. Use it
  whenever a chart would otherwise draw too many runs.

## SQL the lake can run

One `SELECT` per cell, lake SQL (DataFusion). A cell that names another cell
reads it as a table.

- **Never use window functions** (`OVER`, `WINDOW`, `QUALIFY`; so no `LAG`,
  `LEAD`, `ROW_NUMBER`). They are refused (`window_held`): the lake cannot
  plan them safely today. The two patterns below answer the same questions.
- **Bucket, then aggregate.** A trend over many samples is
  `date_bin(INTERVAL '1 minute', event_time)` with `min`, `max`, `avg` and
  `count(*)` per bucket, `GROUP BY` the bucket (and the run). The count says
  where a bucket is thin.
- **Range-join to spans.** Per run or per step: join the samples to the span
  they fall in, `s.event_time >= span.start AND s.event_time < span.end`,
  then aggregate per span. A run's span is `runs.event_time` to
  `runs.end_time`. Marks, alerts and other spans are rows of `occurrences`
  (read its columns with `phloem reservoir describe occurrences` first).
  "The previous run" is a join on the earlier span, never `LAG`.
- Filter by time and device in the `WHERE` first. A cell answers its first
  5,000 rows (`row_count` says how many there were). More than 50,000 rows is
  refused: aggregate in SQL.
- No JSON functions: a JSON text column can be selected, not unpacked. One
  check across runs is a row of `trellis_measurements`.

## Charts

A chart cell is one call, with an optional `# title` line above it. Its
header's `from=` names the params cell whose run set it draws; `runs="…"`
narrows it to a picker's runs.

```text
# %% [chart] id=chamber from=inputs
# Chamber, each run from its start
overlay(channel="/rig/chamber", align="start", runs="pair")
```

- **Over time** (`overlay(…)`): each run drawn from its own start, time across
  as "since start". Use it to ask "did this run behave like the others".
- **X–Y** (`xy(x="…", y="…")`): one quantity against another, response
  against frequency. Each sweep is its own trace ("pass 1", "pass 2"): a pass
  ends where x falls back.
- Log axes: `y_scale="log"`, and `x_scale="log"` on X–Y (**lin | log** on the
  chart). A frequency axis is log, and so is a vacuum pressure.
- Past six runs, Over time folds into a median and a range and X–Y draws six
  sweeps; both say so and offer the picker. Choose the runs with
  `runs="<pick name>"` rather than leaving a band.
- A missing sample is a gap, never joined: the chart says "N of M samples
  missing · shown as gaps", and a run with no data is named "no data". Do not
  fill holes in SQL (no `COALESCE(x, 0)` on a reading).

## Cached answers

Opening a notebook shows each SQL cell's cached answer, from the last time
that exact text, those parameter values and those runs were asked. **Run all**
costs nothing for a cell whose answer is cached. **Try again** asks the lake
again. Say which answer you are reading: a cached one is the result of its
original run.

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

## Before you say it is done

1. `phloem notebook get <notebook>`: no diagnostics, and every cell has run
   (no "Not run", "Edited · not run" or "Waits on …").
2. Every chart answers one question, draws at most six runs, and says its
   units and its gaps. Every markdown value reads from a cell (`{name}`),
   never a number typed once.
3. State what was empty, what failed and what never answered as three
   different facts.
