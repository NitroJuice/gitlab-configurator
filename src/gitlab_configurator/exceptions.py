"""Custom exceptions for GitLab Configurator."""


class GitLabConfiguratorError(Exception):
    """Base exception for all GitLab Configurator errors."""


class GitLabAPIError(GitLabConfiguratorError):
    """Raised when GitLab API request fails."""

    def __init__(self, status_code: int, message: str, url: str) -> None:
        self.status_code = status_code
        self.message = message
        self.url = url
        super().__init__(f"GitLab API error ({status_code}) for {url}: {message}")


class ConfigurationError(GitLabConfiguratorError):
    """Raised when configuration is invalid."""


class ProjectNotFoundError(GitLabConfiguratorError):
    """Raised when a GitLab project is not found."""

    def __init__(self, project_id: int) -> None:
        self.project_id = project_id
        super().__init__(f"Project {project_id} not found")


class ApprovalRuleError(GitLabConfiguratorError):
    """Raised when approval rule operation fails."""
