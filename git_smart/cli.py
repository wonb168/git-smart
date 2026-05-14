"""CLI entry point for git-smart."""

import click
from git_smart.commands.clean import clean
from git_smart.commands.commit import commit
from git_smart.commands.undo import undo
from git_smart.commands.guard import guard


@click.group()
@click.version_option(version="1.0.0", prog_name="git-smart")
def main():
    """🧠 git-smart — Smart Git workflow enhancer.

    \b
    Commands:
      clean   Clean up stale/merged local branches
      commit  Write conventional commits interactively
      undo    Undo the last git operation safely
      guard   Scan staged changes for secrets before committing
    """
    pass


main.add_command(clean)
main.add_command(commit)
main.add_command(undo)
main.add_command(guard)


if __name__ == "__main__":
    main()
