# Calculation Engine

The calculation engine is the Rust workspace in `engine/`. `formcel-core` owns the workbook model and every calculation rule: parsing, the dependency graph, recalculation, the 438 functions, number formats, conditional formats, validation, sorting and filtering, tables, PivotTables, the Data Model, what-if analysis and Solver. Two thin crates translate calls into it: `formcel-wasm` for the window and `formcel-py` for the engine process. Both builds must give the same answers, because they are the same code.

## Layout

| Path | What lives there |
| --- | --- |
| `engine/Cargo.toml` | Workspace, the shared version (`[workspace.package]`) and the size-tuned release profile |
| `engine/crates/formcel-core/src/lib.rs` | The `Workbook` type, edits, undo groups, insert and delete shifting, the recalculation pass |
| `engine/crates/formcel-core/src/formula.rs` | The lexer and parser, and `FUNCTIONS`, the list of function names |
| `engine/crates/formcel-core/src/graph.rs`, `engine/crates/formcel-core/src/calc.rs` | The dependency graph and the ordered evaluation |
| `engine/crates/formcel-core/src/eval.rs`, `engine/crates/formcel-core/src/eval/` | Evaluation and the function families: math, statistics, finance, database, cube, special functions |
| `engine/crates/formcel-core/src/fx_text.rs`, `fx_date.rs`, `fx_lookup.rs`, `fx_regex.rs`, `fx_query.rs`, `fx_group.rs` and the other `fx_*.rs` | Further function families: text, dates, lookups, regular expressions, QUERY, GROUPBY |
| `engine/crates/formcel-core/src/numfmt.rs`, `engine/crates/formcel-core/src/fmtcode.rs` | Number format codes and TEXT |
| `engine/crates/formcel-core/src/cf.rs`, `valid.rs`, `sort.rs`, `filter.rs`, `table.rs` | Conditional formatting, data validation, sorting, filters, tables |
| `engine/crates/formcel-core/src/pivot.rs` and `pivot_*.rs` | PivotTables, grouping, Show Values As, recommended layouts |
| `engine/crates/formcel-core/src/datamodel.rs`, `engine/crates/formcel-core/src/dax.rs`, `engine/crates/formcel-core/src/cube.rs` | The Data Model, measures and the CUBE functions |
| `engine/crates/formcel-core/src/whatif.rs` and `whatif_*.rs` | Goal Seek, Data Tables, Scenarios, Solver, sensitivity, the Analysis ToolPak tools |
| `engine/crates/formcel-core/src/datatools.rs`, `engine/crates/formcel-core/src/datatools/` | Find and Replace, Go To Special, outline, paste special, fill series |
| `engine/crates/formcel-core/src/wire.rs` | The JSON messages both wrappers speak |
| `engine/crates/formcel-wasm/src/lib.rs` | The WebAssembly exports |
| `engine/crates/formcel-py/src/lib.rs`, `engine/crates/formcel-py/pyproject.toml` | The Python module `formcel_engine` |
| `engine/build_wasm`, `engine/build_wasm.bat` | Builds the WebAssembly engine into frontend/public/engine (generated, not committed) |
| `engine/HASHOUT_LOG.md` | The reasons behind the engine code, and the open findings of each review |
| `docs/functions.json` | The function catalogue behind autocomplete and Insert Function |

## How it works

A workbook is a chunked cell store sized for 1,048,576 rows by 16,384 columns. An edit marks cells dirty; the recalculation pass evaluates the dirty cells and everything that depends on them in graph order, then re-runs volatile INDIRECT and OFFSET formulas against the committed values because they have no graph edge to their target. Inserts, deletes and renames shift references, names, validation and conditional-format areas so formulas keep pointing at the same data.

The window calls the WebAssembly build from `frontend/src/engine/worker.ts`, a Web Worker, through `frontend/src/engine/index.ts`. The engine process imports the Python build for file import and export, the REST API, queries and scripts. `backend/oc_install` builds it with `pip install ../engine/crates/formcel-py`; CI does the same.

## The contract

1. Every calculation rule lives in `formcel-core`. The wrappers only translate calls; a rule written in TypeScript or Python is a bug.
2. A new function goes into `FUNCTIONS` in `formula.rs` and into `docs/functions.json` in the same change, with the same name. `docs/functions.json` is generated in the planning sidecar like a lockfile and is not edited by hand.
3. Arithmetic on sizes and counts that come from formulas uses checked or saturating operations. A wrapped multiply that leads to a huge allocation aborts the process and cannot be caught (see the v0.41.0 entry in `engine/HASHOUT_LOG.md`).
4. Functions that iterate on user input carry a bound and return `#NUM!` past it.
5. Each edit is one undo group; a tool that changes many cells (Goal Seek, Remove Duplicates, Find and Replace) records one step.
6. After a Rust change rebuild both builds (`engine/build_wasm`, and `formcel-py` into the backend venv) before testing.

## Gotchas

- Numbers compare at 15 significant digits since v0.41.1, so `=0.1+0.2=0.3` is TRUE; 16-digit integers that differ only in the last digit compare equal.
- Open items listed in `engine/HASHOUT_LOG.md` after v0.41.1: defined names have no undo step, number to text never uses scientific notation, formula nesting depth is not capped (a formula nested about 200,000 levels deep still crashes the engine; the window recovers).
- The engine log's "Current build version" line is older than the release; the version that counts is `engine/Cargo.toml`.

## Related

[[Architecture]] · [[Engine-Process]] · [[Window]] · [[Manual-Formulas]]
