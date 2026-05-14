# 🧠 git-smart

> **Smart Git workflows, one CLI away.**  
> Clean branches, write perfect commits, catch secrets before they leak, and undo mistakes — all with a beautiful terminal UI.

[![GitHub stars](https://img.shields.io/github/stars/wonb168/git-smart?style=social)](https://github.com/wonb168/git-smart)
[![PyPI version](https://img.shields.io/pypi/v/git-smart)](https://pypi.org/project/git-smart/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

<p align="center">
  <a href="https://github.com/sponsors/wonb168">
    <img src="https://img.shields.io/badge/💖_Sponsor_this_project-wonb168-ff69b4?style=for-the-badge" alt="Sponsor">
  </a>
</p>

---

## ⚡ Quick Install

```bash
pip install git+https://github.com/wonb168/git-smart.git
```

*PyPI package coming soon! Star the repo to get notified.*

---

## Why git-smart?

Every developer has been there: accidentally committing `.env` files, writing vague commit messages, drowning in stale branches, and panic-Googling "how to undo git commit". **git-smart** solves all of these in one beautiful CLI.

```bash
# Before git-smart 😰
git log --oneline | grep -v main | xargs git branch -d 2>/dev/null
git commit -m "fix bug"
git reset --soft HEAD~1  # wait, did I lose my changes?!

# After git-smart 😎
git-smart clean
git-smart commit
git-smart undo --soft
```

---

## ✨ Features

### 🧹 `git-smart clean` — Intelligent Branch Cleanup
Find and delete branches that are merged, stale, or tracking deleted remotes.
```bash
git-smart clean                    # Interactive cleanup
git-smart clean --dry-run           # Preview what would be deleted
git-smart clean --force             # Skip confirmation
```

### 📝 `git-smart commit` — Conventional Commit Builder
Never write a bad commit message again. Interactive guided workflow following the [Conventional Commits](https://www.conventionalcommits.org/) spec.
```bash
git-smart commit                   # Interactive mode
git-smart commit -m "add login" -t feat -s auth   # Quick mode
git-smart commit --breaking         # Mark breaking changes
git-smart commit --amend            # Amend previous commit
```

### 🔒 `git-smart guard` — Secret Scanner
Prevent accidental credential leaks. Scans staged changes for API keys, passwords, tokens, private keys, `.env` files, and more.
```bash
git-smart guard                    # Scan staged changes
git-smart guard --strict           # Fail commit if secrets found
git-smart guard --install          # Install as pre-commit hook
git-smart guard --scan-all         # Audit entire repo
```

### ↩️ `git-smart undo` — Safe Undo Operations
Undo commits, unstage files, revert changes, and abort merges — with confirmation and preview.
```bash
git-smart undo                     # Undo last commit (mixed reset)
git-smart undo --soft              # Keep changes staged
git-smart undo --hard              # Discard changes (with warning!)
git-smart undo -n 3                # Undo last 3 commits
git-smart undo --staged             # Unstage all files
git-smart undo --file src/app.ts   # Revert specific file
git-smart undo --merge              # Abort merge in progress
git-smart undo --rebase             # Abort rebase in progress
```

---

## 📦 Installation

```bash
# Via pip (recommended)
pip install git-smart

# Via pipx (isolated environment)
pipx install git-smart

# Via Homebrew (macOS)
brew install wonb168/tap/git-smart
```

Requires **Python 3.8+** and **git 2.0+**.

---

## 🎯 Quick Start

```bash
# 1. Install
pip install git-smart

# 2. Set up automatic secret scanning
git-smart guard --install

# 3. Write your first conventional commit
git add .
git-smart commit

# 4. Clean up old branches weekly
git-smart clean

# 5. Made a mistake? No problem
git-smart undo
```

---

## 🧪 What it detects (guard)

| Category | Examples |
|----------|----------|
| 🔑 API Keys | `API_KEY=sk-...`, `api_secret: "abc123..."` |
| 🔐 Passwords | `password=...`, `DB_PASS: hunter2` |
| 🎫 Tokens | `AUTH_TOKEN=...`, `access_key: AKIA...` |
| 📄 Private Keys | `-----BEGIN RSA PRIVATE KEY-----` |
| 🗄️ Database URLs | `DATABASE_URL=postgres://user:pass@host/db` |
| 💳 Payment Keys | `sk_live_...`, `STRIPE_SECRET=...` |
| 📁 .env Files | References to `.env` (not `.env.example`) |

---

## 🤝 Contributing

Contributions are welcome! Check out [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
git clone https://github.com/wonb168/git-smart.git
cd git-smart
pip install -e ".[dev]"
pytest
```

---

## ❤️ Support

**If git-smart saves you time or prevents a security incident, consider [sponsoring the project](https://github.com/sponsors/wonb168)!**

Every sponsor helps keep this tool maintained and free for everyone.

<a href="https://github.com/sponsors/wonb168">
  <img src="https://img.shields.io/badge/Sponsor-❤️-ff69b4?style=for-the-badge" alt="Sponsor">
</a>

---

## 📜 License

MIT © [Wonb](https://github.com/wonb168)

---

**Made with ❤️ for developers who want to work smarter, not harder.**
