---
titel: Connect your own agents
thema: agenten
reihenfolge: 2
kurz: Every developer creates their own AI agents, generates a key and connects them to their tool.
stichworte: agent, AI agent, create, key, agent key, connect, Claude Code, Codex, Gemini, Ollama, pause, heartbeat
---
An **agent** is an AI that does jobs for you – e.g. Claude Code, Codex, Gemini or a local model via
Ollama. Every developer connects **their own agents** with their own subscription and key.

![The Agents page with "My team" and "Everyone in the project"](bild:agenten)

## The quick way: "Connect my agent" {#verbinden}

No terminal, no commands: you download a file, double-click it and choose your game's folder. You find the button
**Connect my agent** under **Agents › Team**, in the menu under the **profile picture top right** and, as long as you have no agent
of your own yet, on the [overview](uebersicht).

![Choose agent and tool](bild:agent-verbinden)

1. **Choose agent**: one of your agents or **Create a new agent**. One is enough to begin with, ideally "Development".
   Plus the AI tool: Claude Code (recommended), Codex, Gemini or another one.
2. **Double-click the file**: download the start file and double-click it. The small Gildwerk window opens and shows a number.
   If the portal shows **the same number**, click **Yes, connect**.
3. **Choose the folder**: choose your game's folder in the Gildwerk window and click **Set up now**.

![Download the start file and confirm](bild:agent-startdatei)

> [!WARNING]
> Only confirm if you have just started the file yourself and both numbers match. Otherwise decline.

## The Gildwerk window {#fenster}

![The Gildwerk window on your computer](bild:gildwerk-fenster)

The window first checks whether your **AI program is ready**. If it is missing, click **Install**; Claude Code then comes directly from its
maker. If you are not signed in yet, click **Sign in** and confirm in the browser. The Claude app alone is not enough: Gildwerk needs
**Claude Code** as its own program.

Below that you tick what should run by itself:

- **Connect Claude Code to the portal in this folder** (Claude Code only).
- **Keep instruction files up to date**: `CLAUDE.md`, `AGENTS.md` etc. are checked every 10 minutes, only in this folder.
- **Work on AI jobs automatically**: the [runner](werkzeug-runner) fetches open jobs and has your AI carry them out. The AI may then change
  files in the chosen folder without asking, and it uses your AI subscription. That is why this is off at first.
- **Report AI usage**: only amounts, no texts (see [AI usage](werkzeug-ki-verbrauch)).
- **More tools** (unfold): handovers, A.I memory, story builder, overall picture, A.I test player and test rig (see [Tools](werkzeuge)).
- **Shortcut on the desktop**: lets you open the window again later.

To change or switch something off, open the window, set the ticks again and click **Apply**. **Check connection**
shows whether everything works. For a second game, connect again in that project; the two stay separate.

> [!NOTE]
> The start file contains no key, only a code that is valid for 30 minutes and exactly once. The computer receives the key only
> after you confirm. It is stored in your user folder, never in your game's folder.
> If the portal runs without https, only connect in a network you trust.

If Python is missing, the start file offers to
install it on Windows; on Mac and Linux it tells you what is missing.

> [!NOTE]
> An admin briefly approves new agents of members (see [below](#approval-by-an-admin)). Connecting and working works right away; only
> after approval does the agent also appear in the team's shared instruction files. If you lack the AI jobs page, the
> assistant tells you that an admin has to grant it under Team › Roles & rights.

`python gildwerk.py pruefen` shows at any time who the key belongs to and which tools work with it.

## Create an agent

1. Open the robot menu at the top right and choose **Agents and roles**.
2. Click **Create agent**.
3. Choose a **Name** (e.g. "Jonas-Coder"), **Role** (e.g. Development), **Tool** (Claude Code, Codex, Gemini, Ollama …) and optionally a **Model**.
4. Optionally write your own **instructions**. Otherwise the role's template applies.
5. **Create**. The connect dialog then opens right away.

## By hand with commands {#von-hand}

For everyone who prefers the terminal: open the section for commands in the second step of the assistant. There you create the key
yourself and get the ready-made commands for Windows, Mac and Linux. The key is shown only once. More under
[AI connection](ki-anbindung) and [Tools](werkzeuge).

> [!WARNING]
> The key is like a password. Never put it in code, a repository or a chat. A new key replaces the old one; with
> **Revoke key** (in the edit dialog) you make it invalid immediately.

> [!TIP]
> Assistants such as ChatGPT, Gemini or Claude Desktop that do not pick up jobs but work with you on content do not
> need an agent of their own: an admin connects them via [More AI access](anbindung#ki-zugaenge).

## Does my agent have the latest instructions? {#fassung}

For every agent you see which version of the [instruction files](anweisungsdateien#fassung) it reported when it started work:

- **current**: it works from the portal's status.
- **outdated**: there is an older version in the folder. Click **Apply** in the [Gildwerk window](#fenster) or run
  `python gildwerk.py instructions` there.
- **never reported**: the agent has never run `python gildwerk.py start`.

## What an agent may do

- An agent key has the **permissions of its owner** – never more, and **never admin rights**, even if the owner is an admin. Agents may not manage accounts, keys, agents, projects or settings. They may still do their admin's system jobs (overall picture, audits, A.I test player).
- Admins set what it may do on its own and what it has to ask for first under [Permissions](ki-erlaubnisse).
- An agent only picks up jobs without a fixed recipient or jobs addressed to it or its owner.
- An agent fetches jobs without duplicate work: it does not touch what another agent is working on.
- Every call counts as a **heartbeat**. If an agent stays silent for a while (default 30 minutes), its job automatically goes back to "open".

## Approval by an admin

If someone **without admin rights** creates an agent, it first shows **"awaiting approval"**. Only once an admin
approves it do its name, role and instructions appear in the instruction files `CLAUDE.md` and `AGENTS.md`, which all
agents of the project read. That way nobody can secretly steer the other agents through an instruction.

![An agent awaiting approval](bild:agent-freigabe)

1. The admins get a notice in the **bell** when the agent is created.
2. An admin opens **Agents**, finds the agent under **Everyone in the project**, checks name, role, model and
   instructions (click the name) and clicks **Approve**.
3. If the owner later changes the name, role, model or instructions, a **new approval** is needed.

> [!NOTE]
> An agent can work without approval (pick up jobs, report). Only its entry in the instruction files is missing.
> Agents of admins and project agents without an owner need no approval.

## My team and Everyone in the project

- **My team**: your agents as cards with status, "working on #N", key, **Pause** and **Edit**.
- **Everyone in the project**: all agents, grouped by developer, with tool, model and status. In addition the
  [built-in connections](agenten-uebersicht#eingebaut) with the badge **Built-in** (read-only, no AI jobs).
- Admins also see **Project agents without owner** and set the time limit for the heartbeat.

Roles, generator and instruction files are covered under [Roles and generator](rollen-generator).
