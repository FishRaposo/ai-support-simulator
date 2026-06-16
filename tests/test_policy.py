"""Tests for policy-document loading."""

import pytest

from support_sim.policy import load_policy


class TestPolicyLoading:
    def test_loads_packaged_policy(self):
        policy = load_policy()
        assert "Refund Policy" in policy.text
        assert "Prompt-Injection" in policy.text or "prompt" in policy.text.lower()

    def test_excerpt_truncates(self):
        policy = load_policy()
        excerpt = policy.excerpt(max_chars=50)
        assert len(excerpt) <= 55  # 50 + ellipsis marker

    def test_missing_path_raises(self):
        with pytest.raises(FileNotFoundError):
            load_policy("/nonexistent/policy.md")

    def test_custom_path(self, tmp_path):
        f = tmp_path / "p.md"
        f.write_text("# Custom\nRefunds in 7 days.", encoding="utf-8")
        policy = load_policy(str(f))
        assert "Refunds in 7 days" in policy.text
        assert policy.name == "p"
