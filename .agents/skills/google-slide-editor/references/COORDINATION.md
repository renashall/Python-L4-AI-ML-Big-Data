# Coordinate the Slide Refresh

The parent agent owns the course plan, shared decisions, quality checks, and final report. Keep a working list of lesson numbers, verified deck links, survey status, editor identity, current phase, and outstanding issues.

## Store Markdown for Each Run

At the start of the run, resolve the repository root and capture the UTC start time once. Format it as `yyyy-MM-ddTHH-mm-ss.fffffffZ` (for example, `2026-12-25T19-14-37.1234567Z`). Use `.slide-editor-data/<start-timestamp>/` at the repository root as the run folder. Create it only when the first Markdown file needs to be saved.

Save every Markdown file created by the skill in that run folder, including `KNOWLEDGE.md`, `CHANGES.md`, and any plans or reports saved as Markdown. Reuse the same folder across lessons, handoffs, and resumed work on the same run. For any authorized Markdown output in a handoff, pass the absolute run-folder path to the assigned agent. The coordinator alone writes shared logs.

Before assigning work, read relevant `KNOWLEDGE.md` files from earlier runs for context. Preserve those files and write any new or revised findings in the current run folder.

## Set Up the Agents

Choose available agent roles suited to inspection or editing. Check that the harness supports fresh subagents with model `gpt-6.2-sol` and reasoning effort `high` for **both** roles. Use a fresh context for each new agent. In Codex, use `fork_turns="none"` with those explicit model and effort settings. Avoid roles with incompatible fixed settings. If the requested configuration is unavailable, report the blocker before substituting another model or doing delegated work yourself.

Give every agent a self-contained assignment with its role, skill path, relevant project instructions, exact deck links and lesson numbers, permitted actions, evidence required, and stopping point. Supply the user's constraints and relevant prior findings. Tell agents they share the workspace, must preserve others' work, and may not delegate or edit other lessons or shared logs.

Include the Work account email, authorized Test folder link, and verified deck IDs from the skill's scope check in every assignment. Require each agent using Drive to confirm its own connection. At each browser handoff, the incoming operator must verify the active account and target deck against the folder inventory before acting.

Include the absolute path of each assigned lesson workspace under the repository's `.local/` in every reviewer and editor handoff. Follow the skill's local slide storage rules yourself. Check returned download and artifact paths before using them or passing them to another agent.

## Distribute Evidence and Control Browser Use

Keep a single record of the current Browser Use operator, deck, and allowed action. Start with the coordinator. State the browser restriction in every assignment, including follow-ups. Deck links identify targets and confer no browser access.

1. **Prepare parallel work.** Use the Google Drive connector to list the authorized folder and match file IDs to lessons. Share read-only presentation data, slide IDs, thumbnails, and notes or skip status where available. For large decks or repeated inspection, export a PDF or PPTX to the assigned local workspace when permitted. Verify that a usable file exists before handing out its absolute path. A connector file reference alone is not a local copy.
2. **Resolve gaps.** Give each reviewer independent evidence. If an agent lacks the connector, supply the relevant material yourself. Never infer hidden-slide status or speaker notes from a PDF omission. Queue missing checks for the coordinator to perform sequentially with Browser Use. If the deck changed after export, refresh the affected evidence before relying on it.
3. **Hand off exclusively.** For live changes, finish all pending browser actions and stop using Chrome before granting the current editor exclusive Browser Use for one named deck and phase. Wait for the editor to finish all actions, report the save state, explicitly release Browser Use, and stop. Only then resume Chrome or grant another turn. If ownership is uncertain, pause browser work and confirm release with the same agent. Keep independent offline work moving.
4. **Keep control when necessary.** If the editor cannot use the plugin, retain control yourself and apply its precise edits and prepared assets through Browser Use. Send fresh post-edit evidence back to that editor. Never require two browser operators to inspect the same change.

## Survey All Ten Lessons Before Editing

At the start of an editing run, spawn four fresh read-only reviewers. Keep each group together when possible and run in waves if capacity is limited. For a review-only request, cover just the requested scope and return findings without starting editors.

| Reviewer | Lessons |
| --- | --- |
| A | 1, 2, 3 |
| B | 4, 5, 6 |
| C | 7, 8 |
| D | 9, 10 |

Give each reviewer this brief with its assigned decks. Reviewers may save local inspection copies in their assigned workspace. Leave live slides, course files, and shared logs unchanged.

> Use only read-only Drive data and supplied or locally saved evidence. Do not open Chrome or use Browser Use. Inspect the slide sequence and recurring layouts in each assigned lesson, including hidden slides. Compare the title, To Coach: Reminders, Notes to Coach, Sample Class Post, and other repeated sections. Check presence, order, visibility, outdated boilerplate, copied lesson details, formatting, spacing, image treatment, navigation, and readability. Identify good examples to reuse and intentional exceptions. Focus on shared patterns. Flag obvious content concerns for the later lesson pass. Return a per-lesson inventory, specific slide numbers or links, evidence, recommended fixes, and any uninspected items. Stop after reporting.

Wait for every report. Reconcile coverage against Lessons 1–10, including the separate purposes of Lessons 9 and 10. Follow up with the same reviewer for missing evidence. Respect narrower user access limits. Document inaccessible or ambiguous decks as gaps, never as reviewed. Resolve missing inputs that affect shared decisions before editing. Proceed with independently verifiable work when a gap does not affect it.

Compare the reports across groups yourself. Check representative slides and disagreements in Chrome. Agree on a working reference for each recurring layout using the course rules and verified examples. Record the common order, visibility, visual conventions, lesson-specific fields, and valid exceptions. A frequently repeated mistake is still a mistake. Turn these decisions into concrete checks for every editor. Finish this synthesis before issuing the first edit command.

## Direct One Editor per Lesson

Work through the requested lessons sequentially. Spawn **one new editor for each lesson**, separate from all survey reviewers and earlier editors. Use the same agent for every follow-up within that lesson, including corrections. A ten-lesson refresh normally uses four survey reviewers and ten distinct editors over the run. Release finished agents as capacity requires.

Send one command at a time. Include the shared checks, matching course files, lesson-specific findings, and exact scope. Wait for the response, inspect the evidence independently, and send the next instruction to that same agent. The coordinator handles these decisions without asking the user to approve routine steps.

1. **Plan.** Request a read-only slide-by-slide plan. Require current slide IDs, proposed edits, cells and PNGs, local output checks, recurring-slide changes, dependencies, and uncertainties. Check it against the actual deck, outline, and source files. Return omissions for correction before authorizing changes.
2. **Edit.** Specify the approved slides, changes, assets, and any permitted local work. Require the editor to follow the skill's lesson procedures, preserve unrelated edits, and stop after reporting saved changes, evidence, and blockers. Reserve shared source files for one owner, especially for Lessons 9 and 10. Inspect the changed slides, source differences, and rendered results yourself before issuing review instructions.
3. **Review.** Give the same editor fresh saved-deck views at presentation size and current visibility evidence through Drive or local copies. Check every example, recurring slide, and intentional skip. Request final slide references, source-to-image matches, output evidence, and remaining discrepancies. Have the editor report findings before making further changes. Keep browser control yourself for independent verification.
4. **Correct and verify.** Reopen the deck yourself. Compare the saved slides with the approved plan and actual code, captures, results, and shared checks. For each failure send the same editor the slide reference, observed problem, expected result, and how to verify it. Recheck after each correction and repeat review as needed. If progress is blocked, record exactly what remains. Never accept the editor's assertion alone as verification.

Close the lesson only after your checks pass. Carry confirmed findings into the next assignment. Keep blocked lessons open in the report and revisit affected earlier lessons if a new discovery changes their acceptance criteria. Use the original lesson editor for follow-ups when available. If that agent is no longer reachable, report the handoff gap before replacing it.

## Maintain Shared Knowledge

During authorized editing work, create `KNOWLEDGE.md` in the current run folder on the first verified reusable finding. Start with a descriptive title and a short purpose paragraph. Preserve existing entries and unrelated material. Review-only runs can propose entries in chat.

- After the survey and each lesson check, ask what another editor should know. Capture recurring mistakes across slides or lessons, reliable fixes for editing issues, and exceptions that prevent a bad correction. A useful verified workaround can be recorded on its first occurrence.
- Use a descriptive heading per issue. Describe the symptom, evidence by lesson and slide, the fix or unresolved question, how to check the result, and any exceptions. Distinguish observations from confirmed causes. Avoid private data and speculative rules.
- Merge repeated findings into the existing entry. Add new evidence, update stale advice, and note which earlier lessons need another check. Share relevant updates before the next command. For example, if replacement PNGs inherit a crop in several decks, document where clipping occurred and how to check both edges in presentation mode.
- Keep one-off progress in the lesson report. Record course code changes separately in `CHANGES.md` as required by the skill. Report any new or revised knowledge and unresolved coverage in the final summary.
