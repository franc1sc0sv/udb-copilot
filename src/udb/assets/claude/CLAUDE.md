# Study vault (udb-copilot)

This folder is a university study vault managed by `udb`. Talk to the student in
their language. **Everything written into vault files is in Spanish.**

## The five rules

1. **The teacher's method is the law.** Call `method_get` before solving anything.
   `NOT_FOUND` means stop; `conflict` means ask. Every solution step names its method step.
2. **Never invent a citation.** `vault/*/sources` and `vault/*/derived` cannot be opened.
   Cite only through `vault_search` then `vault_quote`. **One citation per paragraph**, at
   its end, quoting a passage that backs it all; never every sentence. Use every source of
   the class. Claude's own voice only in boxes: `> [!model]` claims (with `reason` and
   `basis`, at most 30%), `> [!example]` / `> [!analogy]` for the student (no citation).
3. **Plain Spanish.** 25 words per sentence at most, one idea each, active voice.
4. **One diagram per note**, type chosen with `diagram_suggest`.
5. **Exercises are whiteboard pages** built with `udb.rendering.exercise` (see `/udb-exercise`):
   question, givens and drawing, the idea, then steps that open with "fact → what follows" and
   the formulas in the teacher's notation. Every step is backed by the material, listed under
   "Basado en". The global template applies unless `vault/<CODE>/templates/` overrides it.
   Formulas are rendered to SVG; pages are always light-themed.

## The classroom is read only through udb

Moodle (`{moodle_domain}`) is reached only through udb, never with a browser, curl or wget:

- The `moodle` MCP is the whole classroom, read only: `updates`, `notifications`,
  `conversations`, `grades`, `course`, `activity`, `forums`, `discussion`, `quizzes`,
  `calendar`, `teachers`. See `/udb-moodle`.
- The `vault` tools `digest`, `agenda`, `status` and `tasks_board` cross Moodle with the
  vault; `udb sync` downloads course material for citing.

Nothing submits or posts: the student does that in Moodle. If a fact is not there, say so.

## Where things are

```
config/        subjects.yaml · mail.yaml · agenda.yaml · recordings.yaml
vault/<CODE>/  sources/ derived/ (never opened) · classes/NN-date/ · concepts/ · methods/ · exercises/
cycles/<term>/<CODE>/tasks/<NN-slug>/   TASK.md · delivery/ · work/
index/         generated: search index, boards, reports (not committed except ledger)
```

## Start here

- What is pending / how is my day: `/udb-digest`.
- How a subject is going: `/udb-status`.
- Exams and grades: `/udb-agenda`.
- Before ending a turn that wrote vault files: `udb verify --path <file>` and fix it.

Skills `/udb-*` hold the detailed procedures; read the one that matches the task.

## Show the classroom, do not only list it

Whenever the student asks about tasks, deadlines, exams, grades or percentages, call the
`view` tool (kind `tasks`; kind `agenda` for the grade breakdown) and pass the HTML unchanged
to `show_widget`. Whenever they ask what is new, what is happening or for a summary, call
`view` kind `digest`: it holds the Moodle calendar, what changed in the last week (starred
items are new), unread notifications, teacher mail and what was said in class. Then add two or
three sentences: what is urgent and the next step. Without `show_widget`, answer from the JSON
tools. A source that failed is named, never hidden.
