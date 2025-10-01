"""GitLab API client for project configuration."""

import logging
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from gitlab_configurator.config import Settings
from gitlab_configurator.exceptions import (
    ApprovalRuleError,
    GitLabAPIError,
    ProjectNotFoundError,
)
from gitlab_configurator.models import (
    ApprovalRule,
    ApprovalRuleResponse,
    PushRules,
    PushRulesResponse,
    RepositorySettings,
)

logger = logging.getLogger(__name__)


class GitLabClient:
    """Client for interacting with GitLab API."""

    def __init__(self, settings: Settings | None = None) -> None:
        """Initialize GitLab client.

        Args:
            settings: Application settings. If None, loads from environment.
        """
        self.settings = settings or Settings()  # type: ignore[call-arg]
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create configured requests session with retry logic."""
        session = requests.Session()
        session.headers.update(
            {
                "PRIVATE-TOKEN": self.settings.token,
                "Content-Type": "application/json",
            }
        )

        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "PUT", "DELETE"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)

        return session

    def _build_url(self, path: str) -> str:
        """Build full API URL from path."""
        return f"{self.settings.base_url}/api/v4/{path.lstrip('/')}"

    def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> requests.Response:
        """Make API request with error handling.

        Args:
            method: HTTP method
            path: API endpoint path
            **kwargs: Additional arguments for requests

        Returns:
            Response object

        Raises:
            GitLabAPIError: If request fails
            ProjectNotFoundError: If project not found (404)
        """
        url = self._build_url(path)
        kwargs.setdefault("timeout", self.settings.timeout)

        logger.debug(f"{method} {url}")

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404 and "projects" in path:
                project_id = int(path.split("/")[1])
                raise ProjectNotFoundError(project_id) from e
            raise GitLabAPIError(
                status_code=e.response.status_code,
                message=e.response.text,
                url=url,
            ) from e
        except requests.exceptions.RequestException as e:
            raise GitLabAPIError(
                status_code=0,
                message=str(e),
                url=url,
            ) from e

    def get_project(self, project_id: int) -> dict[str, Any]:
        """Get project details.

        Args:
            project_id: GitLab project ID

        Returns:
            Project data from API
        """
        response = self._request("GET", f"projects/{project_id}")
        return response.json()  # type: ignore[no-any-return]

    def update_repository_settings(
        self,
        project_id: int,
        settings: RepositorySettings,
    ) -> None:
        """Update repository settings for a project.

        Args:
            project_id: GitLab project ID
            settings: Repository settings to apply
        """
        logger.info(f"Updating repository settings for project {project_id}")
        self._request(
            "PUT",
            f"projects/{project_id}",
            json=settings.to_api_dict(),
        )
        logger.info(f"Successfully updated repository settings for project {project_id}")

    def list_approval_rules(self, project_id: int) -> list[ApprovalRuleResponse]:
        """List all approval rules for a project.

        Args:
            project_id: GitLab project ID

        Returns:
            List of approval rules
        """
        response = self._request("GET", f"projects/{project_id}/approval_rules")
        return [ApprovalRuleResponse(**rule) for rule in response.json()]

    def create_approval_rule(
        self,
        project_id: int,
        rule: ApprovalRule,
    ) -> ApprovalRuleResponse:
        """Create new approval rule for a project.

        Args:
            project_id: GitLab project ID
            rule: Approval rule to create

        Returns:
            Created approval rule
        """
        logger.info(f"Creating approval rule '{rule.name}' for project {project_id}")
        response = self._request(
            "POST",
            f"projects/{project_id}/approval_rules",
            json=rule.to_api_dict(),
        )
        logger.info(f"Successfully created approval rule '{rule.name}' for project {project_id}")
        return ApprovalRuleResponse(**response.json())

    def update_approval_rule(
        self,
        project_id: int,
        rule_id: int,
        rule: ApprovalRule,
    ) -> ApprovalRuleResponse:
        """Update existing approval rule.

        Args:
            project_id: GitLab project ID
            rule_id: Approval rule ID
            rule: Updated approval rule data

        Returns:
            Updated approval rule
        """
        logger.info(
            f"Updating approval rule '{rule.name}' (ID: {rule_id}) for project {project_id}"
        )
        response = self._request(
            "PUT",
            f"projects/{project_id}/approval_rules/{rule_id}",
            json=rule.to_api_dict(),
        )
        logger.info(f"Successfully updated approval rule '{rule.name}' for project {project_id}")
        return ApprovalRuleResponse(**response.json())

    def upsert_approval_rule(
        self,
        project_id: int,
        rule: ApprovalRule,
    ) -> ApprovalRuleResponse:
        """Create or update approval rule (upsert).

        Args:
            project_id: GitLab project ID
            rule: Approval rule to create or update

        Returns:
            Created or updated approval rule

        Raises:
            ApprovalRuleError: If operation fails
        """
        try:
            existing_rules = self.list_approval_rules(project_id)
            existing_rule = next(
                (r for r in existing_rules if r.name.lower() == rule.name.lower()),
                None,
            )

            if existing_rule:
                return self.update_approval_rule(project_id, existing_rule.id, rule)
            return self.create_approval_rule(project_id, rule)

        except (GitLabAPIError, ProjectNotFoundError) as e:
            raise ApprovalRuleError(
                f"Failed to upsert approval rule '{rule.name}' for project {project_id}: {e}"
            ) from e

    def get_push_rules(self, project_id: int) -> PushRulesResponse | None:
        """Get push rules for a project.

        Args:
            project_id: GitLab project ID

        Returns:
            Push rules or None if not configured
        """
        try:
            response = self._request("GET", f"projects/{project_id}/push_rules")
            return PushRulesResponse(**response.json())
        except GitLabAPIError as e:
            if e.status_code == 404:
                return None
            raise

    def create_push_rules(self, project_id: int, push_rules: PushRules) -> PushRulesResponse:
        """Create push rules for a project.

        Args:
            project_id: GitLab project ID
            push_rules: Push rules to create

        Returns:
            Created push rules
        """
        logger.info(f"Creating push rules for project {project_id}")
        response = self._request(
            "POST",
            f"projects/{project_id}/push_rules",
            json=push_rules.to_api_dict(),
        )
        logger.info(f"Successfully created push rules for project {project_id}")
        return PushRulesResponse(**response.json())

    def update_push_rules(
        self,
        project_id: int,
        push_rule_id: int,
        push_rules: PushRules,
    ) -> PushRulesResponse:
        """Update existing push rules.

        Args:
            project_id: GitLab project ID
            push_rule_id: Push rule ID
            push_rules: Updated push rules

        Returns:
            Updated push rules
        """
        logger.info(f"Updating push rules for project {project_id}")
        response = self._request(
            "PUT",
            f"projects/{project_id}/push_rules/{push_rule_id}",
            json=push_rules.to_api_dict(),
        )
        logger.info(f"Successfully updated push rules for project {project_id}")
        return PushRulesResponse(**response.json())

    def upsert_push_rules(self, project_id: int, push_rules: PushRules) -> PushRulesResponse:
        """Create or update push rules (upsert).

        Args:
            project_id: GitLab project ID
            push_rules: Push rules to create or update

        Returns:
            Created or updated push rules
        """
        existing_rules = self.get_push_rules(project_id)
        if existing_rules:
            return self.update_push_rules(project_id, existing_rules.id, push_rules)
        return self.create_push_rules(project_id, push_rules)

    def configure_project(
        self,
        project_id: int,
        repository_settings: RepositorySettings,
        approval_rule: ApprovalRule,
        push_rules: PushRules | None = None,
    ) -> None:
        """Configure project with repository settings, approval rule, and push rules.

        Args:
            project_id: GitLab project ID
            repository_settings: Repository settings to apply
            approval_rule: Approval rule to create or update
            push_rules: Push rules to apply (optional)
        """
        logger.info(f"Configuring project {project_id}")
        self.update_repository_settings(project_id, repository_settings)
        self.upsert_approval_rule(project_id, approval_rule)
        if push_rules:
            self.upsert_push_rules(project_id, push_rules)
        logger.info(f"Successfully configured project {project_id}")
