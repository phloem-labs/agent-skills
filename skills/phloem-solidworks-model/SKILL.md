---
name: phloem-solidworks-model
description: Read and edit SolidWorks models through Phloem's SolidWorks connector — open documents, mass properties, dimensions, the feature tree and custom properties; change a dimension, rebuild, save, save as. Use when the user wants an assistant to inspect or change a part or assembly open in SolidWorks, or to set the connector up on their Windows computer.
metadata:
  author: phloem
  version: "0.2.0"
---

# Read and edit a SolidWorks model through Phloem

Phloem's **SolidWorks** connector runs under Phloem Computer on the Windows
computer that runs SolidWorks, and talks to that SolidWorks. Public guide:
https://phloem.ai/docs/guides/connect-solidworks/

Suggest a copy of the model for a first edit.

## 1. Set it up (the user does this, on the Windows computer)

1. Phloem Computer installed and signed in.
2. **Connectors** › search `solidworks` › **Install**.
3. Start SolidWorks, or tick **Start SolidWorks if it is not running**.
4. **Call timeout (seconds)**: `120` unless a big assembly rebuilds slower.
   **Save**, then **Test connection**. It shows the version, how many
   documents are open and which is active.

## 2. Find and call a function

The functions are typed: a closed input schema, an output schema, and an
effect, `read` or `write`. Find them by what they do, call them by id, through Phloem's MCP server:
`search` with `query: "solidworks dimension"`, then `call` with `id`,
`params` (an object) and, if needed, `connection`.

If the workspace has several SolidWorks connections, `call` refuses and lists
them: ask the user which one. Never guess it. A `write` call follows the
connection's change setting: it may wait for the user's approval in Phloem,
or be refused.

| id | effect | params | returns |
|---|---|---|---|
| `solidworks.documents.list` | read | — | `documents[]`: path, title, type, active, dirty, read_only, visible |
| `solidworks.document.open` | read | `path`, `configuration?`, `read_only=false` | the opened document |
| `solidworks.mass_properties.get` | read | `document?` | mass kg, volume m³, area m², density kg/m³, center of mass m, principal moments kg·m² |
| `solidworks.dimensions.list` | read | `document?`, `limit=500` | `dimensions[]`: name, value, unit, kind, driven |
| `solidworks.dimension.get` | read | `name`, `document?` | one dimension |
| `solidworks.features.list` | read | `document?`, `depth=1`, `limit=2000` | `features[]`: name, type, suppressed, children[] |
| `solidworks.custom_properties.get` | read | `document?`, `configuration=""` | `properties[]`: name, value, resolved |
| `solidworks.dimension.set` | write | `name`, `value`, `unit`, `document?`, `rebuild=true` | before, after, rebuild result |
| `solidworks.document.rebuild` | write | `document?`, `force=false` | ok |
| `solidworks.document.save` | write | `document?` | ok, warnings |
| `solidworks.document.save_as` | write | `path`, `document?`, `copy=false`, `overwrite=false` | ok, path, warnings |

`document` is an open document's full path or title; absent means the active
one. Dimensions read back in metres or radians; `dimension.set` takes a value
with its `unit`. A search hit carries the full signature: read it rather
than guess a param.

## 3. Rules for edits

- **Confirm every `write` call with the user first**: the dimension, the old
  and new value with units, and the document.
- Read before writing: `dimension.get` (or `dimensions.list`) to get the exact
  name (`D1@Sketch1`) and current value. A driven dimension cannot be set.
- `dimension.set` rebuilds and reads back. `set_refused` or `set_not_applied`
  means SolidWorks refused it or an equation put the old value back: report
  that, do not retry with a different value on your own.
- An edit is not saved until `document.save` or `document.save_as`. Ask before
  saving. Prefer `save_as` with `copy: true` to a new path for a first try.
  Never pass `overwrite: true` unless the user asked to replace that file.

## 4. Errors

| code | what to tell the user |
|---|---|
| `solidworks_absent` / `solidworks_not_running` | SolidWorks is not installed, or not running: start it or tick **Start SolidWorks if it is not running** |
| `solidworks_busy` / `solidworks_timeout` | a dialog in SolidWorks is waiting for a person; close it, then retry. The timed-out call still runs once it closes, so read back before retrying an edit |
| `no_active_document` / `document_not_open` | nothing is active, or no open document has that name: `documents.list` |
| `not_a_model` | a drawing; mass and dimensions need a part or assembly |
| `dimension_not_found` / `dimension_driven` | wrong name, or a reference dimension |
| `file_exists` / `file_not_found` / `open_failed` / `save_failed` / `never_saved` | file problems; each carries SolidWorks' reason |
| `bad_input` | the params did not match the schema; nothing ran |
