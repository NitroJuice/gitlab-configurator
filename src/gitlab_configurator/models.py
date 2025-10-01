"""Data models for GitLab Configurator."""

from typing import Literal

from pydantic import BaseModel, Field


class RepositorySettings(BaseModel):
    """Repository settings for GitLab projects."""

    only_allow_merge_if_pipeline_succeeds: bool = Field(
        default=True,
        description="Require pipeline success before merge",
    )
    only_allow_merge_if_all_discussions_are_resolved: bool = Field(
        default=True,
        description="Require all discussions resolved before merge",
    )
    remove_source_branch_after_merge: bool = Field(
        default=True,
        description="Automatically remove source branch after merge",
    )
    squash_option: Literal["never", "always", "default_off", "default_on"] = Field(
        default="always",
        description="Squash commits when merging",
    )
    merge_method: Literal["merge", "rebase_merge", "ff"] = Field(
        default="merge",
        description="Merge method to use",
    )

    def to_api_dict(self) -> dict[str, bool | str]:
        """Convert to GitLab API format."""
        return self.model_dump(exclude_none=True)


class ApprovalRule(BaseModel):
    """Approval rule configuration for GitLab projects."""

    name: str = Field(
        description="Name of the approval rule",
    )
    approvals_required: int = Field(
        ge=0,
        description="Number of approvals required",
    )
    group_ids: list[int] = Field(
        default_factory=list,
        description="List of group IDs that can approve",
    )
    user_ids: list[int] = Field(
        default_factory=list,
        description="List of user IDs that can approve",
    )

    def to_api_dict(self) -> dict[str, str | int | list[int]]:
        """Convert to GitLab API format."""
        return self.model_dump(exclude_none=True)


class ApprovalRuleResponse(BaseModel):
    """GitLab API response for approval rule."""

    id: int
    name: str
    approvals_required: int
    group_ids: list[int] = Field(default_factory=list)
    user_ids: list[int] = Field(default_factory=list)


class PushRules(BaseModel):
    """Push rules configuration for GitLab projects."""

    commit_message_regex: str | None = Field(
        default=None,
        description="Regex pattern for commit messages",
    )
    branch_name_regex: str | None = Field(
        default=None,
        description="Regex pattern for branch names",
    )
    author_email_regex: str | None = Field(
        default=None,
        description="Regex pattern for author email",
    )
    reject_unsigned_commits: bool = Field(
        default=False,
        description="Reject unsigned commits",
    )

    def to_api_dict(self) -> dict[str, str | bool]:
        """Convert to GitLab API format, excluding None values."""
        return {k: v for k, v in self.model_dump(exclude_none=True).items() if v is not None}


class PushRulesResponse(BaseModel):
    """GitLab API response for push rules."""

    id: int
    commit_message_regex: str | None = None
    branch_name_regex: str | None = None
    author_email_regex: str | None = None
    reject_unsigned_commits: bool = False
