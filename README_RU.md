# GitLab Configurator

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)

Профессиональный инструмент для массовой настройки проектов GitLab с управлением правилами аппрувов и настройками репозитория.

## Возможности

Инструмент позволяет:
- Настраивать несколько проектов GitLab одной командой
- Использовать различные группы аппрувов для frontend и backend проектов
- Применять правила push (валидация коммитов, веток, email авторов)
- Предпросматривать изменения перед применением (dry-run режим)

Реализовано с использованием современного стека: Poetry, Pydantic, MyPy (strict mode), Ruff, pytest.

## Установка

### Использование Poetry (рекомендуется)

```bash
cd gitlab-configurator
poetry install
poetry shell
```

### Использование pip

```bash
cd gitlab-configurator
pip install -e .
```

## Настройка CI/CD

Подробное руководство по настройке CI/CD см. в **[CI_SETUP_RU.md](CI_SETUP_RU.md)**

Краткая настройка:
1. Отредактируйте `config.env` с вашими ID проектов
2. Добавьте `GITLAB_TOKEN` в GitLab: Settings > CI/CD > Variables
3. Запушьте в master - пайплайн запустится автоматически

## Конфигурация

### Переменные окружения

Создайте `.env` файл или экспортируйте переменные:

```bash
export GITLAB_URL="https://gitlab.com"
export GITLAB_TOKEN="your-personal-access-token"
```

### GitLab токен

Создайте personal access token с правами `api`:
1. GitLab → Settings → Access Tokens
2. Создайте токен с scope `api`
3. Сохраните токен

## Использование

### Рабочий процесс через CI/CD (рекомендуется)

**1. Редактирование конфигурации**

```bash
vi config.env
```

Настройка frontend проектов:
```bash
FRONTEND_PROJECT_IDS="123 456"
FRONTEND_APPROVAL_GROUP_ID="100"
FRONTEND_APPROVALS_REQUIRED="2"
FRONTEND_APPROVAL_RULE_NAME="Frontend Code Review"
```

Настройка backend проектов:
```bash
BACKEND_PROJECT_IDS="789 1011"
BACKEND_APPROVAL_GROUP_ID="200"
BACKEND_APPROVALS_REQUIRED="2"
BACKEND_APPROVAL_RULE_NAME="Backend Code Review"
```

Настройка правил push (применяются ко всем проектам):
```bash
# Формат коммитов (conventional commits)
COMMIT_MESSAGE_REGEX="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{3,}"

# Именование веток
BRANCH_NAME_REGEX="^(main|develop|feature/.+|bugfix/.+|hotfix/.+)$"

# Валидация email автора
AUTHOR_EMAIL_REGEX=".+@.+\..+"
```

**2. Коммит и push**

```bash
git add config.env
git commit -m "Configure projects 123, 456, 789"
git push origin feature-branch
```

**3. Создание Merge Request**

Создайте MR в ветку `master` в GitLab.

**4. Автоматический запуск пайплайна**

После merge в master выполняются стадии:
- Build - сборка пакета
- Test - тесты и dry-run для frontend и backend (preview изменений)
- Apply - ручное применение настроек (отдельно для frontend и backend)

**5. Проверка dry-run вывода**

Проверьте два отдельных job:
- `test:dry-run-frontend` - предпросмотр для frontend проектов
- `test:dry-run-backend` - предпросмотр для backend проектов

**6. Применение изменений (вручную)**

Запустите нужные job:
- Frontend: нажмите Play на `apply:frontend`
- Backend: нажмите Play на `apply:backend`

Можно применить настройки отдельно или для обоих типов проектов.

### Использование CLI (локально)

Базовое использование:

```bash
gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100
```

Расширенное использование:

```bash
gitlab-configurator \
  --projects 123 456 \
  --group-id 100 \
  --approvals-required 3 \
  --rule-name "Security Review" \
  --gitlab-url https://gitlab.example.com \
  --token your-token-here
```

Dry-run режим:

```bash
gitlab-configurator \
  --projects 123 456 \
  --group-id 100 \
  --dry-run
```

Подробное логирование:

```bash
gitlab-configurator \
  --projects 123 \
  --group-id 100 \
  --verbose
```

## Настройки репозитория по умолчанию

Инструмент настраивает следующие параметры:
- Требовать успешный pipeline перед merge
- Требовать разрешения всех обсуждений перед merge
- Удалять source ветку после merge
- Всегда использовать squash при merge
- Использовать merge commits (не fast-forward)

## Разработка

### Настройка окружения разработки

```bash
poetry install
poetry run pre-commit install
```

### Инструменты качества кода

```bash
# Форматирование кода
poetry run ruff format .

# Линтинг
poetry run ruff check .

# Проверка типов
poetry run mypy src/

# Запуск тестов
poetry run pytest

# Тесты с покрытием
poetry run pytest --cov=gitlab_configurator --cov-report=html
```

### Pre-commit хуки

```bash
poetry run pre-commit run --all-files
```

Включенные проверки:
- Удаление trailing whitespace
- Исправление end-of-file
- Валидация YAML/JSON/TOML
- Форматирование и линтинг Ruff
- Проверка типов MyPy

## Структура проекта

```
gitlab-configurator/
├── src/
│   └── gitlab_configurator/
│       ├── __init__.py       # Инициализация пакета
│       ├── cli.py            # Command-line interface
│       ├── client.py         # GitLab API клиент
│       ├── config.py         # Управление конфигурацией
│       ├── exceptions.py     # Кастомные исключения
│       ├── models.py         # Pydantic модели данных
│       └── py.typed          # Маркер type checking
├── scripts/
│   ├── __init__.py
│   └── deploy.py             # Скрипт деплоя для CI/CD
├── tests/
│   ├── __init__.py
│   └── test_models.py        # Тесты моделей
├── .gitlab-ci.yml            # GitLab CI/CD пайплайн
├── deploy-config.yaml        # Конфигурация деплоя
├── pyproject.toml            # Конфигурация проекта
├── CI_SETUP_RU.md            # Руководство по CI/CD
└── README_RU.md              # Документация
```

## API Reference

### GitLabClient

```python
from gitlab_configurator import GitLabClient, Settings, RepositorySettings, ApprovalRule

# Инициализация клиента
settings = Settings(url="https://gitlab.com", token="your-token")
client = GitLabClient(settings)

# Настройка проекта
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

## Обработка ошибок

Инструмент предоставляет детальные сообщения об ошибках:
- **GitLabAPIError**: ошибки API запросов
- **ProjectNotFoundError**: неверный ID проекта
- **ApprovalRuleError**: ошибки операций с approval rules
- **ConfigurationError**: неверная конфигурация

## Устранение неполадок

### Ошибки аутентификации

```
Error: Configuration error: token field required
```
Установите переменную окружения `GITLAB_TOKEN` или используйте флаг `--token`.

### Проект не найден

```
Error: Project 123 not found
```
Проверьте ID проекта и права доступа токена.

### API Rate Limiting

Клиент включает автоматическую логику повторных попыток с exponential backoff для rate limiting (HTTP 429).

## Лицензия

MIT License - см. файл LICENSE.
