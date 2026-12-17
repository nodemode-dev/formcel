# Manual: Data and Analysis

Sorting, filtering, tables, cleaning data, PivotTables, the Data Model, what-if tools, statistics, queries and databases. Back to [[User-Manual]].

## Sort and filter

| Command | What it does |
| --- | --- |
| Data > Sort A to Z, Sort Z to A | Sorts the selection, or the data around the active cell, by the active column |
| Data > Custom Sort... | Sort by several columns, each ascending or descending, with or without a header row |
| Data > AutoFilter (Ctrl+Shift+L) | Filter buttons on the header row; each opens sort, filter by condition and filter by values |
| Data > Clear Filter, Reapply Filter | Show every row again; run the filter again over new values |
| Data > Advanced Filter... | Filter with a criteria range, in place or copied elsewhere, unique records only if you want |
| Data > Filter Views... | Save the current filter as a named view and switch between views |
| Insert > Slicer... | A floating panel with a button per value of a filter column |

## Tables

**Insert > Table...** (Ctrl+T) turns the data around the active cell into a table with a header row, banded rows and filter buttons. With a cell in a table, the **Table Design** tab appears: Table Properties, Summarize with PivotTable, Remove Duplicates, Convert to Range, Insert Slicer, Column Type and Quick Styles. **Column Type** sets a column to text, number, date, dropdown or checkbox; an entry of another type asks before it is kept.

## Data tools

| Command | What it does |
| --- | --- |
| Data > Remove Duplicates... | Deletes rows that repeat the chosen columns, keeping the first, and says how many went |
| Data > Text to Columns... | Splits a column at a delimiter or at fixed positions |
| Data > Flash Fill (Ctrl+E) | Fills cells by following examples you typed; Automatically Flash Fill shows a grey suggestion as you type |
| Data > Data Validation... | Limits what can be typed, offers a dropdown, shows a message and an alert. Circle Invalid Data marks cells that break the rule |
| Data > Consolidate... | Combines ranges with sum, count, average, max or min, by position or by labels |
| Data > Trim Whitespace | Removes extra spaces |
| Data tab > Data Cleanup | Finds extra spaces, inconsistent case, numbers stored as text and duplicate rows, and fixes the ones you pick |
| Data > Group and Outline | Group Rows, Ungroup Rows, Group Columns, Ungroup Columns (up to 7 levels), Subtotal..., Auto Outline, Clear Outline |
| Insert tab > Controls > Checkbox | Cells that hold TRUE or FALSE; click or press Space to toggle |

## PivotTables

1. Click inside your data, then **Insert > PivotTable...**.
2. Pick a recommended layout, or place it on a new sheet or a chosen cell.
3. In **PivotTable Fields**, put fields in Rows, Columns, Values and Filters and choose how values are summarized and shown.

The **PivotTable Analyze** tab has Fields, Options, Refresh, Refresh All, PivotChart, Insert Slicer, and OLAP Tools: Convert to Formulas (for Data Model PivotTables). The **Design** tab has Report Layout, styles and conditional formatting. Preferences, Data sets the default layout and grand totals.

## The Data Model

**Data > Data Model...** opens the Data Model window: the tables added to the model, their relationships, calculated columns, measures, hierarchies and KPIs. Add to Data Model adds a table or a range with a header row; PivotTable from Data Model makes a PivotTable that reads it. Convert to Formulas replaces such a PivotTable with CUBEMEMBER, CUBEVALUE and CUBESET formulas.

## What-if and analysis

| Command | What it does |
| --- | --- |
| Data > What-If Analysis > Goal Seek... | Finds the input that gives the result you want, applied as one undo step |
| Data > What-If Analysis > Data Table... | A grid of results for one or two input cells |
| Data > What-If Analysis > Scenario Manager... | Named sets of input values, shown on the sheet or summarized on a new sheet |
| Data > What-If Analysis > Forecast Sheet... | A table of history and forecast with confidence bounds (FORECAST.ETS) on a new sheet |
| Data > Solver... | Maximizes, minimizes or hits a value of an objective cell by changing variable cells within constraints |
| Data > Data Analysis... | ANOVA, correlation, histogram, moving average, t-tests, random numbers, Descriptive Statistics, Regression and more, written to a new sheet |
| Data > Analyze Data | A panel of simple insights: totals, top values, trends and unusual numbers |

## Getting data

- **Data > Get Data...** (Data connections) imports web tables and builds queries from CSV, JSON, web tables, sheets and SQLite files. **Refresh All** fetches web functions and runs every saved query again.
- A query can refresh when the workbook opens or on a schedule (Preferences, Assistant and Services, Scheduled refresh); that reads files and the web only in a workbook you have allowed.
- **Data > Stocks** and **Currencies** turn cells into linked data types with live values; Data Providers sets where they come from.
- **Edit Links** lists links to other workbooks.

## Databases and data forms

A workbook can read a SQLite file with one SELECT, and save to it with one INSERT, UPDATE or DELETE, only after you allow that database for that workbook on this computer. A workbook from someone else asks again.

**Developer > Data Form** browses, adds, changes and deletes the records of a SQLite table one at a time, with Text Field, Date Field and Data Grid controls on the sheet.

## Related

[[Manual-Formulas]] · [[Manual-Charts-and-Objects]] · [[Manual-Macros-and-Scripts]]
