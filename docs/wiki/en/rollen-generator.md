---
titel: Roles, generator and instruction files
thema: agenten
reihenfolge: 3
kurz: Edit agent roles, put together a whole AI team with the generator and generate CLAUDE.md/AGENTS.md.
stichworte: roles, generator, build a team, learned rules, principles, CLAUDE.md, AGENTS.md, instructions, engine, genre
---
On the **Agents** page there are three sub-tabs: **Team**, **Roles and generator** (admins) and **Principles and instruction files**.

![The roles as cards](bild:rollen)

## Roles

Each role describes a kind of work: **Chief** (plans and assigns), **Development**, **Test**, **Review**, **Story and
texts**, **Art and assets**, **Game Design**, **Animation**, **Audio**, **QA and release**. Each role card shows the
short description and how many agents it has. With **Edit** you change the name, ID, tool, model and the
instructions per agent, or add an agent to this role.

## The generator: putting a team together

![The generator](bild:generator)

Click **Assemble the team**, e.g. under **Agents › Team**. Normally it takes three choices and one click:

1. Check **Engine**, **Genre** and **Tool for all**.
2. Choose the size: **Small** (2 roles), **Standard** (4 roles, fits most of the time) or **Large** (9 roles).
3. Click the green button that creates the agents and applies the rules. Existing agents are kept.

Suitable roles and rules are already set. After that you [connect your agent to your computer](agenten#verbinden).

### Adjust it yourself (optional) {#anpassen}

Below are three collapsed sections. You only need them if you want to change something:

- **Roles**: ticked = the role joins the team. **Details** shows count (1–5), tool, model, **Focus areas** and **Checklist**; the "?" explains each item.
- **Rules**: what applies to all agents, in groups (general, engine, genre) with «7 of 9 active».
- **Language and preview**: the [language of the instructions](anweisungsdateien#sprache) and the finished text that goes into the files.

## Own points {#eigene-punkte}

![The rules in the generator with «+ Own point»](bild:generator-regeln)

Every role (focus areas and checklist), every rule group and **Own rules for this project** have **+ Own point**. Use it
for what only applies to your project, e.g. «Save games always with a version number».

- The portal stores own points per project on the server. They end up in the instructions (and so in
  [CLAUDE.md and AGENTS.md](anweisungsdateien)) exactly like the predefined ones.
- Whoever created a point, and every admin, may **Change** and **Delete** it. The same rights as for the generator apply.
- Points from members without admin show **waiting for approval** and only go into the instructions after an admin clicks **Approve**.
- A point has at most 300 characters. The portal removes control characters, HTML, comments and markdown markup so that a
  point can never override other instructions.

> [!TIP]
> The chosen rules end up in the project's **Principles**. Your own text outside the rules block is kept when
> generating again.

## Principles and instruction files

- **Principles**: rules that apply to all agents.
- **Project knowledge**: what every agent needs to know about the project (also under [A.I Memory](ki-memory)).
- **Instruction files** for Claude Code, Codex, Gemini and others, all with the same content – with selection, preview and download.
  Members' agents only appear there after [approval](agenten#approval-by-an-admin); their instructions are shown as a
  marked data block ("Details from …"), not as a command to other agents.
  An agent also fetches them itself with `python gildwerk.py instructions` (see [Instruction files](anweisungsdateien) and [Chief CLI](chef-cli)).
