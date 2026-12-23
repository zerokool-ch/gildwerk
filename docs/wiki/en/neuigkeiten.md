---
titel: What's new?
thema: hilfe
reihenfolge: 4
kurz: All versions of Gildwerk with what is new, improved and fixed – the latest one first.
stichworte: what's new, news, changelog, changes, version, versions, update, release, release notes, fixed
---
This page lists what has changed in **Gildwerk** itself, with the latest version first. To see which version your portal has,
click **Updates** at the bottom of the sidebar (admins only). How to update is described in
[Backing up and updating](sichern-aktualisieren).

> [!NOTE]
> What has changed in **your game** is listed in the portal under [Changelog](changelog-uebergaben).

## 1.4.0 – 23 December 2026 {#v1-4-0}

**Checklist:** Many things to check? Now you tick off every point separately.

![The checklist: every point can be ticked off separately](bild:aufgaben-checkliste)

- **New:** The [Checklist](aufgaben#checkliste) tab in the tasks shows everything to check on one page. Every tick is saved at once.
- **New:** The list keeps growing: new points are added, your ticks stay.
- **New:** With **Does not work** you report right at the point what is wrong.
- **New:** The AIs see what is checked, what does not work and what is still open. Only people can tick points.
- **New:** Turn older review tasks with a list in the text into a checklist with **Tick off one by one**.

## 1.3.0 – 22 December 2026 {#v1-3-0}

**One source for all AIs:** Claude, Codex, Gemini and others now work from the same status in the portal.

![Decisions: what applies and what is superseded](bild:entscheide)

- **New:** [Install Gildwerk with a double-click](installation-lokal): download, unzip, double-click **Gildwerk-starten**. In the [window](installation-lokal#fenster) you start, stop and back up the portal and choose who can open it.
- **New:** [All tools with tick boxes](werkzeuge): A.I memory, story builder, overall picture, A.I test player, test rig and handovers too.
- **New:** The [Gildwerk window](agenten#fenster) checks whether your AI program is there and signed in, and installs Claude Code with one click.
- **Improved:** Buttons instead of commands everywhere in the portal, for example [Send test report](spiel-anbinden). Commands are still there, folded away.
- **Fixed:** If the AI program is missing, the [runner](werkzeug-runner) no longer takes any jobs. Before, a job kept jumping between taken and «open».
- **New:** [Connect agents without commands](agenten#verbinden): double-click a file, confirm in the portal, choose the game folder. The [Gildwerk window](agenten#fenster) sets up files, Claude Code and autostart.
- **New:** The [instruction files](anweisungsdateien) stay up to date by themselves if you wish, and only in the chosen project folder.
- **New:** Under **Agents › Team**, three steps show what to do next.
- **Improved:** The [generator](rollen-generator) only needs three choices and one click. Roles and rules in detail are optional.
- **New:** [Decisions](entscheide): admins record what applies and what is superseded. Every AI gets the list.
- **New:** [Permissions](ki-erlaubnisse): admins decide which AI builds on its own, which has to ask first and which may not do something. Approve right in the bell. Without a setting everything stays as before.
- **New:** [Instruction files for more tools](anweisungsdateien#werkzeuge) such as Gemini, Cursor and GitHub Copilot, all with the same content.
- **New:** [One command when starting work](anweisungsdateien#start) briefly shows every AI the status, locks, last handover and decisions: `python gildwerk.py start`.
- **New:** For every agent you see whether it has the [latest instructions](agenten#fassung).
- **Improved:** When the files are renewed, [your own text stays](anweisungsdateien#eigener-text). With `--probelauf` you see beforehand what will change.
- **Improved:** The runner now only starts if you want it to.
- **Security:** Only admins can now change your own text in the instruction files in [A.I Memory](ki-memory). Invisible characters in names and notes are removed.
- **Fixed:** The rules for parallel sessions were missing from the English instructions.

> [!NOTE]
> **After the update:** click **Connect my agent** in the portal and choose your game's folder. This brings the new tools and instruction files
> to your computer. Until then everything works as before.

## 1.2.5 – 20 December 2026 {#v1-2-5}

- **New:** The [statistics](statistik#always-up-to-date) refresh by themselves every minute. The time next to the period shows how recent the figures are.
- **Improved:** The **token value** in the statistics is now shown in your own currency; the original amount is shown in small print below it.
- **Fixed:** Overview, tabs, cockpit and CSV files of the statistics now show the same values for the same period – for time, play time, expenses and AI.
- **Fixed:** Everywhere, amounts are now visible only to admins and accounts with the extra right **Finance**.
- **Fixed:** The yearly chart in the cockpit and the statistics no longer shows scrollbars when the whole year fits.

## 1.2.4 – 20 December 2026 {#v1-2-4}

- **Improved:** The yearly chart in the cockpit and in the statistics now fills the whole space and is centred.
- **Fixed:** In the statistics, the amount **Paid for AI** ran into the next field if it was converted from another currency.

## 1.2.3 – 20 December 2026 {#v1-2-3}

- **Improved:** You now manage accounts, invitations, passwords and keys only in the browser. We recommend this update to everyone.

## 1.2.2 – 19 December 2026 {#v1-2-2}

- **New:** This page. The link **What's new?** in the portal's update notice now leads here.

## 1.2.1 – 19 December 2026 {#v1-2-1}

- **Improved:** Drop-down fields: the text is vertically centred everywhere, a fine arrow replaces the triangle, and the tick in the open list is on the right.
- **Fixed:** On phones, the project name at the top was barely readable.
- **Fixed:** In a call, the green ring now also shows short sounds.

## 1.2.0 – 19 December 2026 {#v1-2-0}

![The new chat window](bild:chat-fenster)

- **New:** A [chat window](chat-erwaehnungen#the-chat-window) that stays open above all pages.
- **New:** [Direct messages](chat-erwaehnungen#direct-messages) from person to person.
- **New:** [Calls](chat-erwaehnungen#calls) for two or in a group, right in the browser.
- **Changed:** "Team tasks" are now called [Tasks](aufgaben). Separate the answers of a choice with commas.
- **Fixed:** A line was visible at the top left of the header while scrolling.

## 1.1.10 – 19 December 2026 {#v1-1-10}

> [!WARNING]
> This version closes security holes. If you have an older one, you should update.

- **Security:** Permissions are checked more strictly in several places, for example for attachments, cross-references and AI jobs. More under [Security and permissions](sicherheit-rechte).
- **Security:** A new password signs you out in all other browsers, and open password links no longer work.
- **Improved:** Long lists load faster, texts have more contrast, and fields are labelled better.
- **Fixed:** Invalid numbers lead to a clear message instead of a server error.

## 1.1.9 – 18 December 2026 {#v1-1-9}

- **New:** Everyone chooses their [country](konto-profil) and sees all amounts in their currency, converted at the current rate. See [Expenses and budget](ausgaben-budget).

## 1.1.7 and 1.1.8 – 18 December 2026 {#v1-1-8}

- **New:** **Delegated to AI** in the [statistics](statistik) and the [Braingraph](braingraph): how long you write instructions for the AI and how long it works in return.
- **New:** The tool [Report AI usage](werkzeug-ki-verbrauch) can skip individual folders, and you choose which source counts.

## 1.1.3 to 1.1.6 – 18 December 2026 {#v1-1-6}

- **New:** The [Braingraph](braingraph) shows who works with whom as a living network – with sections, a figure in the middle and a voice.
- **New:** [Locks and ownership](sperren), so that several AI sessions can work at the same time without getting in each other's way.
- **Improved:** The header stays in place while scrolling.

## 1.1.1 and 1.1.2 – 18 December 2026 {#v1-1-2}

- **New:** Invitations by email in German or English. See [Team](team).
- **New:** The running [test rig](testrechner) also appears as a tab in the [statistics](statistik).
- **Fixed:** Several display errors on phones.

## 1.1.0 – 18 December 2026 {#v1-1-0}

- **New:** The portal notices by itself when there is a new version. Where possible, you install it with one click. See [Backing up and updating](sichern-aktualisieren).
- **New:** Every release now has a version number.

## Before that – 11 to 18 December 2026 {#davor}

The foundation of Gildwerk, still without version numbers:

- bugs, ideas, story, builds, polls and test reports, in German and English
- several [projects](projekte), [team roles](teamrollen) and the [setup wizard](einrichtungs-assistent)
- your own [AI agents](agenten), [AI jobs](auftragsbrett) and the [AI connection](ki-anbindung)
- [statistics](statistik), [asset workshop](asset-werkstatt) and templates for Unreal, Unity and Godot
- installation [locally](installation-lokal), with [Docker](installation-docker) or on [Unraid](installation-unraid)
