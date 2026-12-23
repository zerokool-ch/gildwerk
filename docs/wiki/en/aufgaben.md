---
titel: Tasks
thema: projekt
reihenfolge: 6
kurz: Decisions, review items and questions with images and the related report – assigned to people or team roles, with a notification in the bell.
stichworte: tasks, checklist, tick off, points, does not work, to-do, decision, review, question, assign, assignee, team role, my tasks, counter, images, image viewer, multiple choice, save and continue, waiting for Claude
---
**Tasks** are questions, decisions and to-dos for people on the team – small things a person has to decide or check – often raised by an AI agent or by the
[Overall picture](gesamtbild). Every task can be assigned to a **person** or a **team role**.

![The tasks: the list by group on the left, the selected task with bug card and image on the right](bild:aufgaben)


> [!NOTE]
> **Tasks or AI jobs?** Tasks are for people (questions, decisions, to-dos). Work packages for AI agents are under [AI jobs](auftragsbrett) – a link at the top of the page takes you there.

## Kinds of tasks

| Kind | What for |
|---|---|
| **Decision** | Choose between options, e.g. "Should the character already appear in chapter 1?" |
| **Review** | Look at something and tick it off, e.g. "Check the dialogues in the harbor" – also as a [checklist](#checkliste) with many points |
| **Question** | Answer an open question |

## Layout of the page

- At the top a box with the number of **open tasks**, a **progress bar** ("3 of 8 done") and how many answers are still
  **waiting for Claude** (not yet taken over by an agent). Next to it the tabs **Open**, [Checklist](#checkliste) and **Done**, below them the areas
  (e.g. "Story", "Bugs") with their number of open tasks. At most 12 areas are shown
  (those with the most open tasks first); **More** opens the rest.
- **On the left** the list, ordered by group. Each row shows the kind, the assignee, linked bugs or ideas and the number of images.
- **On the right** the selected task: kind, group, **"2 of 8"** and the arrows **‹ ›** to page through, the pencil to edit,
  then title, description, cards and images.

## Images and linked reports

- **Cards** for linked bugs and ideas show number, title and status; a click opens the report. The portal recognises them
  from the task's **link** (e.g. `#/bugs/12`) or from "Bug 12" or "Idee 7" in the **title**. If the link points to another
  page (e.g. the specification), a card "Open the place" appears.
- The task's **own images** (e.g. sketches or reference pictures) are shown large and uncropped below the text.
  They come from the project's **media folder**.
- **Screenshots** of the linked bugs and ideas follow as a row of small previews.
- A click on an image opens the **image viewer**: use **‹ ›** or the arrow keys to page through all images of the task,
  [[Esc]] closes it.

![The image viewer with ‹ › to page through](bild:aufgaben-bildbetrachter)

## Answer a task

1. Open **Tasks** in the sidebar (the number next to it shows your open tasks).
2. Choose a task on the left – or page through with **‹ ›**.
3. Click an answer. With **multiple choice** it says "Your answer · several possible" and you can tick several,
   otherwise "choose one". The field below takes a remark or a free answer (up to 1200 characters).
4. **Save and continue** (for review items **Checked – save and next**): the task is done and the next open one
   appears. **Skip** leaves a task open for later.

![A question with multiple choice and two images](bild:aufgaben-mehrfach)

Under **Done** you see your decision, who made it when and whether it was **taken over by Claude** or is still
**waiting for Claude**. **Reopen** brings a task back.

## Checklist: tick off many points {#checkliste}

If there is a lot to check, open the **Checklist** tab. It shows all points to check on one page, each with its own box.

![The checklist: every point can be ticked off separately](bild:aufgaben-checkliste)

1. Look at a point and click its **box**. The tick is saved at once, so you can stop at any time and carry on later.
2. If something does not work, choose **Does not work** and briefly write what you noticed.
3. New points are added to the same list. Your ticks stay, and you get a notification in the **bell**.

- Ticked points are folded away on your next visit ("5 points already checked"). Click a tick to remove it.
- Once all points are checked, the task is **done** by itself. If a point is added, it is open again.
- The AIs see for every point whether it is checked, does not work or is still open. They cannot tick points themselves. When they have fixed something, they set the point back to open.
- "Bug 12" or "Idea 7" in a point takes you to the report with one click.
- Your own list: choose **New checklist** and write one point per line. Add more points at the bottom with **Add**.

> [!TIP]
> Does an older review task have a long list in its text? Click **Tick off one by one**: every line becomes a point. The previous answer buttons of this task are removed.

## Raise and assign a task

1. Choose **New task**.
2. Enter a title, kind and description. If "Bug 12" or "Idee 7" is in the title, the task shows the report with its images.
   Under **Selection** enter the possible answers separated by commas; under **Multiple choice** pick "Automatic" (several answers for
   decisions and questions, one for reviews), "Yes" or "No".
3. Under **Assignee**, choose a person or a team role – or "Nobody (admins)".
4. Save. The assigned person (or all accounts with the role) gets a notification in the **bell**.

## The "Show" filter

- **My tasks** (default): assigned to me, assigned to one of my team roles or – for admins – not assigned to anyone.
- **All**, **Not assigned**, **per person** or **per team role**.

> [!TIP]
> Admins can set whether the counter in the sidebar counts only their own or all open tasks.

> [!NOTE]
> People who may only "read" can still answer and tick off their own tasks. Other people's tasks are then shown read-only.
> Agents raise tasks with `POST tasks/sync` and `assignee_role` (e.g. `story`) or `assignee_user` – see [AI connection](ki-anbindung).
> They add images with `images` (`.jpg` files from the media folder, each with a `caption`) and multiple choice with `multi` (`true`/`false`).
> They give the points of a checklist with `checks` and read the state with `GET tasks/checkliste`.
