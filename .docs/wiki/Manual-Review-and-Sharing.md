# Manual: Review, Protection and Sharing

Notes and comments, tracking changes, version history, protecting a workbook, and sharing it with people on your network. Back to [[User-Manual]].

## Notes and comments

| Command | What it does |
| --- | --- |
| Review > Note (Insert > Note) | Adds, edits or deletes the note on the active cell. A red corner marks it; point at the cell to read it |
| Review > Comment (Insert > Comment) | Starts a comment thread on the cell. Type @ and a name to mention someone; tick the box to assign the comment to them |
| Review > Comments Panel | The side panel with comments, changes, version history, sharing and activity |
| Review > Inbox | Mentions, assigned comments, replies and changes to ranges you watch |
| Review > Notify Me of Changes | A notice in the Inbox when someone else changes a cell in the selected range |
| Review > Your Name... | The name FormCel uses for your notes, comments, edits and presence |

## Changes and versions

- **Review > Show Changes** lists who changed the active cell, the selection or the sheet, with the values before and after.
- **Review > Version History** lists saved versions of the workbook: name one, preview it or restore it. Restoring keeps the current share links, so a revoked link stays revoked.
- **Review > People and Chat** shows who has the workbook open and where their cursor is, and lets you chat with them.

## Proofing and accessibility

- **Review > Spelling...** (F7) checks the text cells of the selection, or the whole sheet, against the bundled English word list and your user dictionary (Preferences, Proofing).
- **Review > Check Accessibility** looks for merged cells, default sheet names, hard-to-read colours, missing alternative text and unnamed table headers. Alt Text (on the Chart Design, Format, Shape Format and Picture Format tabs) describes a chart, picture or shape for screen readers.

## Protection

| Command | What it does |
| --- | --- |
| Review > Protect Sheet... | Stops edits to locked cells, with an optional password and a list of allowed actions |
| Review > Protect Workbook... | Stops sheets being added, deleted, renamed or moved, with an optional password |
| Review > Lock Cells... | Marks cells locked or unlocked, and hides or shows their formulas while the sheet is protected |
| Review > Allow Edit Ranges... | Names ranges that only listed people can edit |
| Review > Mark as Final | Makes the workbook read-only with a banner, until someone chooses Edit anyway |
| File > Export > Excel Workbook with a Password | An `.xlsx` that asks for a password to open |

## Sharing on your network

**Review > Share...** (or File > Share...) opens Share, publish and embed:

1. Turn on sharing on your network (Preferences, Assistant and Services, Sharing on the local network).
2. Make a link that lets people view, comment or edit. A link for one sheet carries values, not formulas; a link for the whole workbook carries formulas.
3. Or Publish to the web: a sheet or the workbook as a web page or CSV, and copy an Embed code with gridlines, headers and range options.
4. See who opened each link, and Revoke a link to close it.

Sharing serves from your own computer on your network; nothing is uploaded to a service. Other people reach it only while FormCel is running and your computer is on the same network. A duplicated or imported workbook, and one made from a template, starts without the original's share links.

## Related

[[Manual-Files-and-Export]] · [[Manual-Settings]]
