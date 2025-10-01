"""Command-line interface for GitLab Configurator."""

import logging
import sys
from argparse import ArgumentParser, Namespace

from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from gitlab_configurator.client import GitLabClient
from gitlab_configurator.config import Settings
from gitlab_configurator.exceptions import GitLabConfiguratorError
from gitlab_configurator.models import ApprovalRule, PushRules, RepositorySettings

console = Console()


def setup_logging(verbose: bool = False) -> None:
    """Configure logging with rich handler."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(
                console=console,
                rich_tracebacks=True,
                tracebacks_show_locals=verbose,
            )
        ],
    )


def parse_args() -> Namespace:
    """Parse command-line arguments."""
    parser = ArgumentParser(
        prog="gitlab-configurator",
        description="Configure GitLab projects with repository settings and approval rules",
    )

    parser.add_argument(
        "--projects",
        metavar="ID",
        type=int,
        nargs="+",
        required=True,
        help="GitLab project IDs to configure",
    )

    parser.add_argument(
        "--group-id",
        type=int,
        required=True,
        help="Group ID for code review approvals",
    )

    parser.add_argument(
        "--approvals-required",
        type=int,
        default=2,
        help="Number of required approvals (default: 2)",
    )

    parser.add_argument(
        "--rule-name",
        default="Code Review Group",
        help='Approval rule name (default: "Code Review Group")',
    )

    parser.add_argument(
        "--gitlab-url",
        help="GitLab instance URL (default: GITLAB_URL env or https://gitlab.com)",
    )

    parser.add_argument(
        "--token",
        help="GitLab personal access token (default: GITLAB_TOKEN env)",
    )

    parser.add_argument(
        "--commit-message-regex",
        help="Regex pattern for commit messages (push rules)",
    )

    parser.add_argument(
        "--branch-name-regex",
        help="Regex pattern for branch names (push rules)",
    )

    parser.add_argument(
        "--author-email-regex",
        help="Regex pattern for author email (push rules)",
    )

    parser.add_argument(
        "--reject-unsigned-commits",
        action="store_true",
        help="Reject unsigned commits (push rules)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without applying them",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    return parser.parse_args()


def print_dry_run_summary(
    projects: list[int],
    repository_settings: RepositorySettings,
    approval_rule: ApprovalRule,
    push_rules: PushRules | None = None,
) -> None:
    """Print dry-run summary of planned changes."""
    console.print("\n[bold yellow]DRY RUN MODE - No changes will be applied[/bold yellow]\n")

    table = Table(title="Planned Configuration", show_header=True, header_style="bold magenta")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Projects", ", ".join(map(str, projects)))
    table.add_row("Approval Rule Name", approval_rule.name)
    table.add_row("Approvals Required", str(approval_rule.approvals_required))
    table.add_row("Group IDs", ", ".join(map(str, approval_rule.group_ids)))

    console.print(table)

    console.print("\n[bold]Repository Settings:[/bold]")
    for key, value in repository_settings.to_api_dict().items():
        console.print(f"  • {key}: [green]{value}[/green]")

    if push_rules:
        console.print("\n[bold]Push Rules:[/bold]")
        for key, value in push_rules.to_api_dict().items():
            console.print(f"  • {key}: [green]{value}[/green]")

    console.print()


def main() -> None:
    """Main CLI entry point."""
    args = parse_args()
    setup_logging(args.verbose)

    try:
        settings_kwargs = {}
        if args.gitlab_url:
            settings_kwargs["url"] = args.gitlab_url
        if args.token:
            settings_kwargs["token"] = args.token

        try:
            settings = Settings(**settings_kwargs)
        except Exception as e:
            print(
                f"Configuration error: {e}\n"
                "Please provide --token or set GITLAB_TOKEN environment variable.",
                file=sys.stderr,
            )
            sys.exit(1)

        repository_settings = RepositorySettings()
        approval_rule = ApprovalRule(
            name=args.rule_name,
            approvals_required=args.approvals_required,
            group_ids=[args.group_id],
        )

        # Build push rules if any are provided
        push_rules = None
        if any(
            [
                args.commit_message_regex,
                args.branch_name_regex,
                args.author_email_regex,
                args.reject_unsigned_commits,
            ]
        ):
            push_rules = PushRules(
                commit_message_regex=args.commit_message_regex,
                branch_name_regex=args.branch_name_regex,
                author_email_regex=args.author_email_regex,
                reject_unsigned_commits=args.reject_unsigned_commits,
            )

        if args.dry_run:
            print_dry_run_summary(args.projects, repository_settings, approval_rule, push_rules)
            return

        client = GitLabClient(settings)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(
                f"Configuring {len(args.projects)} project(s)...",
                total=len(args.projects),
            )

            for project_id in args.projects:
                progress.update(task, description=f"Configuring project {project_id}...")
                client.configure_project(project_id, repository_settings, approval_rule, push_rules)
                progress.advance(task)

        console.print(
            f"\n[bold green]✓[/bold green] Successfully configured {len(args.projects)} project(s)",
        )

    except GitLabConfiguratorError as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        print(f"\nUnexpected error: {e}", file=sys.stderr)
        if args.verbose:
            console.print_exception()
        sys.exit(1)


if __name__ == "__main__":
    main()
