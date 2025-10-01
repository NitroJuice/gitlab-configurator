# История изменений

Все значимые изменения проекта документируются в этом файле.

Формат основан на [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
версионирование следует [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2025-01-XX

### Добавлено
- Разделение frontend/backend проектов с различными группами аппрувов
- Поддержка push rules
  - Валидация сообщений коммитов (regex)
  - Валидация имен веток (regex)
  - Валидация email автора (regex)
  - Опция отклонения неподписанных коммитов
- Раздельные CI/CD jobs для frontend и backend
  - test:dry-run-frontend - предпросмотр для frontend
  - test:dry-run-backend - предпросмотр для backend
  - apply:frontend - применение настроек frontend
  - apply:backend - применение настроек backend
- Флаги CLI для push rules
  - --commit-message-regex
  - --branch-name-regex
  - --author-email-regex
  - --reject-unsigned-commits
- API методы для push rules
  - get_push_rules()
  - create_push_rules()
  - update_push_rules()
  - upsert_push_rules()

### Изменено
- config.env теперь содержит секции frontend/backend
- configure_project() принимает параметр push_rules
- Обновлена документация с примерами frontend/backend workflow
- Расширено CI_SETUP руководство с детальными примерами

## [0.1.0] - 2025-01-XX

### Добавлено
- Первый релиз GitLab Configurator
- Массовая настройка проектов GitLab
- Управление настройками репозитория
  - Требование успешного pipeline перед merge
  - Требование разрешения всех обсуждений
  - Автоматическое удаление source ветки
  - Настройка squash коммитов
  - Настройка метода merge
- Управление правилами аппрувов
  - Создание/обновление approval rules
  - Групповые аппрувы
  - Пользовательские аппрувы (будущая поддержка)
- Rich CLI с индикаторами прогресса
- Режим dry-run для предпросмотра
- Комплексная обработка ошибок
- Type-safe реализация с Pydantic
- Полное покрытие тестами моделей
- Управление зависимостями через Poetry
- Интеграция pre-commit хуков
- Линтинг и форматирование Ruff
- Строгая проверка типов MyPy

### Функционал
- Поддержка конфигурации через переменные окружения
- Автоматическая логика повторных попыток для временных сбоев
- Детальное логирование с настраиваемой подробностью
- Красивый вывод в терминал с библиотекой Rich
