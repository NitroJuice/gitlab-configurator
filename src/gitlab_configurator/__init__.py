"""GitLab Configurator - Bulk configuration utility for GitLab projects."""

from gitlab_configurator.client import GitLabClient
from gitlab_configurator.config import Settings
from gitlab_configurator.exceptions import GitLabConfiguratorError
from gitlab_configurator.models import ApprovalRule, RepositorySettings

__version__ = "0.1.0"

__all__ = [
    "ApprovalRule",
    "GitLabClient",
    "GitLabConfiguratorError",
    "RepositorySettings",
    "Settings",
]
