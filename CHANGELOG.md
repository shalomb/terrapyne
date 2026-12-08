# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Each entry names the epic that drove it ([PLAN.md](PLAN.md), see [briefs](briefs/README.md)); structural changes also name their ADR ([index](docs/explanation/architecture/README.md)).

## [Unreleased]

### Added

- Plan diagnostics and module health alerts in the CLI and SDK. EPIC-011 (#135)
- OpenTofu detection in `terrapyne.local`. EPIC-008 (#128)
- Agent sessions gate destructive commands from autonomous agents. ADR-007
- Output defaults follow whether stdout is a TTY. ADR-006
- Plain-text plan parser for runs without JSON plan output. ADR-005
- Workspace dashboard in `tfc workspace show`. ADR-001, ADR-002, ADR-004
- `catalog-info.yaml`, `GLOSSARY.md`, `product/vision.md` and a context map; the repo declares declarative-repo L1. ADR-008
- `py.typed` marker, so SDK consumers get type hints.

### Changed

- Build backend is `uv_build`; dev dependencies moved to a PEP 735 dependency group; licence metadata uses SPDX.
- `ty` runs in CI alongside `mypy` (advisory).
- The commit gate (`make test-fast`) runs on every commit, not only on push.

### Fixed

- Stdout carries only data and stderr carries diagnostics, as documented for scripting and agents. EPIC-002 (#125, #132)
- SDK list methods report true totals across pages. EPIC-005 (#124, #126)
- The test suite passes in any order and any subset. EPIC-001 (#127)

### Removed

- Legacy virtualenv, pip and poetry targets from the Makefile.
