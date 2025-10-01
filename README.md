# GitLab Configurator

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)

Professional utility for bulk-configuring GitLab projects with repository settings and approval rules.

## Features

- 🚀 **Bulk Configuration**: Configure multiple GitLab projects in one command
- 🎯 **Frontend/Backend Separation**: Different approval groups for frontend and backend projects
- 🔒 **Type-Safe**: Full type hints and Pydantic models for data validation
- 📋 **Push Rules**: Enforce commit messages, branch names, and author email patterns
- 🎨 **Rich CLI**: Beautiful terminal output with progress indicators
- 🔄 **Retry Logic**: Automatic retries for transient API failures
- 📝 **Comprehensive Logging**: Detailed logging with configurable verbosity
- ✅ **Well-Tested**: Comprehensive test coverage with pytest
- 🛠️ **Modern Tooling**: Poetry, Ruff, MyPy, and pre-commit hooks

## Installation

### Using Poetry (Recommended)

```bash
# Clone or navigate to the project
cd gitlab-configurator

# Install with Poetry
poetry install

# Activate the virtual environment
poetry shell
```

### CI/CD Setup (One-time)

For initial GitLab CI/CD setup, see **[CI/CD Setup Guide](CI_SETUP.md)**

**Quick setup:**
1. Edit `config.env` with your project IDs
2. Add `GITLAB_TOKEN` in GitLab: Settings > CI/CD > Variables
3. Push to master - pipeline runs automatically!

### Using pip

```bash
cd gitlab-configurator
pip install -e .
```

## Configuration

### Environment Variables

Create a `.env` file or export environment variables:

```bash
export GITLAB_URL="https://gitlab.com"  # Optional, defaults to gitlab.com
export GITLAB_TOKEN="your-personal-access-token"  # Required
```

### GitLab Token

Create a personal access token with `api` scope:
1. Go to GitLab → Settings → Access Tokens
2. Create token with `api` scope
3. Save token securely

## Usage

### Developer Workflow (CI/CD)

The recommended way to use this tool is through the GitLab CI/CD pipeline:

**1. Edit Configuration**

```bash
vi config.env
```

Configure **frontend projects** (with frontend reviewers):
```bash
FRONTEND_PROJECT_IDS="123 456"
FRONTEND_APPROVAL_GROUP_ID="100"         # Frontend reviewers group
FRONTEND_APPROVALS_REQUIRED="2"
FRONTEND_APPROVAL_RULE_NAME="Frontend Code Review"
```

Configure **backend projects** (with backend reviewers):
```bash
BACKEND_PROJECT_IDS="789 1011"
BACKEND_APPROVAL_GROUP_ID="200"          # Backend reviewers group
BACKEND_APPROVALS_REQUIRED="2"
BACKEND_APPROVAL_RULE_NAME="Backend Code Review"
```

Configure **push rules** (applied to all projects):
```bash
# Enforce conventional commits
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Enforce branch naming
BRANCH_NAME_REGEX="^(main|develop|feature/.+|bugfix/.+|hotfix/.+)$"

# Validate author email
AUTHOR_EMAIL_REGEX=".+@.+\..+"
```

**2. Commit and Push**

```bash
git add config.env
git commit -m "Configure projects 123, 456, 789"
git push origin feature-branch
```

**3. Create Merge Request**

Create MR to `master` branch in GitLab.

**4. Pipeline Runs Automatically**

After merge to master:
- ✅ **Build** stage - Builds the package
- ✅ **Test** stage - Runs tests + **DRY-RUN** for both frontend and backend
- ⏸️ **Apply** stage - Manual triggers for frontend and backend separately

**5. Review Dry-Run Output**

Check **TWO separate jobs** to see what will change:
- **CI/CD > Pipelines > test:dry-run-frontend** - Frontend projects preview
- **CI/CD > Pipelines > test:dry-run-backend** - Backend projects preview

```
DRY RUN MODE - No changes will be applied

          Planned Configuration
┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Setting            ┃ Value           ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ Projects           │ 123, 456, 789   │
│ Approval Rule Name │ Code Review     │
│ Approvals Required │ 2               │
│ Group IDs          │ 100             │
└────────────────────┴─────────────────┘

Repository Settings:
  • only_allow_merge_if_pipeline_succeeds: True
  • only_allow_merge_if_all_discussions_are_resolved: True
  • remove_source_branch_after_merge: True
  • squash_option: always
  • merge_method: merge
```

**6. Apply Changes (Manual)**

Apply to frontend, backend, or both:

- **Frontend**: Click **▶ Play** on `apply:frontend` job
- **Backend**: Click **▶ Play** on `apply:backend` job

You can apply them **separately** or **both**!

**Complete Example:**

```bash
# 1. Edit config
vi config.env
# Add:
# FRONTEND_PROJECT_IDS="100 200"
# FRONTEND_APPROVAL_GROUP_ID="10"
# BACKEND_PROJECT_IDS="300 400"
# BACKEND_APPROVAL_GROUP_ID="20"
# COMMIT_MESSAGE_REGEX="^(feat|fix): .+"

# 2. Commit
git add config.env
git commit -m "Configure frontend and backend projects"

# 3. Push and merge to master
git push origin main

# 4. Check dry-runs in GitLab pipeline:
#    - test:dry-run-frontend (shows frontend changes)
#    - test:dry-run-backend (shows backend changes)

# 5. Apply (choose one or both):
#    - Click apply:frontend (for frontend projects)
#    - Click apply:backend (for backend projects)

# Done! Projects configured with different approval groups!
```

### CLI Usage (Local/Manual)

You can also run the tool directly from command line:

**Basic Usage:**

```bash
gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100
```

### Advanced Usage

```bash
gitlab-configurator \
  --projects 123 456 \
  --group-id 100 \
  --approvals-required 3 \
  --rule-name "Security Review" \
  --gitlab-url https://gitlab.example.com \
  --token your-token-here
```

### Dry Run

Preview changes without applying them:

```bash
gitlab-configurator \
  --projects 123 456 \
  --group-id 100 \
  --dry-run
```

### Verbose Logging

Enable detailed logging for debugging:

```bash
gitlab-configurator \
  --projects 123 \
  --group-id 100 \
  --verbose
```

## Default Repository Settings

The tool configures the following repository settings:

- ✅ Require pipeline success before merge
- ✅ Require all discussions resolved before merge
- ✅ Remove source branch after merge
- ✅ Always squash commits when merging
- ✅ Use merge commits (not fast-forward)

## Development

### Setup Development Environment

```bash
# Install with development dependencies
poetry install

# Install pre-commit hooks
poetry run pre-commit install
```

### Code Quality Tools

```bash
# Format code with Ruff
poetry run ruff format .

# Lint code
poetry run ruff check .

# Type check with MyPy
poetry run mypy src/

# Run tests
poetry run pytest

# Run tests with coverage
poetry run pytest --cov=gitlab_configurator --cov-report=html
```

### Pre-commit Hooks

The project uses pre-commit hooks for automatic code quality checks:

```bash
# Run manually on all files
poetry run pre-commit run --all-files
```

Hooks include:
- Trailing whitespace removal
- End-of-file fixer
- YAML/JSON/TOML validation
- Ruff formatting and linting
- MyPy type checking

## Project Structure

```
gitlab-configurator/
├── src/
│   └── gitlab_configurator/
│       ├── __init__.py       # Package initialization
│       ├── cli.py            # Command-line interface
│       ├── client.py         # GitLab API client
│       ├── config.py         # Configuration management
│       ├── exceptions.py     # Custom exceptions
│       ├── models.py         # Pydantic data models
│       └── py.typed          # Type checking marker
├── scripts/
│   ├── __init__.py
│   └── deploy.py             # Deployment script for CI/CD
├── tests/
│   ├── __init__.py
│   └── test_models.py        # Model tests
├── .gitlab-ci.yml            # GitLab CI/CD pipeline
├── deploy-config.yaml        # Deployment configuration
├── .gitignore
├── .pre-commit-config.yaml   # Pre-commit configuration
├── pyproject.toml            # Project configuration
├── CI_CD.md                  # CI/CD setup guide
└── README.md
```

## API Reference

### GitLabClient

```python
from gitlab_configurator import GitLabClient, Settings, RepositorySettings, ApprovalRule

# Initialize client
settings = Settings(url="https://gitlab.com", token="your-token")
client = GitLabClient(settings)

# Configure project
repository_settings = RepositorySettings()
approval_rule = ApprovalRule(
    name="Code Review",
    approvals_required=2,
    group_ids=[100]
)

client.configure_project(
    project_id=123,
    repository_settings=repository_settings,
    approval_rule=approval_rule
)
```

## Error Handling

The tool provides detailed error messages for common issues:

- **GitLabAPIError**: API request failures
- **ProjectNotFoundError**: Invalid project ID
- **ApprovalRuleError**: Approval rule operation failures
- **ConfigurationError**: Invalid configuration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and code quality checks
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Troubleshooting

### Authentication Issues

```
Error: Configuration error: token field required
```
→ Set `GITLAB_TOKEN` environment variable or use `--token` flag

### Project Not Found

```
Error: Project 123 not found
```
→ Verify project ID and token permissions

### API Rate Limiting

The client includes automatic retry logic with exponential backoff for rate limiting (HTTP 429).

## Support

For issues and questions:
- Create an issue on GitHub
- Check GitLab API documentation: https://docs.gitlab.com/ee/api/

---

**Built with ❤️ using Python, Poetry, and modern development practices**
