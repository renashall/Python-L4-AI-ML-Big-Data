---
name: google-slide-editor
disable-model-invocation: true
description: Coordinate the Python Level 4 AI, ML and Big Data Google Slides review and refresh. Use for course-wide template checks, lesson deck edits, notebook screenshots, local results, coach slides, and sample class posts.
metadata:
  id: "c51cba8d878f93ff01051ac77fa09bfb"
---

# Google Slide Editor

Act as the **coordinator** on direct invocation. Before editing, run a read-only survey of all ten lessons with GPT-6.2 Sol High reviewers. Then direct one fresh GPT-6.2 Sol High editor per requested lesson through planning, editing, and review. Check the actual work yourself between commands.

If the coordinator assigned you a reviewer or editor role, follow only that assignment and the applicable slide instructions below. Start with **no browser access**. Do not spawn agents, take over coordination, write shared logs, or advance to the next phase yourself.

## Coordinate the Work

For a new run, capture its start time using the [Markdown output rules](references/COORDINATION.md#store-markdown-for-each-run). Establish scope and access below, then follow the [coordinator workflow](references/COORDINATION.md) before issuing any edit. Return to that workflow between assignments. An explicit review-only task ends with findings and leaves course files and live decks untouched.

All lesson code has changed. Apply the same detailed review to **every slide in every requested deck**, including hidden slides, exercises, recaps, and repeated examples. Lessons 1–3 may need more writing, but a polished later deck needs the same code and output checks. The initial template survey cannot satisfy the detailed lesson review.

Treat these cases as unfinished work even when the screenshot itself is correct.

| If you find… | Required edit |
| --- | --- |
| A visible “To Coach: Reminders” slide | Turn on **Skip slide** and verify the skipped indicator in the filmstrip. |
| A code image with no teaching context | Keep a verified current PNG, then add a concise heading and explain the step. For `model.fit(X, y)`, explain that training learns how features relate to labels. A training step may have no printed output. |
| A sample post copied from another lesson | Replace it with the full message students should read. Include only activities and next steps supported by this lesson. |

## Confirm the Deck and Scope

Use the **Work** profile (`lindim@lindimismaili.com`) for every Google Drive and Slides operation, including read-only checks, downloads, edits, and verification. This applies to the coordinator and every subagent. Respect the requested lessons and any narrower limits. A review request stays read-only.

Open the [authorized Test folder](https://drive.google.com/drive/u/1/folders/163R4bGHO3XoV3MlliNoXAhsAfz6A-F5R) directly or navigate through **Shared with me → Python 4 : Big Data → Test**. Match the final folder ID to the linked ID before listing or editing decks. Only existing lesson presentations directly in this Test folder are editable. Exclude the parent folder, sibling folders, and similarly named copies elsewhere.

- **Drive connector.** Select the Work connection by email from the available accounts and verify its profile before reading course files. Use that connection's current `link_id` on every call that accepts it. Never fall back to the default or personal account.
- **Browser Use.** Use the Work profile in Chrome and verify the active Google account email in Drive and Slides. The `/u/1/` segment is a session index and does not establish identity. Recheck after account switches, redirects, and browser handoffs.
- **Access mismatch.** If the account or folder cannot be confirmed, stop using that route. Use another verified Work route or verified local evidence within scope. Report the unresolved access issue and leave unverified decks untouched.

1. Prefer the verified Drive connector's folder listing, presentation data, slide thumbnails, and permitted exports for inspection. If unavailable, use verified local evidence or have the coordinator collect missing views through the Chrome workflow below.
2. Reconcile the folder inventory with the [course outline](../../../Materials/Course%20Outline.md). Distinguish the ten-lesson survey from the requested edit scope. Honor explicit limits on what may be inspected. Track missing or ambiguous decks. Confirm each presentation's identity, actual folder membership, and edit access before writing. A matching title, an external shortcut, or a link on a slide alone is insufficient.
3. Keep changes in the original deck. Preserve sharing, speaker notes, animations, and unrelated content. If a target is ambiguous or outside the folder, leave it untouched and report the issue. Never publish a class post or send a message.

## Use Chrome One Agent at a Time

All Chrome actions require the **Browser Use plugin**. This includes viewing, downloading, editing, and verification. Check that the plugin can operate Chrome before starting. Never substitute Computer Use or another browser automation method. If Browser Use is unavailable, continue through the Drive connector and local files where possible and report pending Chrome work.

- The coordinator controls a single Browser Use session for the entire task. Only one agent, including the coordinator, may use it at any moment, even across separate tabs, windows, profiles, or decks.
- Reviewers work in parallel through read-only Drive access and local copies. They never launch Browser Use. Send missing visual or visibility checks to the coordinator.
- Only the coordinator or the single active lesson editor with an explicit handoff may operate Chrome. Wait for confirmed release before switching operators. Never race a busy session or assume a timeout released it.

## Keep Local Slide Work in `.local/`

The coordinator, reviewers, and editors must keep local slide copies and assets under `.local/` at the repository root. Resolve the root before saving anything. Create a separate working folder per lesson and agent only when needed, for example `.local/google-slide-editor/lesson-02/reviewer-a/`.

- Save downloaded decks, PDFs, working copies, and other slide assets directly in the assigned folder. Select the destination before downloading and verify the saved path. If a tool forces a different location, use connector data or request an inspection from the current browser operator. Do not use the system Downloads folder or change global browser settings.
- Keep disposable screenshots, plots, previews, and helper files in a `.temp/` subfolder of that working folder. Remove only your own temporary artifacts after verification. Preserve existing files and avoid overwriting another agent's work.
- Keep course sources and standard notebook PNG exports in their established locations. Local slide copies are for inspection and preparation. Verify final edits in the original Google Slides deck.

## Map the Lesson Before Editing

Use the outline for lesson goals and tasks. Compare the deck with the matching files under `Materials/Code/Local/` and `Materials/Code/`. Match by number **and** topic. Lessons 9 and 10 share the final project notebook but have distinct teaching goals.

- Inspect the full slide list, including skips and notes. Use finished examples such as slides 4 or 6 where relevant and comparable slides in other lessons to identify the existing theme, typography, spacing, image layout, and recurring slide order. Treat their code as unverified.
- Make a working list by slide number or stable slide link. Record each example's purpose, notebook cell(s), current PNG(s), associated result, and action. Include repeated images, crops, examples split across slides, and missing explanations. Match by content even if cell order changed.
- Compare the teaching sequence with the current notebook. Add missing examples where needed and retire obsolete fragments. Account for relevant new cells without forcing every setup cell onto a slide. A repeated screenshot needs a check at each occurrence.
- Use the [course dataset repository](https://github.com/renashall/Python-L4-AI-ML-Big-Data) to verify published dataset links against the current code and exact filenames. Check local inputs under `Materials/Datasets/Lessons/` where applicable. Distinguish a local file path from the URL students use. Flag broken or unverified links.

## Refresh Code Screenshots

Use the current notebook for the student-facing code images. Start with the existing files under `.exports/code-block-captures/` and preserve the user's exports.

1. Follow [`capture-ipynb-code-block`](../capture-ipynb-code-block/SKILL.md) for folder naming and capture order. For example, Lesson 1 starts at `.exports/code-block-captures/lesson-1-machine-learning/code-block-1.png`. Map the Nth notebook code cell to `code-block-N.png`, counting setup and blank code cells from 1. Check the image against the actual cell text before placing it.
2. Resolve genuine source discrepancies using the code-change procedure below. For missing or stale PNGs from a current notebook, re-export that notebook with the capture skill and verify the resulting count and content. A stale slide alone requires no source edit.
3. Replace **every** outdated code image with the current export. Add missing screenshots. Keep an existing placement only after confirming it shows the current code in full at readable size. In Lesson 1, check the screenshots already placed and complete the unfinished slides with the purpose of the step and what students should observe.
4. Prefer replacing an image in place when its frame fits. Check inherited cropping after replacement. Preserve aspect ratio and indentation. Split long examples across matching layouts if needed. Update references to variables, datasets, steps, and results throughout the lesson.

## Capture Real Outputs Locally

Run the matching local Python script from the repository root with the project's Python environment, declared dependencies, and correct data. Inspect its inputs and side effects first. Use local execution for all results. The code capture skill renders source only.

- Reproduce the example shown on the slide. Record the input, relevant settings, and corresponding cell. For Lesson 1, enter a vehicle description and capture the prediction or unfamiliar-word message and both class probabilities from that same run.
- Export plots or diagrams directly from the running program when practical, or screenshot the relevant output window. For printed results, capture a clean terminal or output region showing the relevant lines and input. Keep axes, labels, units, legends, and any meaningful warnings visible. Exclude private paths, credentials, and unrelated windows.
- If needed, use a runner in the assigned working folder's `.temp/` subfolder to capture a figure before its window closes. Preserve the lesson's data and computation.
- Match the image and explanation to the same run, including results that vary between runs. Replace stale results and add missing ones. If execution fails or the result cannot be verified, flag the affected slide as unresolved. Never invent output or mark an old result current without evidence.

## Correct Course Code Only When Needed

Keep slide fixes in the deck whenever the source is already correct. If the course code needs a change, follow [`python-code-notebook-manager`](../python-code-notebook-manager/SKILL.md) before editing either file.

1. Edit the authoritative `Materials/Code/Local/<basename>.py` first. Test it with the relevant inputs. Preserve the converter's Colab directives.
2. Generate the matching `Materials/Code/<basename>.ipynb` from the tested script. Run the manager's conversion check and inspect the resulting cell order. Never patch the notebook independently.
3. Send the coordinator the lesson, files, reason, change, and verification, including any pending steps. The coordinator records every course code change in the current run’s `CHANGES.md`, creating it on the first change and preserving entries from the same run.
4. Re-export the affected notebook with the capture skill. Remap any renumbered cells, rerun affected outputs locally, and update every affected occurrence in scope. Flag affected decks outside the request for follow-up.

## Keep Recurring Slides Consistent

Use the established course design and wording patterns. Align recurring slides across lessons while preserving each lesson's teaching purpose.

| Slide | Check |
| --- | --- |
| Title | Match the lesson number, topic, course title, and layout to the outline and course theme. |
| To Coach: Reminders | Keep the slide skipped in presentation mode. Refresh shared reminders and remove obsolete setup steps. |
| Notes to Coach | Include relevant preparation, datasets, demo steps, likely pitfalls, and expected results. Check the existing coach-only visibility convention. |
| Sample Class Post | Write a ready-to-copy message in the course voice naming this lesson's activity, what students learned, and the actual next task or resources. Verify links and remove other lessons' details. |

Restore missing recurring slides using an appropriate existing layout. Check other repeated sections for matching labels, order, styling, and intended visibility. Preserve intentional differences. Never invent assignments, deadlines, or links.

## Verify and Report Each Lesson

Confirm Google Slides has saved the changes. Reopen or revisit the edited slides and inspect them at presentation size before moving on.

- Reconcile the working list with the final deck. Check all code images against the current cells, all results against the local runs, and explanations against both. Check for leftover images behind replacements, clipped lines, overlap, distortion, and unreadable text.
- Verify slide order, links, speaker notes, and visibility. Check each case in the opening table against the saved deck. A visible reminder, unexplained code-only slide, or generic class post prevents completion. Recheck slide numbers after insertions.
- Report the deck link and final slide numbers for replacements, additions, verified existing images, and unresolved items. Include local run results and any code changes. Keep incomplete lessons visibly open and continue with independent requested lessons. Claim course completion only when every requested deck and example is accounted for and verified.
