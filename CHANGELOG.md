# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-XX

### Added
- Initial release of GitLab Configurator
- Bulk configuration of GitLab projects
- Repository settings management
  - Pipeline success requirement before merge
  - All discussions resolved requirement
  - Automatic source branch removal
  - Squash commits configuration
  - Merge method configuration
- Approval rules management
  - Create/update approval rules
  - Group-based approvals
  - User-based approvals (future support)
- Rich CLI with progress indicators
- Dry-run mode for preview
- Comprehensive error handling
- Type-safe implementation with Pydantic
- Full test coverage for models
- Poetry-based dependency management
- Pre-commit hooks integration
- Ruff linting and formatting
- MyPy strict type checking

### Features
- Environment variable configuration support
- Automatic retry logic for transient failures
- Detailed logging with configurable verbosity
- Beautiful terminal output with Rich library
