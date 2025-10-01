# Quick Start Guide

## Installation

```bash
cd gitlab-configurator
poetry install
```

## Basic Usage

### 1. Set up your GitLab token

```bash
# Option 1: Environment variable
export GITLAB_TOKEN="your-token-here"

# Option 2: Create .env file
cp .env.example .env
# Edit .env and add your token
```

### 2. Run dry-run to preview changes

```bash
poetry run gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100 \
  --dry-run
```

### 3. Apply configuration

```bash
poetry run gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100
```

### 4. Custom settings

```bash
poetry run gitlab-configurator \
  --projects 123 \
  --group-id 100 \
  --approvals-required 3 \
  --rule-name "Security Team Review" \
  --gitlab-url https://gitlab.company.com \
  --verbose
```

## Development

### Run all quality checks

```bash
# Format code
poetry run ruff format .

# Lint code
poetry run ruff check . --fix

# Type check
poetry run mypy src/

# Run tests with coverage
poetry run pytest

# Run all pre-commit hooks
poetry run pre-commit run --all-files
```

### Install as editable package

```bash
poetry install
# Now you can use 'gitlab-configurator' command directly
gitlab-configurator --help
```

## Common Tasks

### Configure repository for your organization

Edit `src/gitlab_configurator/models.py` to change default repository settings:

```python
class RepositorySettings(BaseModel):
    only_allow_merge_if_pipeline_succeeds: bool = Field(default=True)
    only_allow_merge_if_all_discussions_are_resolved: bool = Field(default=True)
    # ... customize defaults
```

### Add new approval rule options

Edit `src/gitlab_configurator/models.py`:

```python
class ApprovalRule(BaseModel):
    name: str
    approvals_required: int
    group_ids: list[int] = Field(default_factory=list)
    user_ids: list[int] = Field(default_factory=list)  # Already supported!
```

### Use as a library

```python
from gitlab_configurator import GitLabClient, Settings, RepositorySettings, ApprovalRule

# Initialize
settings = Settings(
    url="https://gitlab.com",
    token="your-token"
)
client = GitLabClient(settings)

# Configure project
repo_settings = RepositorySettings()
approval_rule = ApprovalRule(
    name="Code Review",
    approvals_required=2,
    group_ids=[100]
)

client.configure_project(
    project_id=123,
    repository_settings=repo_settings,
    approval_rule=approval_rule
)
```

## Troubleshooting

### Poetry not found
```bash
curl -sSL https://install.python-poetry.org | python3 -
export PATH="$HOME/.local/bin:$PATH"
```

### MyPy errors
```bash
poetry run mypy src/ --no-error-summary --show-error-codes
```

### Tests failing
```bash
poetry run pytest -v --tb=short
```

## Next Steps

1. Read the full [README.md](README.md) for comprehensive documentation
2. Check [CHANGELOG.md](CHANGELOG.md) for version history
3. Review [pyproject.toml](pyproject.toml) for all configuration options
4. Explore the [tests/](tests/) directory for usage examples
