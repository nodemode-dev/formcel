# Manual: Formulas and Functions

Typing formulas, finding functions, naming things and checking how a result came about. Back to [[User-Manual]].

## Typing a formula

1. Click a cell and type `=`, then the formula, for example `=SUM(B2:B13)`.
2. While you type, Formula AutoComplete suggests function names and names; Tab takes a suggestion.
3. Click cells or drag over a range to put their reference into the formula.
4. Enter commits and moves down; Esc cancels.

Formulas recalculate as you edit through a kept dependency graph. References follow their data when rows, columns or sheets are inserted, deleted or renamed. Dynamic arrays spill into the cells beside them.

## Functions

FormCel has 438 functions: statistical, math and trigonometry, text, engineering, lookup and reference, financial, date and time, information, logical, database, cube and web functions, regular expressions, QUERY, GROUPBY, LET, LAMBDA and the LAMBDA helpers.

| Command | What it does |
| --- | --- |
| Formulas > Insert Function... (Shift+F3) | Search every function by name or category and fill in its arguments, with a preview of each value and the result |
| Formulas > Function Arguments... | The arguments of the function at the caret while you edit a formula |
| Home > AutoSum, Formulas > AutoSum | SUM (or Average, Count Numbers, Max, Min from its menu) of the numbers above or to the left |
| Formulas tab > Recently Used, More Functions | Function lists by category |
| Formulas tab > Array Formula | Enter the formula as an array formula |
| Insert > Python Cell (Ctrl+Alt+Shift+P) | A cell written in Python ([[Manual-Macros-and-Scripts]]) |

**Web functions and files.** Functions that fetch web pages or read files on this computer ask first, once per workbook. Web functions reach public addresses only. Data > Refresh All fetches them again.

**`=AI()`** asks the model provider set in Preferences, Assistant and Services ([[Manual-Assistant-and-Agents]]).

## Names

| Command | What it does |
| --- | --- |
| Formulas > Name Manager... (Ctrl+F3) | Create, edit, filter and delete names, set their scope and comments |
| Formulas > Create from Selection... (Ctrl+Shift+F3) | Name cells after the labels in the top row, left column, bottom row or right column |
| Formulas > Paste Name... (F3) | Paste a name into the formula you are editing, or list every name |
| Formulas > Apply Names... | Replace references in formulas with the names that point at them |
| Formulas > Named Functions... | Save a LAMBDA under a name, with a description and argument placeholders, or import named functions from another workbook |
| Name Box | Type a new name there with cells selected to name them |

## Checking formulas

| Command | What it does |
| --- | --- |
| Formulas > Trace Precedents | Arrows from the cells the formula reads; click again for the next level |
| Formulas > Trace Dependents | Arrows to the formulas that read the cell |
| Formulas > Remove Arrows | Takes the arrows off |
| Formulas > Evaluate Formula... | Steps through the formula one part at a time |
| Formulas > Watch Window | A panel of watched cells with their value and formula, kept current |
| Formulas > Error Checking..., Trace Error, Error Checking Options... | Finds and explains formula errors; Preferences, Formulas sets which rules run in the background |

## Calculation

| Command | What it does |
| --- | --- |
| Formulas > Calculate Now (F9) | Recalculate every open sheet |
| Formulas > Calculate Sheet (Shift+F9) | Recalculate the active sheet |
| Formulas > Full Calculation (Ctrl+Alt+F9) | Recalculate everything from the start |
| Formulas > Calculation Options... | Automatic, Automatic except for data tables, or Manual |
| Formulas > Iterative Calculation | Allow circular references, with a maximum of iterations and change (Preferences, Formulas) |
| Formulas > R1C1 Reference Style | Show references as R1C1 instead of A1 |
| Formulas tab > Rebuild Dependencies | Rebuild the dependency graph |

Preferences, Formulas also has Calculation threads (Use all processors).

## Related

[[Manual-Data-and-Analysis]] · [[Manual-Keyboard-Shortcuts]]
