# Visual fix checklist (from the GRC-5 full-page review, 2026-11-18)

Apply to every module. Fix in the generators only; never hand-edit a .docx or .md.

## A. Diagrams
- [ ] A1. The picture is placed near the full 6.3 in column width, not shrunk to a narrow strip.
- [ ] A2. Text in the picture prints at 7 pt or larger (title text), measured from pixel width and placed width.
- [ ] A3. No arrow runs through a zone title or icon, and no label sits on a crossing line.
- [ ] A4. Edge numbers run in reading order (step by step), and the node list under the picture is not numbered.
- [ ] A5. Step pictures draw a frame only once something sits inside it, and a zone that is not added yet shows no title or icon.
- [ ] A6. Step pictures keep the same scale in every step (cropped rows are accounted for).
- [ ] A7. Icons, the key row and the lab-versus-production caption are kept.

## B. Page flow
- [ ] B1. Short code and output blocks (12 lines or fewer) stay on one page.
- [ ] B2. Long blocks split only away from their first and last three lines.
- [ ] B3. No page is left mostly blank because a block was kept whole (check contact sheets).
- [ ] B4. "Section 7. Terms" is collapsed in Word (owner's design); in a PDF export only the heading shows. Owner decision pending.

## C. Screenshots
- [ ] C1. The command line in each screenshot matches the command in the text.
- [ ] C2. No "<redacted>" in place of a normal file path (long lowercase paths are not secrets).
- [ ] C3. Where no saved capture matches the text, list the shot for the owner; do not edit the picture by hand.

## D. Text (read at full size)
- [ ] D1. Counts in prose match tables (for example "three questions" vs four rows).
- [ ] D2. Commands, numbers and table cells match the module content.

## E. After each change
- [ ] E1. `python validate.py <ID>` gives 0 errors.
- [ ] E2. `python render.py <ID>` succeeds (retry if OneDrive locks `modules/img/*.png`).
- [ ] E3. Export through Word, render pages with `python -I`, look at diagram pages at full size.
- [ ] E4. `cd lab && python -m pytest tests -q`: only the known failures (2 catalog tests, 9 `ai-*` state tests).
- [ ] E5. Back up the .docx (and check it for Word comments) before regenerating: `lab-workspace-backups-rollout-<date>/`.
- [ ] E6. Do not commit unless asked.
