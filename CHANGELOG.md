# Changelog

All notable changes to `opcli` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
As of `v1.0.0`, this project follows [Semantic
Versioning](https://semver.org/) — see [Versioning policy](README.md#versioning-policy)
in the README for what is covered by that guarantee.

Entries for releases prior to `v0.0.1-alpha.9` are not backfilled here; see the
[GitHub Releases](https://github.com/canonical/charm-ci/releases) page and
`git log` for that history.

## [Unreleased]

### Added

- Rocks can declare `pro.services` in `artifacts.yaml`. Local builds pass
  `--pro=<services>` to `rockcraft pack`; CI builds attach Ubuntu Pro,
  encrypt the rock as a build artifact, and decrypt it for tests when the
  passphrase is available. `opcli artifacts fetch` skips Pro rocks when the
  passphrase is absent. Pro rocks are never pushed to GHCR or published to
  CharmHub. (#165)
- `integration-test.yml`'s optional `environment` input scopes both the
  build and test jobs, so Pro credentials resolve to the same values in both.

### Changed

- Reusable workflows now use `${{ job.workflow_sha }}` instead of the deprecated `canonical/get-workflow-version-action`; the matrix jobs no longer need `actions: read` for this.

### Fixed

- `opcli artifacts fetch` no longer fails with "Multiple encrypted rock files
  found" after a previous fetch failed to decrypt an Ubuntu Pro rock. Each
  build's ciphertext is now identified by its own manifest file name, so
  ciphertext retained by that failed fetch is ignored instead of being treated
  as a second file for the current download. Multiple ciphertexts for the
  current build still raise. (#165)
- The Ubuntu Pro LXD guest-attachment restore step now restarts LXD (and waits
  for it) after restoring the previous `lxd_guest_attach` value, matching the
  Rockcraft Pro-rock guide, so the restored setting actually takes effect on
  reused runners. (#165)
- Add the repository configuration for syncing `charm-ci` GitHub issues to the
  `CharmCI` component in the `ISD` Jira project. Bug report and enhancement
  issue forms apply the GitHub labels used to select the Jira issue type.
- Fix repeated local Spread VM allocation failures on Ubuntu 26.04 by setting
  the `ubuntu` user's temporary SSH password after cloud-init, without asking
  cloud-init to unlock it first. (#160)
- Add `~/.local/bin` to `PATH` when installing uv in integration-test and
  artifact-build jobs, so user-installed executables are found on self-hosted
  runners started without a login shell.

## [v1.0.2] - 2026-10-08

### Added

- `build-artifacts.yml` and `integration-test.yml` accept
  `charmcraft-environments` and `rockcraft-environments` to set environment
  during charmcraft pack or rockcraft pack. (#143)

### Fixed

- Make publish run resolution resilient to missing or inconsistent listings:
  filter successful runs locally, search up to 1,000 recent runs per attempt
  (continuing past short pages when the total indicates more), and retry
  missing tree matches with bounded backoff. Log lookup diagnostics
  and report API errors separately from missing runs. (#146)

## [v1.0.1] - 2026-08-27

### Fixed

- Prevent verbose Spread allocation logs from exposing the generated SSH
  password by registering it with GitHub Actions masking before execution. (#140)

## [v1.0.0] - 2026-08-24

First official stable release. `opcli` now follows
[Semantic Versioning](https://semver.org/) — see
[Versioning policy](README.md#versioning-policy) in the README.

No functional changes from `v0.0.1-alpha.10`; this release marks the CLI,
`artifacts.yaml`/`artifacts.build.yaml` schemas, `spread.yaml` virtual-backend
keys, and reusable-workflow inputs as stable and ready for backward-compatible
evolution going forward. `opcli` remains installable via
`git+https://github.com/canonical/charm-ci.git` pins (tags or `[tool.uv.sources]`)
— there is no PyPI package.

## [v0.0.1-alpha.10] - 2026-08-10

This is expected to be the last `alpha` release before `1.0.0`, pending no
new issues surfacing. See [Versioning policy](README.md#versioning-policy).

### Changed

- **Breaking:** `artifacts.build.yaml` and the expanded `spread.yaml`/`task.yaml`
  tree now live under `build/` instead of the project root. Update any
  external tooling/scripts that read `artifacts.build.yaml` directly from the
  project root. (#118)
- GitHub Release creation on `opcli artifacts publish` is now optional
  (previously always created); per-arch/base fan-out in publish output was
  also reduced. (#122, #129)
- `opcli spread jobs` output is now sorted for deterministic CI matrix
  ordering. (#119)
- Renamed the `concierge-microk8s.yaml` example to `concierge-k8s.yaml` and
  switched it to the canonical `k8s` provider. (#124)
- CI's `test` job now runs against an explicit Python `3.12`/`3.13` matrix
  instead of relying on `uv`'s default interpreter resolution.

### Fixed

- Fixed a false-positive transport-prefix detection in `upload-resource` for
  `host:port`-style OCI references. (#120)
- `opcli artifacts publish` now retries known-transient CharmHub upload
  failures (connection resets, upload-status polling timeouts) with
  exponential backoff. (#115)
- `base: null` no longer appears in `artifacts.build.yaml` for charms that use
  `charmcraft.yaml`'s `base:` field with arch-only `platforms:` keys (e.g.
  `platforms: {amd64:}`); the base is now read from `charmcraft.yaml` as a
  fallback when it cannot be parsed from the packed filename. (#107)
- Fixed `pyproject.toml`/`__init__.py`'s hardcoded version string (stuck at
  `0.0.1-alpha.2` since alpha.2 despite 8 subsequent tagged releases);
  `__version__` is now derived from installed package metadata.

### Added

- Support for GitHub Environment-scoped secrets via an optional `environment`
  input on `integration-test.yml` and `publish-artifacts.yml`, forwarded to
  the relevant jobs. (#123)
- `opcli --version` flag.
- `--verbose`/`-v` global flag to surface internal `logger.info()` output
  (previously invisible by default).
- Complete PyPI-style package metadata (`readme`, `license`, `authors`,
  `keywords`, `classifiers`) in `pyproject.toml`. (#131)

### Docs

- Documented the `TOX_ENV` environment variable for overriding the default
  tox environment. (#87)
- Clarified `AI agents must never merge PRs` policy in `AGENTS.md`.
- Added a [Versioning policy](README.md#versioning-policy) section to
  `README.md` and this `CHANGELOG.md`.

## [v0.0.1-alpha.9] - 2026-07-13

See [GitHub Releases](https://github.com/canonical/charm-ci/releases/tag/v0.0.1-alpha.9).

[Unreleased]: https://github.com/canonical/charm-ci/compare/v1.0.0...HEAD
[v1.0.0]: https://github.com/canonical/charm-ci/releases/tag/v1.0.0
[v0.0.1-alpha.10]: https://github.com/canonical/charm-ci/releases/tag/v0.0.1-alpha.10
[v0.0.1-alpha.9]: https://github.com/canonical/charm-ci/releases/tag/v0.0.1-alpha.9
