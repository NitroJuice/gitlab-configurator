# Быстрый старт

## Установка

```bash
cd gitlab-configurator
poetry install
```

## Базовое использование

### 1. Настройка GitLab токена

```bash
# Вариант 1: Переменная окружения
export GITLAB_TOKEN="your-token-here"

# Вариант 2: Создание .env файла
cp .env.example .env
# Отредактируйте .env и добавьте токен
```

### 2. Запуск dry-run для предпросмотра изменений

```bash
poetry run gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100 \
  --dry-run
```

### 3. Применение конфигурации

```bash
poetry run gitlab-configurator \
  --projects 123 456 789 \
  --group-id 100
```

### 4. Пользовательские настройки

```bash
poetry run gitlab-configurator \
  --projects 123 \
  --group-id 100 \
  --approvals-required 3 \
  --rule-name "Security Team Review" \
  --gitlab-url https://gitlab.company.com \
  --verbose
```

## Разработка

### Запуск всех проверок качества

```bash
# Форматирование кода
poetry run ruff format .

# Линтинг кода
poetry run ruff check . --fix

# Проверка типов
poetry run mypy src/

# Запуск тестов с покрытием
poetry run pytest

# Запуск всех pre-commit хуков
poetry run pre-commit run --all-files
```

### Установка как editable пакета

```bash
poetry install
# Теперь можно использовать команду 'gitlab-configurator' напрямую
gitlab-configurator --help
```

## Частые задачи

### Настройка репозитория для вашей организации

Отредактируйте `src/gitlab_configurator/models.py` для изменения настроек по умолчанию:

```python
class RepositorySettings(BaseModel):
    only_allow_merge_if_pipeline_succeeds: bool = Field(default=True)
    only_allow_merge_if_all_discussions_are_resolved: bool = Field(default=True)
    # ... настройте значения по умолчанию
```

### Использование как библиотеки

```python
from gitlab_configurator import GitLabClient, Settings, RepositorySettings, ApprovalRule

# Инициализация
settings = Settings(
    url="https://gitlab.com",
    token="your-token"
)
client = GitLabClient(settings)

# Настройка проекта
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

## Устранение неполадок

### Poetry не найден
```bash
curl -sSL https://install.python-poetry.org | python3 -
export PATH="$HOME/.local/bin:$PATH"
```

### Ошибки MyPy
```bash
poetry run mypy src/ --no-error-summary --show-error-codes
```

### Тесты не проходят
```bash
poetry run pytest -v --tb=short
```

## Следующие шаги

1. Прочитайте полную документацию в [README_RU.md](README_RU.md)
2. Изучите [CI_SETUP_RU.md](CI_SETUP_RU.md) для настройки CI/CD
3. Просмотрите [pyproject.toml](pyproject.toml) для всех опций конфигурации
4. Изучите каталог [tests/](tests/) для примеров использования
