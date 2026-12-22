---
titel: Decisions
thema: agenten
reihenfolge: 9
kurz: What applies to the project and what is superseded – so that every AI and every person works from the same status.
stichworte: decisions, decision, resolution, valid, superseded, replaced, outdated, rule, status, Claude, Codex, Gemini
---
Many mistakes of AI agents have the same cause: they stick to something that was decided differently long ago. The **Decisions**
page (**Agents** menu at the top right) records what applies and what is superseded. Every AI gets this list, whether Claude,
Codex, Gemini or another one.

![Valid and superseded decisions](bild:entscheide)

## Adding a decision

Only admins can do this.

1. Click **Add decision**.
2. Write the **wording** short and unambiguous (400 characters at most), e.g. "Characters are made in Blender, no longer in the editor."
3. Check the **date** and add a **reference** if needed (meeting, AI job, bug).
4. Does the decision take the place of an older one? Then tick it under **Replaces these decisions**.
5. **Save**.

## Valid or superseded

| Status | Meaning |
|---|---|
| **valid** | Everyone follows it. |
| **superseded by E4** | No longer applies. The decision with the number E4 took its place. |

- **Superseded by …** marks an existing decision as superseded later on.
- **Valid again** takes that back.
- **Edit** is for typos and additions. If the matter itself has changed, rather add a new decision that replaces the old one.
  Earlier wordings are kept.
- Nothing is deleted. That way it stays traceable what applied when.

## How the AIs learn about it

- Valid and recently superseded decisions are listed briefly in the [instruction files](anweisungsdateien).
- When it starts work, every AI fetches the current status, see [The first step of every AI](anweisungsdateien#start).
- The [chief CLI](chef-cli) shows the whole list:

```
python gildwerk.py entscheide
python gildwerk.py entscheide --alle
```

> [!NOTE]
> Adding and changing only works as an admin in the browser. A key may only read, even an admin's key. That way no AI can give
> itself or the others new rules. Everyone who sees the **AI jobs** page can see the list.

API: `GET /api/decisions` (read).
