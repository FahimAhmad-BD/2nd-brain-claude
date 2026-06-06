# Vault Template

A starter Obsidian vault structure designed for professionals. Works for engineers, researchers, consultants, managers, and students.

---

## Structure

```
vault_template/
├── 00 Inbox/          ← capture everything here first
├── 10 Projects/       ← one note per project
├── 20 My Profile/     ← Master Profile + CV drafts
├── 30 Research/       ← papers, ideas, literature
├── 40 Skills_and_Certs/ ← certifications and skills
├── 90 Templates/      ← reusable note templates
└── Dashboard.md       ← your home note, start here daily
```

---

## The Hub-and-Spoke Model

The `Master Profile.md` note is your hub. Every other note links back to it via wikilinks (`[[Master Profile]]`). This means when Claude calls `get_linked_notes "Master Profile"`, it can reach the entire vault from one starting point.

---

## Getting Started

1. Copy this folder structure into your Obsidian vault
2. Fill in `Master Profile.md` with your actual information
3. Update `Dashboard.md` with your current projects and actions
4. Create individual project notes in `10 Projects/` using the template
5. Add certifications to `40 Skills_and_Certs/`

---

## Tips for Better Claude Responses

**Be specific in your notes.** Claude can only use what is written down. Vague notes produce vague output. Include metrics, dates, client names, and outcomes wherever possible.

**Use wikilinks.** Connect notes with `[[Note Name]]` syntax. This enables `get_linked_notes` to pull rich cross-note context automatically.

**Keep Master Profile updated.** This is the first note Claude reads for any profile-related task. Treat it as a living document.

**Write achievements in active voice with metrics.** Example: "Delivered 3 units to client, reducing material handling time by 13%" not "Was involved in delivery project."
