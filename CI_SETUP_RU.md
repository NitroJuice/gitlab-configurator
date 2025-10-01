# Руководство по настройке CI/CD

## Принцип работы

```
Push в master → Build → Tests + DRY-RUN → Manual: Apply Frontend → Manual: Apply Backend
```

Пайплайн:
1. **Build** - сборка инструмента
2. **Test** - проверка качества кода
3. **Dry-run** - предпросмотр изменений для frontend и backend (отдельные jobs)
4. **Apply** - ручное применение настроек для frontend или backend

## Быстрая настройка

### 1. Конфигурация проектов

Отредактируйте `config.env`:

```bash
vi config.env
```

Frontend проекты:
```bash
FRONTEND_PROJECT_IDS="123 456"
FRONTEND_APPROVAL_GROUP_ID="100"
FRONTEND_APPROVALS_REQUIRED="2"
FRONTEND_APPROVAL_RULE_NAME="Frontend Code Review"
```

Backend проекты:
```bash
BACKEND_PROJECT_IDS="789 1011"
BACKEND_APPROVAL_GROUP_ID="200"
BACKEND_APPROVALS_REQUIRED="2"
BACKEND_APPROVAL_RULE_NAME="Backend Code Review"
```

Правила push (применяются ко всем проектам):
```bash
# Формат сообщений коммитов (conventional commits)
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Именование веток
BRANCH_NAME_REGEX="^(main|develop|master|feature/.+|bugfix/.+|hotfix/.+)$"

# Валидация email автора
AUTHOR_EMAIL_REGEX=".+@.+\..+"

# Отклонение неподписанных коммитов
REJECT_UNSIGNED_COMMITS="false"
```

### 2. Добавление GitLab токена

**Settings > CI/CD > Variables** → Добавить:

- **Key**: `GITLAB_TOKEN`
- **Value**: `glpat-xxxxx` (ваш токен)
- **Flags**: Protect, Mask

Создание токена:
1. GitLab > User Settings > Access Tokens
2. Name: "CI/CD Configurator"
3. Scope: `api`
4. Role: Maintainer на целевых проектах

### 3. Push в master

```bash
git add config.env .gitlab-ci.yml
git commit -m "Configure GitLab projects"
git push origin main
```

## Использование

### Автоматический Dry-Run (Test стадия)

При merge в master пайплайн автоматически показывает 2 preview jobs:

1. **test:dry-run-frontend** - предпросмотр для frontend проектов
2. **test:dry-run-backend** - предпросмотр для backend проектов

Оба запускаются автоматически и показывают, что будет настроено.

### Ручное применение (Apply стадия)

После проверки dry-runs запустите вручную:

**Для Frontend:**
1. CI/CD > Pipelines > Последний пайплайн
2. Найдите job `apply:frontend`
3. Нажмите Play

**Для Backend:**
1. CI/CD > Pipelines > Последний пайплайн
2. Найдите job `apply:backend`
3. Нажмите Play

Можно применить frontend и backend отдельно или оба сразу.

## Поиск ID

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

## Что настраивается

**Настройки репозитория (все проекты):**
- Требовать успешный pipeline перед merge
- Требовать разрешения всех обсуждений
- Удалять source ветку после merge
- Всегда использовать squash коммитов
- Использовать merge commits

**Правила аппрувов:**
- Frontend проекты → Frontend review группа
- Backend проекты → Backend review группа
- Настраиваемое количество аппрувов для каждого типа

**Push правила (все проекты):**
- Валидация сообщений коммитов (conventional commits)
- Валидация имен веток
- Валидация email автора
- Опционально: отклонение неподписанных коммитов

## Визуализация пайплайна

```
Push в master
    ↓
┌─────────────────┐
│     BUILD       │  Сборка пакета
└─────────────────┘
    ↓
┌─────────────────┐
│     TEST        │
│  • Unit tests   │
│  • Lint         │
│  • Type check   │
│  • Dry-run FE   │  ← Предпросмотр frontend изменений
│  • Dry-run BE   │  ← Предпросмотр backend изменений
└─────────────────┘
    ↓
┌─────────────────┐
│ APPLY (MANUAL)  │
│  • Frontend     │  ← Нажать для применения
│  • Backend      │  ← Нажать для применения
└─────────────────┘
```

## Пример config.env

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

## Примеры Push Rules

**Conventional Commits:**
```bash
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Принимает:
# ✓ feat: add new feature
# ✓ fix(auth): resolve login issue
# ✓ docs: update README
# ✗ random commit  (отклонено)
```

**Именование веток:**
```bash
BRANCH_NAME_REGEX="^(main|develop|feature/.+|bugfix/.+)$"

# Принимает:
# ✓ feature/user-auth
# ✓ bugfix/fix-login
# ✓ main
# ✗ random-branch  (отклонено)
```

**Валидация Email:**
```bash
AUTHOR_EMAIL_REGEX=".+@company\.com$"

# Принимает:
# ✓ developer@company.com
# ✗ personal@gmail.com  (отклонено)
```

## Устранение неполадок

**"GITLAB_TOKEN not set"**
→ Добавьте в Settings > CI/CD > Variables

**"Project not found"**
→ Проверьте корректность project ID и доступ токена

**"403 Forbidden on push_rules"**
→ Push rules требуют GitLab Premium/Ultimate tier

**Dry-run jobs не отображаются**
→ Jobs выполняются только на ветке `master`/`main`

## Пример рабочего процесса

```bash
# День 1: Настройка frontend
vi config.env  # Добавить frontend проекты
git add config.env
git commit -m "Configure frontend projects"
git push origin main

# Проверить пайплайн → Просмотреть dry-run → Применить frontend

# День 2: Добавление backend
vi config.env  # Добавить backend проекты
git add config.env
git commit -m "Configure backend projects"
git push origin main

# Проверить пайплайн → Просмотреть dry-runs → Применить backend

# Готово! Frontend и backend настроены с разными группами аппрувов
```

## Преимущества

- Раздельные группы аппрувов для frontend/backend
- Различное количество аппрувов для разных типов проектов
- Push rules для соблюдения стандартов коммитов
- Предпросмотр изменений перед применением (dry-run)
- Выборочное применение настроек
- Вся конфигурация в одном файле - легко проверять и изменять
