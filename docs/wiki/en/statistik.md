---
titel: Statistics
thema: projekt
reihenfolge: 4
kurz: Working time, stopwatch, expenses and AI usage per project – with evidence and CSV export.
stichworte: statistics, time, stopwatch, effort, costs, expenses, tokens, AI usage, quota, CSV, live
---
The **Statistics** show how much effort a project has taken: time from people and agents, expenses and AI usage.

![The Statistics with number bands and charts](bild:statistik)

## What is counted

- **Time in the portal**: automatically, as long as you work in the portal (per project).
- **Time in the game**: reported by the game via the [connection](spiel-anbinden).
- **Time from agents**: when an agent completes a job.
- **Your own entries**: time entered by hand or with the stopwatch.
- **Expenses and AI usage**: entered by the project lead or by the [AI usage](werkzeug-ki-verbrauch) tool.

## Recording time with the stopwatch

1. On the **Statistics** page, find the **Stopwatch** card.
2. Optionally enter a category and note, then press **Start**.
3. At the end, press **Stop**. The time goes into the evidence as an entry. With **Cancel** you discard the measurement.
   Forgot a break or started late? Enter a correction in minutes before stopping (at most ±1440, i.e. one day).

## Entering time or an expense by hand

1. Open the **Manual entry** card.
2. Choose the type (time, usage or expense), and enter the day, duration or amount and a note.
3. **Save**. Members only record their own time; usage and expenses are entered by the project lead.

## Cards on the page

- **Number bands** for effort, test builds and AI costs, plus a year grid (each day a small square).
- **Expenses** and **AI usage** with the tabs "Usage" and "Subscriptions"; quotas show the remaining amount in large figures.
- **AI usage per developer and agent** in the selected period – admins see all rows, everyone else only their own and their agents'.
- **Delegated to AI**: per person, how long AIs worked for them, and below, how long they spent writing to the AI
  («prompted yourself»). The **×** says how much more work the AI did. The numbers come from the tool
  [AI usage](werkzeug-ki-verbrauch) or from agent logs; the [Braingraph](braingraph) shows the same streams.
- **Evidence**: all entries with filter, paging and **CSV export**. The page shows the latest ones; the CSV file contains all of them.

## The same figures everywhere

Overview, tabs, [Cockpit](cockpit) and CSV files use the same calculation. For the same period you see the same value everywhere:

- **Time**: if several things run at once for one person on the same day, the time counts once. The team time in the "Team & roles" tab is the
  sum of "Developers" and "Members" on the overview.
- **Expenses**: all amounts due, including recurring ones (e.g. subscriptions) and reported API costs.
- **Play time**: for the whole project. You only see names and single sessions of other people if you may see all people.

A click on a **key figure** in the cockpit opens the statistics with exactly that period; "Your time today" opens your own
time of today.

## Always up to date

The figures refresh **by themselves every minute** while the page is open and visible. Next to the period you see how recent they
are, for example "As of 14:05". A click on it reloads them right away.

What you have already typed for the stopwatch stays. If you have a form open, a field selected or text marked, nothing changes under your hands. Instead the button
**New figures – refresh** appears.

Test rig runs are on their own page [Test rig](testrechner). For expenses of the
category "ki" each provider has its icon in front of it (e.g. Claude, ChatGPT). Time spent reporting bugs and ideas appears under the
category "melden" (measured or entered in the form).

Admins also see the **Live** sub-view: who is in the portal or in the game right now.

> [!TIP]
> In the sidebar, the **"Your time today"** box shows your time in the portal and in the game – for the selected project.

## Tabs of the Statistics

At the top of the page you switch between **Overview** (everything described above), [Team & roles](statistik-team),
[AI usage](ki-nutzung), **Game** (see [Measuring play time](spielzeit-messen)), [Expenses](ausgaben-budget) (admins and the extra
right «Finance» only), **Agents** (see [AI usage](ki-nutzung#agenten)) and **Test rig** (the running test live, as on the
[Test rig](testrechner) page; only if you may see that page). Every tab except Test rig has period, filters and **CSV**. On
narrow screens the tabs wrap onto a second line.

The **Recorded time** calendar (here and in the [Cockpit](cockpit) as «Work on the project») sits centred in its card; on a
phone you swipe it sideways.

Admins and accounts that may edit the Statistics see all people. Whoever may only read the page sees their own numbers and
those of their agents. Amounts are visible only to admins and accounts with the extra right **Finance**.
