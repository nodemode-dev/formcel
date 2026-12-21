# Manual: The Workspace

The parts of the FormCel window and how to find your way around them. Back to [[User-Manual]].

## Home

Home is the first screen (View > Show Home at Launch turns that off). Its side panel has:

- **Start**: a greeting, New workbook, Open, Paste data (start a workbook from text you copied), and your recent workbooks.
- **Recent**: every workbook, newest first.
- **Templates**: finished workbooks with real data, formulas and charts, by category, with a search box. Your own templates (File > Save as Template...) appear here too.
- **Trash**: deleted workbooks. Restore one, or Delete for good (click again to confirm).
- **Claude Code**, **Chat** and **Terminal** open the terminal dock ([[Manual-Assistant-and-Agents]]).
- **Help** and **Preferences** at the bottom. With a workbook open, **Back to workbook** returns to it.

Drag the panel's edge to make it wider or narrower, double-click the edge to go back to the usual width, and use the arrow button on the edge to hide or show the panel.

Window > Home, or File > Close Workbook (Ctrl+W), saves and returns to Home.

## The ribbon

The ribbon holds the commands in tabs:

| Tab | Groups |
| --- | --- |
| Home | Clipboard, Font, Alignment, Number, Styles, Cells, Editing (AutoSum, Fill, Clear, Sort & Filter, Find & Select), Analysis |
| Insert | Tables, Illustrations, Charts, Sparklines, Filters, Links, Comments, Text, Controls, Symbols |
| Draw | Shapes, Objects, Pictures |
| Page Layout | Themes, Page Setup, Scale to Fit, Sheet Options |
| Formulas | Function Library, Defined Names, Formula Auditing, Calculation |
| Data | Get & Transform Data, Queries & Connections, Data Types, Sort & Filter, Data Tools, Forecast, Outline, Analysis |
| Review | Proofing, Accessibility, Insights, Comments, Notes, Changes, Protect, Share |
| View | Sheet View, Workbook Views, Show, Zoom, Window, Macros |
| Automate | Office Scripts, Python, Assistant |
| Developer | Code, Controls |
| Help | Help, Ribbon |

Tabs that appear for what you selected: **Table Design**, **PivotTable Analyze** and **Design** (PivotTables), **Chart Design** and **Format** (charts), **Shape Format**, **Picture Format**, and **Sparkline**.

- **Collapse Ribbon** (Help tab) hides the ribbon until you click a tab.
- **Customize Ribbon...** (View menu, or Preferences, Customize Ribbon) rearranges tabs, groups and commands.
- **Key tips**: press Alt to show letters on the tabs and buttons, then type them.
- On a phone-sized screen (under 600 px wide) the ribbon switches to its simplified form by itself.

## The Quick Access Toolbar and the menu bar

The Quick Access Toolbar keeps the commands you choose one click away; View > Customize Quick Access Toolbar... (or Preferences, Quick Access Toolbar) changes it.

The menu bar has File, Edit, View, Insert, Format, Data, Formulas, Review, Window and Help. On macOS it is the system menu bar at the top of the screen. On Windows and Linux FormCel draws its own titlebar with the menus, the workbook name, and minimise, maximise and close; on Linux, View > Use the Desktop's Titlebar switches to your desktop's titlebar with the menus in a row under it. A long menu scrolls and shows a small arrow pill at its foot while rows remain.

## Search

The **Search** box in the titlebar (Alt+Q) finds any command by a few letters of its name and runs it. Commands that sit in no menu, such as Dashboard view, are found here.

## The sheet

- **Name Box** (left of the formula bar): shows the active cell; type a cell, a range or a name and press Enter to go there. Edit > Find > Name Box puts the cursor in it.
- **Formula bar**: shows and edits the active cell. View > Formula Bar expands it to several lines with a drag handle, or folds it back.
- **Sheet tabs**: click to switch. Right-click a tab for Rename, Move left, Move right, Copy sheet, Move or copy..., Hide sheet, Ungroup sheets and Delete sheet. Insert > Sheet (Shift+F11) adds one.
- **Right-click a cell, row or column** for inserting and deleting rows, columns and cells, links, Clear contents, Paste special, hiding and unhiding, row height and column width, and grouping.

## The status bar

The status bar shows the mode (Ready, Enter, Edit, Point), Caps Lock and Num Lock, and for the selection the Average, Count, Numerical Count, Minimum, Maximum and Sum. Right-click it to choose which appear. At the right are the view buttons and the zoom slider. View > Status Bar hides it.

## Views and zoom

| Command | What it does |
| --- | --- |
| View > Normal, Page Layout, Page Break Preview | How the sheet is shown; Page Break Preview draws blue lines and page numbers where printed pages start |
| View > Freeze Panes, Freeze Top Row, Freeze First Column, Unfreeze Panes | Keep rows or columns in view while scrolling |
| View > Split | Panes that scroll on their own; drag a split bar to move it |
| View > Zoom In, Zoom Out, Zoom to 100% | The sheet's zoom, 50 to 200% |
| View > Interface Size > Zoom In, Zoom Out, Actual Size | The whole window's size, 50 to 200%, apart from the sheet's zoom |
| View > Timeline View | Lays out the rows of a range as cards on a time axis by their start and end dates, grouped by a column, with day, week, month, quarter and year zoom; choose a card to go to its row |
| Dashboard view (type it in the Search box) | The sheet without the ribbon, formula bar, headings, gridlines and tabs; charts, slicers and controls stay live. Esc returns. Kept per sheet |

## Related

[[Manual-Keyboard-Shortcuts]] · [[Manual-Settings]]
