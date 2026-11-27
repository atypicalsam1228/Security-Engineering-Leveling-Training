# Page review checklist (every page of every module, viewed one page at a time)

Look at each page picture at readable size. Tick a module only after every page was viewed.

## Each page
- [ ] P1. Page is not mostly blank (under half full) unless it is the last page of a section or the document.
- [ ] P2. No heading alone at the bottom of a page; no table, code block or picture split from the line that introduces it.
- [ ] P3. Tables fit the page width, no cut-off text, header row repeats on a split table.
- [ ] P4. Code and expected-output blocks: no line cut off at the right edge, no block split in a bad place.
- [ ] P5. No stray characters (boxes, "?" in place of symbols, raw markdown such as `**` or backticks, "None", "nan", "{...}").
- [ ] P6. Callouts (TIP, CHECKPOINT, WARNING) render with their labels and are not run together with the next text.

## Each diagram
- [ ] D1. Text in the picture is readable at page size (7 pt or more) and nothing is cut off.
- [ ] D2. No arrow runs through a zone title, icon or box; no label sits on a line or a border.
- [ ] D3. Arrow numbers run in reading order; the step picture matches its step (only parts added so far are drawn).
- [ ] D4. Caption and reading list match the picture (counts, names, arrow numbers).
- [ ] D5. Key row and the lab-versus-production caption are present.

## Each screenshot
- [ ] S1. The command line in the picture is the command in the text above it.
- [ ] S2. Nothing readable is hidden by `<redacted>` that is not a secret; nothing secret shows.
- [ ] S3. The same screenshot does not appear twice; it is not cut off or stretched.

## Text on the page
- [ ] T1. Counts in prose match tables and lists (for example "four questions" vs four rows).
- [ ] T2. Commands, flags, file names and numbers agree with each other and with the output shown.
- [ ] T3. No garbled or half-finished sentences, no dates already in the past (today is 2026-11-26).

## After each fix
- [ ] F1. Fix only in generator sources (content/<module>.py); never hand-edit .docx or .md.
- [ ] F2. `python render.py <ID>` then `python validate.py <ID>` gives 0 errors, 0 warnings.
- [ ] F3. Re-export and view the changed pages again.
- [ ] F4. Anything that needs a shared-file change (doc_builder.py, render.py, module_diagrams.py, diagram_fit.py, capture_png.py, pick_shots.py, tool_links.py, common_terms.py) is listed in the report, not edited.
