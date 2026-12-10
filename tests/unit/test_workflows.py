# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.

"""Tests for GitHub Actions workflow security."""

from pathlib import Path

import pytest
from ruamel.yaml import YAML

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


def _build_steps() -> dict[str, dict[str, object]]:
    """Return the build job's steps keyed by name."""
    workflow = YAML(typ="safe").load(_ROOT / ".github/workflows/build-artifacts.yml")
    return {step["name"]: step for step in workflow["jobs"]["build"]["steps"]}


def test_pro_rock_build_workflow_invariants() -> None:
    """Pro rocks skip cache/GHCR, upload only ciphertext, and always detach."""
    steps = _build_steps()

    for step_name in (
        "Compute rock cache metadata",
        "Restore rock cache",
        "Login to GHCR",
        "Save rock cache",
    ):
        assert "matrix.pro-services == ''" in steps[step_name]["if"]

    encrypted_upload = steps["Upload encrypted Pro rock"]
    assert "matrix.pro-services != ''" in encrypted_upload["if"]
    assert encrypted_upload["with"]["path"].endswith("**/*.rock.gpg")

    plaintext_upload = steps["Upload ${{ matrix.type }} ${{ matrix.name }}"]
    assert "matrix.pro-services == ''" in plaintext_upload["if"]
    assert plaintext_upload["with"]["path"].endswith("**/*.${{ matrix.type }}")

    assert steps["Detach Ubuntu Pro"]["if"] == (
        "always() && steps.attach-pro.outputs.attached_by_us == 'true'"
    )
    assert 'command -v "$tool"' in steps["Attach Ubuntu Pro"]["run"]

    configure_lxd = steps["Configure Pro LXD guest attachment"]
    assert configure_lxd["id"] == "configure-pro-lxd"
    assert "pro config show lxd_guest_attach" in configure_lxd["run"]

    restore_lxd = steps["Restore Pro LXD guest attachment"]
    assert "always()" in restore_lxd["if"]
    assert restore_lxd["env"]["PREVIOUS_LXD_GUEST_ATTACH"] == (
        "${{ steps.configure-pro-lxd.outputs.previous }}"
    )
    assert "lxd_guest_attach=${PREVIOUS_LXD_GUEST_ATTACH}" in restore_lxd["run"]
    # A restored config only takes effect once LXD restarts (rockcraft's
    # Pro-rock guide), and the restart recreates the socket with default
    # permissions.
    assert "sudo snap restart lxd" in restore_lxd["run"]
    assert "sudo lxd waitready" in restore_lxd["run"]
    assert "sudo chmod 0666 /var/snap/lxd/common/lxd/unix.socket" in restore_lxd["run"]


def test_integration_test_forwards_ubuntu_pro_secrets() -> None:
    """Integration tests forward Pro credentials to build and decrypt in tests."""
    workflow = (_ROOT / ".github/workflows/integration-test.yml").read_text()

    assert "UBUNTU_PRO_TOKEN: ${{ secrets.UBUNTU_PRO_TOKEN }}" in workflow
    assert (
        "UBUNTU_PRO_ARTIFACT_PASSPHRASE: ${{ secrets.UBUNTU_PRO_ARTIFACT_PASSPHRASE }}" in workflow
    )
    assert "environment: ${{ inputs.environment }}" in workflow
