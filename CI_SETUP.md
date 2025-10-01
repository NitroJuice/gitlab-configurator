# CI/CD Setup - Quick Guide

## How It Works

```
Push to master → Build → Tests + DRY-RUN (shows preview) → MANUAL: Apply configuration
```

The pipeline:
1. **Builds** the tool
2. **Tests** code quality
3. **Dry-run** shows what will change (automatic)
4. **Apply** actually configures projects (manual trigger required)

## Setup (2 steps!)

### 1. Configure Projects

Edit `config.env` with your settings:

```bash
vi config.env
```

```bash
# Your project IDs (space-separated)
PROJECT_IDS="123 456 789"

# Your approval group ID
APPROVAL_GROUP_ID="100"

# Number of approvals needed
APPROVALS_REQUIRED="2"

# Rule name
APPROVAL_RULE_NAME="Code Review Group"

# GitLab URL
GITLAB_URL="https://gitlab.com"
```

**Finding IDs:**

```bash
# Project ID - from GitLab UI
Project > Settings > General > Project ID: 12345

# Group ID - from GitLab UI
Group > Settings > General > Group ID: 789
```

### 2. Add Token in GitLab

**Settings > CI/CD > Variables** → Add variable:

- **Key**: `GITLAB_TOKEN`
- **Value**: `glpat-xxxxxxxxxxxxx` (your token)
- **Flags**: ✅ Protect variable, ✅ Mask variable

**Create token:**
1. GitLab > User Settings > Access Tokens
2. Name: "CI/CD Configurator"
3. Scope: `api` ✓
4. Role: Maintainer on projects
5. Create token

## Usage

### Automatic Preview (Dry-Run)

On every merge to master, the pipeline automatically runs a **dry-run** in the test stage:

```
✓ Shows what will be configured
✗ Does NOT apply any changes
```

View the dry-run output in: **CI/CD > Pipelines > test:dry-run job**

### Manual Apply

After reviewing the dry-run:

1. Go to: **CI/CD > Pipelines**
2. Click on the pipeline
3. Find `apply:configure` job
4. Click **▶ Play**
5. Configuration is applied!

## Pipeline Stages

```
┌──────────┐
│  BUILD   │  Builds the package
└──────────┘
     ↓
┌──────────┐
│  TEST    │  • Unit tests
│          │  • Lint & type check
│          │  • DRY-RUN (preview) ← Shows what will change
└──────────┘
     ↓
┌──────────┐
│  APPLY   │  MANUAL: Apply configuration to projects
└──────────┘
```

## What Gets Configured

**Repository Settings:**
- ✅ Require pipeline success before merge
- ✅ Require all discussions resolved
- ✅ Remove source branch after merge
- ✅ Always squash commits
- ✅ Use merge commits

**Approval Rules:**
- Creates/updates approval rule
- Assigns approval group
- Sets required approval count

## Example Workflow

```bash
# 1. Edit configuration
vi config.env

# 2. Commit and push
git add config.env
git commit -m "Configure projects 123, 456, 789"
git push origin master

# 3. Pipeline runs automatically
# View: CI/CD > Pipelines

# 4. Check dry-run output
# Click: test:dry-run job

# 5. If looks good, apply changes
# Click: apply:configure > Play ▶
```

## Troubleshooting

### "GITLAB_TOKEN not set"

Add in GitLab: **Settings > CI/CD > Variables**

### "Project not found"

Verify project ID and token has access:
```bash
curl --header "PRIVATE-TOKEN: $TOKEN" \
     "https://gitlab.com/api/v4/projects/123"
```

### Manual job not visible

`apply:configure` only appears on `master`/`main` branch

### 403 Forbidden

Token needs:
- `api` scope
- Maintainer role on target projects

## Tips

- ✅ **Always review dry-run** before applying
- ✅ **Test with 1-2 projects first**
- ✅ **Commit config.env** (no secrets!)
- ✅ **Never commit token** (use CI/CD variables)

---

**Quick Example:**

```bash
# Configure
echo 'PROJECT_IDS="100 200"' > config.env
echo 'APPROVAL_GROUP_ID="50"' >> config.env
echo 'APPROVALS_REQUIRED="2"' >> config.env
echo 'APPROVAL_RULE_NAME="Code Review"' >> config.env
echo 'GITLAB_URL="https://gitlab.com"' >> config.env

# Push
git add config.env .gitlab-ci.yml
git commit -m "Configure projects"
git push origin master

# Add GITLAB_TOKEN in GitLab UI

# Watch pipeline, review dry-run, click apply!
```

Done! 🎉
