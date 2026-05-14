"""git-smart clean: Intelligently clean up local branches."""

import subprocess
import click
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm

console = Console()


def _run_git(cmd: list[str]) -> str:
    return subprocess.check_output(["git"] + cmd, text=True).strip()


def _get_main_branch() -> str:
    """Detect the main branch name (main or master)."""
    branches = _run_git(["branch"]).split("\n")
    for b in branches:
        name = b.strip().lstrip("*").strip()
        if name in ("main", "master"):
            return name
    return "main"


@click.command()
@click.option("--dry-run", is_flag=True, help="Show what would be deleted without actually deleting")
@click.option("--remote", default="origin", help="Remote name (default: origin)")
@click.option("--force", is_flag=True, help="Skip confirmation prompt")
def clean(dry_run: bool, remote: str, force: bool):
    """Clean up local branches that have been merged or are stale.

    Finds branches that:
    - Have been merged into main/master
    - Track remote branches that no longer exist
    """
    main = _get_main_branch()

    with console.status(f"[bold green]Analyzing branches..."):
        # Ensure we have latest remote info
        subprocess.run(["git", "fetch", "--prune", remote],
                       capture_output=True)

        # Get all local branches (except main)
        all_branches = [
            b.strip().lstrip("*").strip()
            for b in _run_git(["branch"]).split("\n")
            if b.strip()
        ]
        local_branches = [b for b in all_branches if b != main]

        # Find branches merged into main
        merged = []
        for branch in local_branches:
            result = subprocess.run(
                ["git", "branch", "--merged", main],
                capture_output=True, text=True
            )
            if branch in [b.strip().lstrip("*").strip()
                          for b in result.stdout.split("\n") if b.strip()]:
                merged.append(branch)

        # Find branches tracking deleted remotes
        gone = []
        for branch in local_branches:
            result = subprocess.run(
                ["git", "branch", "-vv"],
                capture_output=True, text=True
            )
            for line in result.stdout.split("\n"):
                if branch in line and ": gone]" in line:
                    gone.append(branch)
                    break

    candidates = sorted(set(merged + gone))

    if not candidates:
        console.print("[green]✨ No branches to clean up! Everything looks tidy.")
        return

    # Display candidates
    table = Table(title="Branches to Clean Up")
    table.add_column("Branch", style="cyan")
    table.add_column("Reason", style="yellow")
    table.add_column("Status", style="dim")

    current = _run_git(["branch", "--show-current"])
    for branch in candidates:
        reasons = []
        if branch in merged:
            reasons.append("merged")
        if branch in gone:
            reasons.append("remote gone")
        status = "⚠️ current" if branch == current else ""
        table.add_row(branch, ", ".join(reasons), status)

    console.print(table)
    console.print(f"\n[bold]{len(candidates)} branch(es) can be cleaned up.[/bold]")

    if dry_run:
        console.print("[dim]Dry run — no branches were deleted.[/dim]")
        return

    if not force:
        if not Confirm.ask("\nDelete these branches?", default=False):
            console.print("[dim]Cancelled.[/dim]")
            return

    for branch in candidates:
        if branch == current:
            console.print(f"[yellow]Skipping current branch: {branch}[/yellow]")
            continue
        try:
            subprocess.run(["git", "branch", "-D", branch], check=True, capture_output=True)
            console.print(f"[red]🗑  Deleted:[/red] {branch}")
        except subprocess.CalledProcessError:
            console.print(f"[red]Failed to delete: {branch}[/red]")

    console.print("\n[bold green]✅ Cleanup complete![/bold green]")
