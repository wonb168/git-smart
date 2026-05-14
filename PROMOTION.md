# Promotion Materials for git-smart

## Reddit Post — r/Python

**Title:** I built git-smart: a CLI that fixes everything annoying about git (clean branches, conventional commits, secret scanning)

**Body:**
I got tired of:

- Running 3 commands to clean up stale branches
- Writing "fix bug" as commit messages
- Accidentally committing .env files
- Panic-Googling "how to undo git commit"

So I built **git-smart** — a single CLI with 4 commands:

- `git-smart clean` — intelligently clean up merged/stale branches
- `git-smart commit` — interactive conventional commit builder
- `git-smart guard` — pre-commit secret scanner (API keys, passwords, .env)
- `git-smart undo` — safe undo with preview (soft/mixed/hard reset)

Built with Python + Click + Rich for beautiful terminal UI.

**Install:** `pip install git-smart` (when published to PyPI, or `pip install git+https://github.com/wonb168/git-smart.git`)

**Repo:** https://github.com/wonb168/git-smart

Would love feedback! If it saves you time, consider sponsoring ⭐

---

## Reddit Post — r/programming

**Title:** Show r/programming: git-smart — Make git suck less (branch cleanup, conventional commits, secret scanning)

**Body:** [Same as above, adjusted for tone]

---

## Hacker News — Show HN

**Title:** Show HN: git-smart — Beautiful CLI for git branch cleanup, commits, and secret scanning

**Body:**
Hi HN! I built git-smart to solve four daily git pain points:

1. **Branch hell:** `git-smart clean` finds merged, stale, and remote-gone branches
2. **Bad commits:** `git-smart commit` guides you through Conventional Commits interactively
3. **Leaked secrets:** `git-smart guard` scans staged changes for API keys, passwords, .env files
4. **Undo panic:** `git-smart undo` safely reverts with preview and confirmation

Built with Python (Click + Rich). MIT licensed. Try it:

```bash
pip install git+https://github.com/wonb168/git-smart.git
```

GitHub: https://github.com/wonb168/git-smart

If this saves you from a security incident or speeds up your workflow, sponsorships are appreciated!

---

## Product Hunt Listing

**Tagline:** 🧠 Smart Git workflows — clean branches, perfect commits, catch secrets, undo mistakes

**Description:**
git-smart is a single CLI that fixes everything annoying about git:

🧹 `clean` — Intelligently clean up merged, stale, and remote-gone branches
📝 `commit` — Interactive Conventional Commits builder with scope, breaking changes, body
🔒 `guard` — Pre-commit secret scanner detecting API keys, passwords, tokens, .env files
↩️ `undo` — Safe undo with soft/mixed/hard reset, file revert, merge/rebase abort

Built with Python + Click + Rich for a beautiful terminal experience. Open source (MIT).

**Link:** https://github.com/wonb168/git-smart
