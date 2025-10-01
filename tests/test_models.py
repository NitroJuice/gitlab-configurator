"""Tests for data models."""

import pytest
from pydantic import ValidationError

from gitlab_configurator.models import ApprovalRule, RepositorySettings


class TestRepositorySettings:
    """Tests for RepositorySettings model."""

    def test_default_settings(self):
        """Test default repository settings."""
        settings = RepositorySettings()
        assert settings.only_allow_merge_if_pipeline_succeeds is True
        assert settings.only_allow_merge_if_all_discussions_are_resolved is True
        assert settings.remove_source_branch_after_merge is True
        assert settings.squash_option == "always"
        assert settings.merge_method == "merge"

    def test_custom_settings(self):
        """Test custom repository settings."""
        settings = RepositorySettings(
            only_allow_merge_if_pipeline_succeeds=False,
            squash_option="never",
            merge_method="rebase_merge",
        )
        assert settings.only_allow_merge_if_pipeline_succeeds is False
        assert settings.squash_option == "never"
        assert settings.merge_method == "rebase_merge"

    def test_to_api_dict(self):
        """Test conversion to API dictionary."""
        settings = RepositorySettings()
        api_dict = settings.to_api_dict()
        assert isinstance(api_dict, dict)
        assert "only_allow_merge_if_pipeline_succeeds" in api_dict
        assert api_dict["squash_option"] == "always"


class TestApprovalRule:
    """Tests for ApprovalRule model."""

    def test_create_approval_rule(self):
        """Test creating approval rule."""
        rule = ApprovalRule(
            name="Code Review",
            approvals_required=2,
            group_ids=[123, 456],
        )
        assert rule.name == "Code Review"
        assert rule.approvals_required == 2
        assert rule.group_ids == [123, 456]
        assert rule.user_ids == []

    def test_negative_approvals_fails(self):
        """Test that negative approvals raises validation error."""
        with pytest.raises(ValidationError):
            ApprovalRule(
                name="Test",
                approvals_required=-1,
            )

    def test_to_api_dict(self):
        """Test conversion to API dictionary."""
        rule = ApprovalRule(
            name="Code Review",
            approvals_required=2,
            group_ids=[123],
        )
        api_dict = rule.to_api_dict()
        assert isinstance(api_dict, dict)
        assert api_dict["name"] == "Code Review"
        assert api_dict["approvals_required"] == 2
        assert api_dict["group_ids"] == [123]
