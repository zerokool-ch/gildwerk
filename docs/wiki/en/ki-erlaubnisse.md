---
titel: AI permissions
thema: agenten
reihenfolge: 10
kurz: Admins decide which AI works on its own, which has to ask first and which may not do something at all.
stichworte: permissions, permission, approval, approve, reject, on its own, not allowed, Codex, Claude, Gemini, rules, bell
---
Not every AI should be allowed to do the same in every project. Under **Agents › Permissions**, admins set this per project, for
example: Claude builds on its own. Codex reviews and draws images without asking but needs a yes before it programs itself.

![Permissions: an open request and the rules](bild:ki-erlaubnisse)

> [!NOTE]
> Without a setting, all AIs may work on their own, as before. An update does not change that.

## The three levels

| Level | Meaning |
|---|---|
| **on its own** | The AI fetches jobs and starts working. |
| **only with approval** | The portal hands out the job only after an admin has approved exactly this job for exactly this agent. |
| **not allowed** | The AI never gets such jobs. |

The level is set separately for each kind of work:

| Kind of work | Includes |
|---|---|
| **Review** | proofreading, testing, [audits](audits), [overall picture](gesamtbild) |
| **Images and assets** | concept images, graphics, models |
| **Build and change** | programming and everything without other information |
| **Publish** | builds and changelog |

## Set the rules

Only admins can do this, and only in the browser.

1. Open **Agents › Permissions**.
2. Under **Add a rule for …**, choose who the rule is for: a tool (e.g. Codex CLI), a role, a single agent or **Key without an agent**
   (scripts and older runners).
3. Choose the level for each kind of work. **– not set –** means: this rule says nothing about it.
4. Under **Everyone else**, set what applies to all others.
5. **Save**.

- If several rules match, the **strictest** one counts. If none matches, "Everyone else" applies.
- **What applies now** shows the result for every agent.
- Members' agents need at least an approval until an admin has [approved the agent](agenten#approval-by-an-admin). This applies as
  soon as anything is set at all.
- For keys without an agent the portal does not know which tool is behind them. Without a rule of their own, the strictest level set
  anywhere applies.

## Approve or reject {#zustimmen}

1. An agent wants to fetch a job. The portal does not hand it out yet but asks all admins.
2. The request appears in the **bell**, under **Agents › Permissions** and in the job itself, with job, agent and scope.
3. **Approve**: the agent gets the job the next time it asks. **Reject**: it does not get it.

- At most one request per agent waits at a time. Meanwhile it keeps doing the jobs it may do on its own.
- If the job or the agent is changed afterwards, a **new approval** is needed. Once the job is finished, the approval is used up; if
  the agent stops before that, it may fetch the same job again.
- **Withdraw** (in the job) takes an approval back. If the job is already running, it goes back to "Open" and the agent can no longer
  report a result. The portal does not stop what is already running on its computer.
- The **Approval history** shows who approved or rejected what and when.

## Kind of work {#art}

The [AI job](auftragsbrett) says what it requires: **Review**, **Images and assets**, **Build and change** or **Publish**. If nothing is
set, it counts as "Build and change". Only an admin can mark a job as "Review" or "Images and assets"; otherwise an AI could use this
label to release work to itself.

When an admin creates a job for the review, test or graphics role, the portal sets the matching kind by itself. Audits and the overall
picture always count as "Review".

## What the portal can block and what it cannot {#grenzen}

- **Only an admin in the browser** can approve and change settings. No key can do that, not even an admin's.
- While permissions are set, no key can change agents or principles. Accounts and keys can never be managed with a key
  anyway.
- An agent only gets the text of a job once it may carry it out. It does not see comments written after the approval.
  If it works on its own, it reads all comments. If it should do
  something differently, change the job and approve it again.
- Only admins and the agent working on it can add to an approved job. Everyone else writes a comment.
- For the [A.I test player](ki-testspieler), releasing the test job is the approval. An AI that has to ask cannot give it itself.
- The levels are also in the [instruction files](anweisungsdateien) and in the [status when starting work](anweisungsdateien#start).

> [!WARNING]
> The portal cannot block what someone starts on their own computer **without the portal**. Only the instruction in the files applies
> there. The portal also cannot check which tool really uses a key. So give every tool its own agent with its own key.

API: `GET /api/ki-stufen` (read).
