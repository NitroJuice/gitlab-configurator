# CI/CD Setup Guide

## 🎯 How It Works

```
Push to master → Build → Tests + DRY-RUN → Manual: Apply Frontend → Manual: Apply Backend
```

The pipeline:
1. **Builds** the tool
2. **Tests** code quality
3. **Dry-run** shows preview for frontend AND backend (separate jobs)
4. **Apply** - manually trigger frontend or backend configuration

## ⚡ Quick Setup

### 1. Configure Projects

Edit `config.env`:

```bash
vi config.env
```

**Frontend projects:**
```bash
FRONTEND_PROJECT_IDS="123 456"           # Your frontend project IDs
FRONTEND_APPROVAL_GROUP_ID="100"         # Frontend reviewers group
FRONTEND_APPROVALS_REQUIRED="2"
FRONTEND_APPROVAL_RULE_NAME="Frontend Code Review"
```

**Backend projects:**
```bash
BACKEND_PROJECT_IDS="789 1011"           # Your backend project IDs
BACKEND_APPROVAL_GROUP_ID="200"          # Backend reviewers group
BACKEND_APPROVALS_REQUIRED="2"
BACKEND_APPROVAL_RULE_NAME="Backend Code Review"
```

**Push rules (applied to ALL projects):**
```bash
# Commit message format (conventional commits)
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Branch naming
BRANCH_NAME_REGEX="^(main|develop|master|feature/.+|bugfix/.+|hotfix/.+)$"

# Author email validation
AUTHOR_EMAIL_REGEX=".+@.+\..+"

# Reject unsigned commits
REJECT_UNSIGNED_COMMITS="false"
```

### 2. Add GitLab Token

**Settings > CI/CD > Variables** → Add:

- **Key**: `GITLAB_TOKEN`
- **Value**: `glpat-xxxxx` (your token)
- **Flags**: ✅ Protect, ✅ Mask

**Create token:**
1. GitLab > User Settings > Access Tokens
2. Name: "CI/CD Configurator"
3. Scope: `api` ✓
4. Role: Maintainer on target projects

### 3. Push to Master

```bash
git add config.env .gitlab-ci.yml
git commit -m "Configure GitLab projects"
git push origin main
```

## 🚀 Usage

### Automatic Dry-Run (Test Stage)

On merge to master, pipeline automatically shows **2 preview jobs**:

**1. test:dry-run-frontend** - Preview for frontend projects
**2. test:dry-run-backend** - Preview for backend projects

Both run automatically and show what will be configured.

### Manual Apply (Apply Stage)

After reviewing dry-runs, manually trigger:

**For Frontend:**
1. CI/CD > Pipelines > Latest pipeline
2. Find `apply:frontend` job
3. Click **▶ Play**

**For Backend:**
1. CI/CD > Pipelines > Latest pipeline
2. Find `apply:backend` job
3. Click **▶ Play**

You can apply frontend and backend **separately** or **both**!

## 📋 Finding IDs

**Project ID:**
```bash
# GitLab UI: Project > Settings > General > Project ID: 12345

# API:
curl --header "PRIVATE-TOKEN: token" \
     "https://gitlab.com/api/v4/projects?search=myproject"
```

**Group ID:**
```bash
# GitLab UI: Group > Settings > General > Group ID: 789

# API:
curl --header "PRIVATE-TOKEN: token" \
     "https://gitlab.com/api/v4/groups?search=reviewers"
```

## 🔧 What Gets Configured

**Repository Settings (all projects):**
- ✅ Require pipeline success before merge
- ✅ Require all discussions resolved
- ✅ Remove source branch after merge
- ✅ Always squash commits
- ✅ Use merge commits

**Approval Rules:**
- Frontend projects → Frontend review group
- Backend projects → Backend review group
- Custom approval count per type

**Push Rules (all projects):**
- ✅ Commit message validation (conventional commits)
- ✅ Branch name validation
- ✅ Author email validation
- ✅ Optional: Reject unsigned commits

## 📊 Pipeline Visualization

```
Push to master
    ↓
┌─────────────────┐
│     BUILD       │  Build package
└─────────────────┘
    ↓
┌─────────────────┐
│     TEST        │
│  • Unit tests   │
│  • Lint         │
│  • Type check   │
│  • Dry-run FE   │  ← Preview frontend changes
│  • Dry-run BE   │  ← Preview backend changes
└─────────────────┘
    ↓
┌─────────────────┐
│ APPLY (MANUAL)  │
│  • Frontend     │  ← Click to apply
│  • Backend      │  ← Click to apply
└─────────────────┘
```

## 🎨 Example config.env

```bash
# Frontend
FRONTEND_PROJECT_IDS="10 20 30"
FRONTEND_APPROVAL_GROUP_ID="100"
FRONTEND_APPROVALS_REQUIRED="1"
FRONTEND_APPROVAL_RULE_NAME="UI/UX Review"

# Backend
BACKEND_PROJECT_IDS="40 50 60"
BACKEND_APPROVAL_GROUP_ID="200"
BACKEND_APPROVALS_REQUIRED="2"
BACKEND_APPROVAL_RULE_NAME="Backend Review"

# Push Rules
COMMIT_MESSAGE_REGEX="^(feat|fix|docs): .+"
BRANCH_NAME_REGEX="^(main|feature/.+|bugfix/.+)$"
AUTHOR_EMAIL_REGEX=".+@company\.com$"
REJECT_UNSIGNED_COMMITS="false"

# GitLab
GITLAB_URL="https://gitlab.com"
```

## 💡 Push Rules Examples

**Conventional Commits:**
```bash
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Accepts:
# ✓ feat: add new feature
# ✓ fix(auth): resolve login issue
# ✓ docs: update README
# ✗ random commit  (rejected)
```

**Branch Naming:**
```bash
BRANCH_NAME_REGEX="^(main|develop|feature/.+|bugfix/.+)$"

# Accepts:
# ✓ feature/user-auth
# ✓ bugfix/fix-login
# ✓ main
# ✗ random-branch  (rejected)
```

**Email Validation:**
```bash
AUTHOR_EMAIL_REGEX=".+@company\.com$"

# Accepts:
# ✓ developer@company.com
# ✗ personal@gmail.com  (rejected)
```

## 🐛 Troubleshooting

**"GITLAB_TOKEN not set"**
→ Add in Settings > CI/CD > Variables

**"Project not found"**
→ Check project ID is correct and token has access

**"403 Forbidden on push_rules"**
→ Push rules require GitLab Premium/Ultimate tier

**Dry-run jobs not showing**
→ Jobs only run on `master`/`main` branch

## 📝 Workflow Example

```bash
# Day 1: Configure frontend
vi config.env  # Add frontend projects
git add config.env
git commit -m "Configure frontend projects"
git push origin main

# Check pipeline → Review dry-run → Apply frontend

# Day 2: Add backend
vi config.env  # Add backend projects
git add config.env
git commit -m "Configure backend projects"
git push origin main

# Check pipeline → Review dry-runs → Apply backend

# Done! Both frontend and backend configured with different groups!
```

## 🎯 Benefits

- ✅ **Separate approval groups** for frontend/backend
- ✅ **Different approval counts** per project type
- ✅ **Push rules** enforce commit standards
- ✅ **Dry-run preview** before applying
- ✅ **Selective apply** - frontend or backend or both
- ✅ **All in config file** - easy to review and change

---

**Built for teams that need different review processes for different project types!** 🚀
