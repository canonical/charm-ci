# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.

"""Tests for GitHub Actions workflow security."""

from pathlib import Path

import pytest

_ROOT = Path(__file__).parents[2]
_VERBOSE_SPREAD_WORKFLOWS = (
    ".github/workflows/doc-test.yml",
    ".github/workflows/integration-test.yml",
    ".github/workflows/test-integration.yml",
)


@pytest.mark.parametrize("workflow_path", _VERBOSE_SPREAD_WORKFLOWS)
def test_verbose_spread_password_is_masked(workflow_path: str) -> None:
    """Verbose Spread runs use a password registered with GitHub log masking."""
    workflow = (_ROOT / workflow_path).read_text()

    mask_index = workflow.index('echo "::add-mask::$password"')
    export_index = workflow.index('echo "SPREAD_CI_PASSWORD=$password" >> "$GITHUB_ENV"')
    run_index = workflow.index("opcli spread run -- -vv")

    assert mask_index < export_index < run_index
    assert 'opcli spread run -- -vv -pass "$SPREAD_CI_PASSWORD"' in workflow


def test_integration_build_status_query_uses_small_pages() -> None:
    """Build status queries avoid GitHub timeouts on workflows with many jobs."""
    workflow = (_ROOT / ".github/workflows/integration-test.yml").read_text()

    assert "gh api --paginate" in workflow
    assert "jobs?per_page=50" in workflow
    assert "jq --slurp" in workflow
    assert 'gh run view "${{ github.run_id }}"' not in workflow


def test_build_workflow_declares_ubuntu_pro_secrets() -> None:
    """The build workflow accepts Pro credentials without requiring them."""
    workflow = (_ROOT / ".github/workflows/build-artifacts.yml").read_text()

    assert "UBUNTU_PRO_TOKEN:" in workflow
    assert "UBUNTU_PRO_ARTIFACT_PASSPHRASE:" in workflow
    assert "required: false" in workflow
    assert "environment: ${{ inputs.environment || null }}" in workflow


def test_pro_rock_builds_skip_cache_and_detach_token() -> None:
    """Pro rocks never reuse the rock cache and always detach after the job."""
    workflow = (_ROOT / ".github/workflows/build-artifacts.yml").read_text()

    assert workflow.count("matrix.pro-services == ''") >= 4  # noqa: PLR2004
    assert "if: always() && steps.attach-pro.outputs.attached_by_us == 'true'" in workflow
    assert "sudo pro detach --assume-yes" in workflow


def test_pro_rock_uploads_only_encrypted_artifact() -> None:
    """Pro rocks are uploaded as .rock.gpg, never as a plaintext .rock."""
    workflow = (_ROOT / ".github/workflows/build-artifacts.yml").read_text()

    assert "Upload encrypted Pro rock" in workflow
    assert "**/*.rock.gpg" in workflow


def test_integration_test_forwards_ubuntu_pro_secrets() -> None:
    """Integration tests forward Pro credentials to build and decrypt in tests."""
    workflow = (_ROOT / ".github/workflows/integration-test.yml").read_text()

    assert "UBUNTU_PRO_TOKEN: ${{ secrets.UBUNTU_PRO_TOKEN }}" in workflow
    assert (
        "UBUNTU_PRO_ARTIFACT_PASSPHRASE: ${{ secrets.UBUNTU_PRO_ARTIFACT_PASSPHRASE }}" in workflow
    )
    assert "environment: ${{ inputs.environment }}" in workflow
