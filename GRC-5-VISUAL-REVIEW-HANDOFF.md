# GRC-5 visual review: findings and hand-off

Written 2026-11-18 for the next instance. Subject: `modules/GRC-5-ContinuousMonitoring.docx` (39 pages when exported through Word; rendered 2026-11-12 16:50). The owner asked for a visual check of the whole document and its diagrams, then asked for this hand-off. **The owner also wants a full review with every page read at full size. That has not been done yet. It is part of your job (section 4).**

## 1. What was and was not checked

Done, by the previous instance:
- Exported the .docx to PDF through Word (COM), rendered all 39 pages to PNG, and looked at them as contact sheets of 8 pages each (60 dpi). That is enough to judge layout, white space, page breaks, table and block styling, and where images sit. It is not enough to read text.
- Looked at pages 3, 8 and 26 at 110 dpi.
- Looked at the source image `modules/img/GRC-5-diagram-1.png` at full size (2123 x 5440 px).
- Listed which pages carry images, and their placed size.

Not done:
- No page was read at full size. No typos, wording, command, number or table-cell check.
- Did not open the .docx in Word on screen, and did not test the hover text.
- Did not look at the other module diagrams, so the problems below may or may not repeat elsewhere. The code path is shared, so assume they do.
- The step images `GRC-5-step-2.png` to `GRC-5-step-5.png` and the screenshot images were seen only inside the pages, not at native size.

## 2. Findings

### 2.1 Diagrams (main problem)

**A. Diagrams print far too small (root cause found).** Pages 3, 8, 12, 18, 26 and 29 each carry one diagram placed at about 146 x 374 pt (about 2 x 5.2 inches), left-aligned in a 6-inch column, so two thirds of the line is empty. Source images are 2123 x 5360 to 5440 px (aspect about 1:2.5), so the text inside is about 3 pt on paper and unreadable. Cause: `generators/module_diagrams.py` `_width_for()` (about line 221) returns `min(MAX_WIDTH_IN, MAX_HEIGHT_IN * w / h)`, and `MAX_HEIGHT_IN = 5.2` (line 38). A very tall image is therefore shrunk to 5.2 inches high and about 2 inches wide. Zooming in Word works because the PNG is high resolution; printing does not.

**B. The master diagram is tall and tangled** (`modules/img/GRC-5-diagram-1.png`, page 3). The source in `generators/content/grc_5.py` says `rankdir: LR` (line 165) but the drawn result is a tall strip with the lab shell zone above the cluster zone. Specific problems seen at full size:
- Long curved edges from "Drift check script" and "Converter script" run down the left side, pass through the cluster boundary, and run close together ("1 Read by" and "2 Read by" look alike).
- The labels "4 Stored in", "5 Mounted" and "Saved as" sit on crossing lines; "Saved as" is partly covered by a line.
- The edge from "Measure script" crosses the "Lab cluster (your OpenShift cluster, in AWS)" title and its icon.
- The edge to "Policy reports" crosses the "Demo project" title.
- Edge numbers are not in reading order on the page (1 and 2 run beside each other; 3 is at the top; 4 to 7 are lower right).

**C. Step diagrams are mostly empty frames.** Example, page 8 (Step 1): a large empty "Lab shell" frame with only "Scope file" in it, a large empty "Build project" frame, and a small "Demo project" frame with "Policy reports". There are no edges. The line "thick lines and outlines are new" has little to point at. Later step diagrams (pages 12, 18, 26, 29) fill up, but still sit at the 2-inch size from finding A.

### 2.2 Page flow
- Many pages end with 15 to 30 percent blank space (tables and the diagram block are kept whole).
- Code blocks split across pages, away from their heading: `oc get policyreports ...` starts at the foot of page 8 and finishes on page 9; the long `convert_a.py` block runs over pages 14 and 15.
- Page 39 contains only the heading "Section 7. Terms". The terms are hover text in Word and the section is collapsed (`render.py` line 142, `b.h1(..., collapsed=True)`), so a PDF or print export gives an empty heading alone on the last page. The .md has no Section 7 at all.
- Terminal screenshots (pages 10, 17, 23, 28, 31, 33, 34) are placed at full column width, but the text inside is about 5 pt. Legible when zoomed, hard on paper.

### 2.3 What looks good
Consistent structure through all five steps and four tests. Shaded tables with bold first column, grey code blocks, green expected-output boxes, green checkpoints, blue takeaways, dotted hover underlines, and the heading sequence all read cleanly at overview size. Page 1 header table is correct (Module 27 of 32, about 60 minutes, `lab start grc-5`).

## 3. What to fix, in priority order

1. **Diagram size (finding A).** Do not simply raise `MAX_HEIGHT_IN`: a 1:2.5 image at 6.3 inches wide is 15.7 inches high and cannot fit a page. Change the diagram so it is wider than tall: lay it out left to right and keep zones side by side, or split the master diagram into two pictures (lab shell side and cluster side), or cap aspect ratio when drawing. Then check `_width_for()` yields close to the full 6.3 inch column.
2. **Tangled master diagram (B).** Reduce crossings: put the three scripts and the cluster side by side, route the "Read by" edges directly to the demo project, merge or drop edge labels that sit on lines, and keep edge numbers in reading order. Edit `generators/content/grc_5.py` (nodes, edges, zones) first; only change `module_diagrams.py` for fixes that apply to every module.
3. **Step diagrams (C).** Hide empty zone frames at a step (draw only zones that contain a node already shown at that step), so Step 1 shows a small clear picture instead of two empty frames.
4. **Terms heading (2.2).** Drop the empty heading from the PDF export, or print the terms as a short list when the section is collapsed.
5. **Page breaks (2.2).** Keep a code block with its heading (`keep_with_next` on the heading and the lead-in line) and avoid splitting short code blocks. Screenshot text size is optional.

## 4. Required full-size review (owner's request)

After the fixes, read **every page at full size**, one page at a time, not contact sheets:
1. Export: Word COM `Document.ExportAsFixedFormat(path, 17)` on a copy of the .docx (copy it out of OneDrive first). Export one module at a time: Windows memory was low in earlier sessions.
2. Render: PyMuPDF, `page.get_pixmap(dpi=110)` (about 935 x 1210 px per page; use higher for diagrams), run with `python -I`.
3. For each of the 39 pages record: text errors and typos, wording, wrong or missing command, number or table cell mismatches against the module content, diagram legibility, truncated or overlapping text, page break problems.
4. View `modules/img/GRC-5-diagram-1.png` and each `GRC-5-step-N.png` at native size, and each `GRC-5-shot-*.png`.
5. Walk the checklist in `MODULE-VERIFY-CHECKLIST.md` (items A to F) against the .md and the .docx.
6. Report findings per page. Do not report "looks fine" for a page you did not open at full size.

## 5. Rules and constraints (from the owner's notes and earlier sessions)

- Fix in generator sources only (`generators/content/grc_5.py`, `module_diagrams.py`, `render.py`, `doc_builder.py`). Do not hand-edit the .docx or .md.
- Check the .docx for Word comments and back up before regenerating (comments are wiped by a regenerate). Backups go under `lab-workspace-backups-rollout-<date>/` at the project root.
- `module_diagrams.py` and `doc_builder.py` are shared by all 32 modules. A change there changes every module: re-render at least four others (for example GRC-2, SDR-3, ARC-2, AID-3) and look at their diagram pages before you finish.
- Do not change the existing "on your own computer" wording in modules. The owner said to leave it. (ENG-0H is a separate hosted module and has its own opt-in lines.)
- Diagram icon system and key row: see memory note `project_diagram_icons.md`. Keep icons, the key row and the lab-versus-production caption.
- After edits: `cd generators && python validate.py GRC-5` (0 errors), `python render.py GRC-5`. OneDrive sometimes locks `modules/img/*.png`: retry the render for that module. Then `cd ../lab && python -m pytest tests -q`. Known unrelated failures: 11 tests about the new `ai-1`, `ai-2`, `ai-3` modules (catalog count 32 vs 29, missing `lab/states/ai-*`).
- Use forward slashes in bash commands. Keep answers to the owner short and in plain words.
- Do not commit unless asked. Before any `git add -A` check `git status`; there are untracked files that belong to the owner.

## 6. Not part of this hand-off

Separate work in the same session, still in progress: two hosted learner labs (`eng-l1`, `eng-l2`) are being built on AWS and a bastion is running. Do not touch them or run teardown. That work is tracked in `terraform/bastion/`, `lab/tests/test_cleanup_scripts.py` and the memory note `project_eng_hosted_lab_plan.md`.
