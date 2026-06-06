# Usage Guide

How to get the most out of your vault connection with Claude.

---

## The Golden Rule

Always tell Claude which tool to use and what to look for. Be explicit. Claude Desktop will not reach for the vault automatically unless you ask.

```
Use my-vault to search for "YOUR TOPIC HERE"
```

---

## The Four Tools

### search_vault

Searches all vault notes using Google Drive full-text index. Single API call. Fast.

Use when: you know the topic but not the exact note name.

```
Use my-vault to search for "client project outcomes 2024"
Use my-vault to search for "university application deadline scholarship"
Use my-vault to search for "meeting notes budget approval"
```

Tips:
- Use 3 to 5 specific words rather than 1 vague word
- Combine topic words with outcome words for better results
- Returns up to 5 matching notes with snippets

---

### get_note

Fetches the complete content of a specific note by name. Partial name matching works.

Use when: you know exactly which note you want.

```
Use my-vault to get_note "Master Profile"
Use my-vault to get_note "Q3 Project Review"
Use my-vault to get_note "Client ABC Contract"
```

---

### get_linked_notes

Fetches a note plus all notes it links to via wikilinks. Use depth 1 for direct links, depth 2 for links of links.

Use when: you need context from multiple connected notes for a complex writing task.

```
Use my-vault to get_linked_notes "Master Profile" at depth 1
Use my-vault to get_linked_notes "Project Alpha" at depth 2
```

Depth guide:
- Depth 1: the note plus its direct wikilinks (faster)
- Depth 2: the note, its links, and their links (more context, slower)

Best for: writing proposals, statements of purpose, capability documents, outreach emails.

---

### list_recent_updates

Lists all vault notes modified in the last N days.

Use when: catching up after time away, checking what the nightly sync wrote, Monday morning review.

```
Use my-vault to list_recent_updates for the last 7 days
Use my-vault to list_recent_updates for the last 3 days
```

---

## Power Prompts for Common Tasks

Copy and use these directly in Claude Desktop.

---

### Weekly review
```
Use my-vault to list_recent_updates for the last 7 days 
and get_note "Dashboard", then give me a full weekly review: 
what changed, what deadlines are coming up, and my top 3 
priority actions for this week.
```

---

### Project status report
```
Use my-vault to search for "project status milestones deadline" 
and get_note "Dashboard", then prepare a structured status 
report on all active projects sorted by urgency.
```

---

### CV or resume update
```
Use my-vault to get_note "Master Profile" and search for 
"recent achievements projects outcomes", then review my 
current experience and suggest updates based on what 
has changed in the vault.
```

---

### LinkedIn post
```
Use my-vault to get_note "Master Profile" and search for 
"[YOUR TOPIC]", then write a LinkedIn post about [TOPIC]. 
Short and punchy, lead with impact, no filler language.
```

---

### Outreach or cold email
```
Use my-vault to get_linked_notes "Master Profile" at depth 2, 
then write a professional outreach email to [NAME] at [COMPANY] 
about [PURPOSE]. Anchor on my strongest relevant achievement. 
Concise, no filler.
```

---

### Project proposal
```
Use my-vault to search for "[PROJECT TOPIC] specifications outcomes" 
and get_linked_notes "[RELEVANT PROJECT NOTE]" at depth 2, 
then write a formal project proposal for [CLIENT/PURPOSE] 
drawing exclusively on my actual project experience and credentials.
```

---

### Cover letter
```
Use my-vault to get_note "Master Profile" and search for 
"[RELEVANT SKILL OR DOMAIN]", then write a cover letter 
for this job description: [PASTE JOB DESCRIPTION]
```

---

### Meeting preparation
```
Use my-vault to search for "[CLIENT OR PROJECT NAME] notes decisions", 
then prepare a briefing for my meeting with [NAME] tomorrow: 
context, open items, and suggested agenda.
```

---

### End of week summary
```
Use my-vault to list_recent_updates for the last 5 days, 
then write a brief end of week summary I can share with 
my team or manager covering what was completed and 
what is in progress.
```

---

## What Does Not Work Well

**Vague single-word searches** return too many results.
Bad: `search for "project"`
Good: `search for "client project delivery outcomes 2024"`

**Asking Claude to write to the vault** is not supported. The server is read-only by design. Write to your vault through Obsidian directly.

**Very large vaults** may be slower on search. If search times out, try get_note with a specific note name instead.

---

## Building Good Vault Habits

**Start every major writing task with a vault read.**
Before asking Claude to write anything about you or your work, pull the relevant notes first. Output quality with context is significantly better than without.

**Use get_linked_notes for synthesis tasks.**
When a task requires pulling from multiple connected areas of your vault simultaneously, get_linked_notes at depth 2 is the right tool. It mirrors how Obsidian's graph view works.

**Use list_recent_updates on Monday mornings.**
Combine it with get_note "Dashboard" to get a complete picture of what changed over the weekend and what needs attention this week.

**Combine search and get_note in one prompt.**
Search finds relevant notes you may have forgotten exist. get_note pulls the full content of the ones that matter. Using both in one prompt gives Claude the broadest possible context.
