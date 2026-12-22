---
titel: Instruction files for all AI tools
thema: agenten
reihenfolge: 4
kurz: One source for Claude, Codex, Gemini and others – what is in AGENTS.md and CLAUDE.md, how the files get into the game folder and what happens to your own text.
stichworte: CLAUDE.md, AGENTS.md, GEMINI.md, copilot-instructions.md, Cursor, Copilot, Gemini, version, outdated, dry run, own text, markers, instruction files, instructions, gildwerk.py, dauernd, download, game folder, Claude Code, Codex
---
AI tools read an instruction file in your game's folder when they start, each under a different name. So that they all still know
the same, the portal is the **only source**: it writes the text once from project, AI team, roles, principles,
[own points](rollen-generator#eigene-punkte), [decisions](entscheide), [permissions](ki-erlaubnisse) and project knowledge.

## Which tool reads which file {#werkzeuge}

| File | Who reads it | Content |
|---|---|---|
| `AGENTS.md` | Codex, Cursor, GitHub Copilot, Antigravity, Devin (Windsurf), Zed, Cline, Junie | the full text, always included |
| `CLAUDE.md` | Claude Code | short pointer to `AGENTS.md` |
| `GEMINI.md` | Gemini CLI | short pointer to `AGENTS.md` |
| `.github/copilot-instructions.md` | GitHub Copilot in the chat on GitHub.com | short pointer to `AGENTS.md` |

Under **Agents › Principles and instruction files** an admin chooses which files the team needs. The default is `CLAUDE.md`;
`GEMINI.md` is added automatically as soon as an approved agent works with Gemini.

![The files and who reads them](bild:anweisungsdateien)

## Way A: automatic (recommended)

![The step for your computer in the setup wizard](bild:assistent-dateien)

**Without commands:** [connect your agent](agenten#verbinden), choose your game's folder in the Gildwerk window and click **Set up now**. If
**Keep instruction files up to date** is ticked, Gildwerk adjusts the files by itself from then on.

> [!NOTE]
> Changes are made **only in the chosen project folder**. Your personal settings, e.g. `CLAUDE.md` in your user's `.claude` folder, and
> other projects stay untouched. If the files in the folder belong to another project, Gildwerk changes nothing and asks first.

**With commands:** run in the main folder of your game repo:

```
python gildwerk.py instructions
```

First only look at what would change, without writing anything:

```
python gildwerk.py instructions --probelauf
```

Keep them up to date permanently (checks every 10 minutes, writes only on changes; interval with `--minuten`):

```
python gildwerk.py instructions --dauernd
```

Address and key come from `~/.gildwerk/config.json` (installer) – see [Tools](werkzeuge) and [Chief CLI](chef-cli).

## Your own text stays {#eigener-text}

The command only replaces the block between the two Gildwerk markers (`gildwerk:anfang` and `gildwerk:ende`). What you write before
or after them stays unchanged.

- **No markers in the file yet?** The Gildwerk block is added at the bottom.
- **Before every change** the tool makes a backup under `~/.gildwerk/anweisungen-sicherung` and shows the difference.
- **Nothing changed?** Then it writes nothing.
- **Markers missing, duplicated or damaged?** The tool stops and tells you which line to look at. It does not guess.
- **Changed something inside the Gildwerk block yourself?** It stops then too, so that nothing is lost. Move your text outside.

> [!NOTE]
> **After the update to 1.3.0:** files from earlier have no markers yet. The tool therefore leaves them alone at first and tells
> you so. Look at the difference with `python gildwerk.py instructions --alt-ersetzen --probelauf` and then run the command once
> without `--probelauf`.

## Way B: by hand

1. Download the files from the list in the setup wizard (step 3) or under **Agents › Principles and instruction files**.
2. Put them into the main folder of your game repo (where `.git` is). If one with your own text is already there, copy the
   Gildwerk block including its markers into it instead of replacing the file.
3. Click **I put them into the game folder**.

If team, roles or rules change, download them again. You can check the content first with **Show**.

## The first step of every AI {#start}

The files contain fixed rules and signposts. What changes all the time, every AI fetches fresh from the portal when it starts work.
Every file asks for this as the first step:

```
python gildwerk.py start
```

The answer is short: what is being worked on, which [locks](sperren) apply, the last [handover](changelog-uebergaben#handoff), and valid
and recently superseded [decisions](entscheide). With MCP the call is `work_start`.

> [!TIP]
> By default **Codex** blocks network access for commands, so `start` cannot reach the portal. Allow it in
> `~/.codex/config.toml`: the line `network_access = true` under `[sandbox_workspace_write]`.

## Is my version still up to date? {#fassung}

At the top of every file there is an identifier like `k-1a2b3c4d5e`. If rules, roles, team, ownership or decisions change, the
identifier changes too. `start` compares it with the portal and reports when the file is outdated. New notes in the project
knowledge do not change the identifier.

On the [Agents](agenten) page you see for every agent which version it reported last: **current**, **outdated** or
**never reported**.

## How long may the files be? {#laenge}

Codex reads at most 32 KB and cuts off the rest without a message. That is why the portal only includes as many notes from the project
knowledge as keep `AGENTS.md` below about 24 KB, newest first. `python gildwerk.py wissen` fetches the whole project
knowledge. If the file still gets too large because of long roles or principles, a warning appears next to the list.

## Language of the agent instructions {#sprache}

![The language in the generator, step 1](bild:anweisungen-sprache)

The instructions for the agents come in **German** or **English**. The setting applies to the **whole project**, not per
user – otherwise two people would generate different files for the same repo. The default is the language of the admin who
sets up the project. An admin changes it in the generator (step 1 **Basics**) or in the project wizard (step
**Instruction files**).

The language applies to everything the portal writes for agents:

- all instruction files (preview, download, `python gildwerk.py instructions`, sync under [A.I Memory](ki-memory)),
  including the line «Respond and write your reports in English» or «Antworte und schreibe Berichte auf Deutsch»,
- the rules and role instructions from the [generator](rollen-generator) and the [«Handover»](changelog-uebergaben#handoff) rule,
- jobs the portal creates itself (for example from a bug, from the [asset workshop](asset-werkstatt), «Continue from handover», overall picture),
- the prompts for building in the reporting feature and play-time measuring, and the prompts of the tools (runner, overall picture, story builder).

When you switch, the portal also translates the texts the generator has already saved. **Your own points** and the
**project knowledge** stay as they were written. If a line differs from the chosen language, the **preview** shows a note
listing those lines; you adjust them yourself. The jobs for [code audits](audits) and the
[AI test player](ki-testspieler) follow this setting too; your own check instructions stay as they were written.

> [!NOTE]
> The language of the interface (profile picture › language) is separate: everyone sees the portal in their own language,
> the agents get the instructions in the language of the project.

## Parallel sessions {#parallel}

`AGENTS.md` contains a section **«Parallel sessions»**: rules so that several sessions and agents can work at
the same time without disturbing each other, and the ownership list. One of them: every person and every agent works on their own
Git branch, and someone else reviews before merging. You maintain locks and ownership on the
[Locks & ownership](sperren) page.

## How the portal knows it is done

| Way | What the portal stores |
|---|---|
| Tool (`instructions`) | «fetched by the tool», time and account |
| Download in the browser | «downloaded», time and account |
| Button **I put them into the game folder** | «put into the game folder by hand», time and account |

> [!NOTE]
> Members' agents and own points that still wait for an admin's approval are not in the files yet.
> See [Agents](agenten#approval-by-an-admin).
