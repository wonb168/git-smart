"""git-smart guard: Pre-commit secret scanner."""

import subprocess
import re
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

# Patterns that indicate potential secrets
SECRET_PATTERNS = [
    (r'(?i)(api[_-]?key|apikey|api[_-]?secret)\s*[:=]\s*["\']?[A-Za-z0-9_\-]{20,}', "API Key"),
    (r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']?(?!.*(placeholder|example|changeme|your-?password))[^\s"\']+', "Password"),
    (r'(?i)(secret|token)\s*[:=]\s*["\']?[A-Za-z0-9_\-\.]{16,}', "Secret/Token"),
    (r'(?i)(private[_-]?key|PRIVATE KEY)-----', "Private Key"),
    (r'(?i)(access[_-]?key|accesskey)\s*[:=]\s*["\']?[A-Za-z0-9_\-]{16,}', "Access Key"),
    (r'(?i)(database[_-]?url|db[_-]?url|connection[_-]?string)\s*[:=]\s*["\']?(?!.*(localhost|127\.0\.0\.1|example))[^\s"\']+', "Database URL"),
    (r'(?i)(auth[_-]?token|bearer)\s*[:=]\s*["\']?[A-Za-z0-9_\-\.]{20,}', "Auth Token"),
    (r'(?i)(stripe|sk_live|pk_live)_[A-Za-z0-9]{20,}', "Stripe Key"),
    (r'(?i)(-----BEGIN (RSA|EC|DSA|OPENSSH) PRIVATE KEY-----)', "Private Key File"),
    (r'\.env(?!\.example)', ".env file reference"),
]

# Files to exclude from scanning
EXCLUDE_EXTENSIONS = {
    '.lock', '.svg', '.png', '.jpg', '.jpeg', '.gif', '.ico',
    '.woff', '.woff2', '.ttf', '.eot', '.mp3', '.mp4', '.webm',
    '.pdf', '.zip', '.tar', '.gz', '.exe', '.dll', '.so', '.dylib',
}

EXCLUDE_PATHS = {
    'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml',
    'Cargo.lock', 'Gemfile.lock', 'poetry.lock',
    'go.sum', 'Pipfile.lock',
}


def _get_staged_files() -> list[str]:
    """Get list of staged files."""
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        capture_output=True, text=True
    )
    return [f for f in result.stdout.strip().split("\n") if f]


def _should_exclude(filepath: str) -> bool:
    """Check if a file should be excluded from scanning."""
    import os
    _, ext = os.path.splitext(filepath)
    if ext.lower() in EXCLUDE_EXTENSIONS:
        return True
    if os.path.basename(filepath) in EXCLUDE_PATHS:
        return True
    return False


@click.command()
@click.option("--strict", is_flag=True, help="Fail commit if any secrets found (exit code 1)")
@click.option("--install", is_flag=True, help="Install as git pre-commit hook")
@click.option("--uninstall", is_flag=True, help="Remove the pre-commit hook")
@click.option("--scan-all", is_flag=True, help="Scan entire repo, not just staged changes")
def guard(strict, install, uninstall, scan_all):
    """Scan staged changes for secrets, keys, and sensitive data.

    Prevents accidentally committing:
    - API keys and tokens
    - Passwords and secrets
    - Private keys
    - Database connection strings
    - .env files (unless .env.example)

    Use --install to set up as a git pre-commit hook.
    """
    import os

    git_dir = subprocess.check_output(
        ["git", "rev-parse", "--git-dir"], text=True
    ).strip()

    # Install/uninstall hook
    if install:
        hook_path = os.path.join(git_dir, "hooks", "pre-commit")
        script = "#!/bin/sh\n# Installed by git-smart guard\ngit-smart guard --strict\n"
        with open(hook_path, "w") as f:
            f.write(script)
        os.chmod(hook_path, 0o755)
        console.print("[green]✅ Pre-commit hook installed![/green]")
        console.print("[dim]git-smart guard will scan staged changes before every commit.[/dim]")
        return

    if uninstall:
        hook_path = os.path.join(git_dir, "hooks", "pre-commit")
        if os.path.exists(hook_path):
            with open(hook_path) as f:
                if "git-smart guard" in f.read():
                    os.remove(hook_path)
                    console.print("[green]✅ Pre-commit hook removed.[/green]")
                    return
        console.print("[yellow]No git-smart hook found to remove.[/yellow]")
        return

    # Scan files
    files = _get_staged_files() if not scan_all else []
    if not files and not scan_all:
        console.print("[dim]No staged files to scan.[/dim]")
        return

    if scan_all:
        result = subprocess.run(
            ["git", "ls-files"], capture_output=True, text=True
        )
        files = [f for f in result.stdout.strip().split("\n") if f]

    findings = []

    for filepath in files:
        if _should_exclude(filepath):
            continue

        try:
            if scan_all:
                with open(filepath, "r", errors="ignore") as f:
                    content = f.read()
            else:
                result = subprocess.run(
                    ["git", "show", f":{filepath}"],
                    capture_output=True, text=True
                )
                if result.returncode != 0:
                    continue
                content = result.stdout

            for pattern, label in SECRET_PATTERNS:
                matches = re.finditer(pattern, content, re.MULTILINE)
                for match in matches:
                    # Get line context
                    line_start = content.rfind("\n", 0, match.start()) + 1
                    line_end = content.find("\n", match.end())
                    if line_end == -1:
                        line_end = len(content)
                    line_num = content[:match.start()].count("\n") + 1
                    line_content = content[line_start:line_end].strip()

                    # Mask the secret value
                    masked = re.sub(
                        r'[:=]\s*["\']?[^\s"\']+',
                        '= ***REDACTED***',
                        line_content
                    )

                    findings.append({
                        "file": filepath,
                        "line": line_num,
                        "type": label,
                        "content": masked[:120],
                    })
        except Exception:
            continue  # Skip unreadable files

    if not findings:
        console.print("[green]✅ No secrets detected![/green]")
        return

    # Display findings
    console.print(Panel.fit(
        f"[bold red]🔒 Found {len(findings)} potential secret(s)![/bold red]\n"
        "Review these before committing.",
        title="⚠️  Secret Scan Results"
    ))

    table = Table()
    table.add_column("File", style="cyan", max_width=40)
    table.add_column("Line", style="yellow")
    table.add_column("Type", style="red")
    table.add_column("Content", style="dim", max_width=60)

    for f in findings:
        table.add_row(
            f["file"],
            str(f["line"]),
            f["type"],
            f["content"],
        )

    console.print(table)

    console.print("\n[bold]Recommendations:[/bold]")
    console.print("  • Use environment variables instead of hardcoded secrets")
    console.print("  • Add sensitive files to [cyan].gitignore[/cyan]")
    console.print("  • Use [cyan].env.example[/cyan] for templates (not real secrets)")
    console.print("  • Run [cyan]git-smart guard --install[/cyan] to scan automatically on commit")

    if strict:
        raise SystemExit(1)
