# AGENTS.md

Typed Python SDK and scriptable CLI for HCP Terraform. Idiomatic modern Python (uv, ruff, pytest, `src/` layout) applies unless an ADR says otherwise.
Plane map and ladder commands: [catalog-info.yaml](catalog-info.yaml). Terms: [GLOSSARY.md](GLOSSARY.md).

## Route

| Question | Read |
|---|---|
| Why does it exist? Who is it for? | [product/vision.md](product/vision.md) |
| What is changing, and why now? | [PLAN.md](PLAN.md) epics, status Draft ([briefs](briefs/README.md)); [TODO.md](TODO.md) for small fixes |
| Why did it change? | [PLAN.md](PLAN.md) epics, status Done, by the `EPIC-NNN` in the commit trailer or scenario tag; [CHANGELOG.md](CHANGELOG.md) |
| Why is it built this way? What is forbidden? | [ADRs](docs/explanation/architecture/README.md) |
| What are its neighbours? | [context-map.md](docs/explanation/architecture/context-map.md) |
| How does it behave? | [tests/features/](tests/features/) (Gherkin scenarios) |
| Which layers may import which? | [.importlinter](.importlinter) |
| What is the public surface? | [docs/reference/sdk.md](docs/reference/sdk.md), [docs/reference/cli-reference.md](docs/reference/cli-reference.md) |
| How do I work here? | [docs/how-to/agent-workflow.md](docs/how-to/agent-workflow.md) |

## Truth order

When sources disagree: passing scenarios and fitness checks > ADRs > Draft epics > Done epics > prose docs.
Report the conflict; do not resolve it silently.

## Before you commit

Run the commit station, `make test-fast` (lint, mypy, import contracts, audits). The pre-commit hook runs it on every commit. Never bypass it; fix the cause.
Name the epic in a commit trailer: `Refs: EPIC-011`. A code comment with an ADR ID is a guard: read the ADR before you change that code.

```bash
uv sync                # runtime + dev dependencies
make test-fast         # inner loop, seconds
make test-ci           # merge station: full ladder
```

## Local deltas

- Briefs are `PLAN.md` epics and ADRs live in `docs/explanation/architecture/` ([ADR-008](docs/explanation/architecture/ADR-008-declarative-repo-plane-mapping.md)).
- Agents MUST prefer high-level subcommands (`tfc workspace`, `tfc run`, `tfc project`, `tfc team`, `tfc state`) over `tfc api`, the escape hatch for uncovered endpoints. See [CLI command hierarchy](docs/standards/cli-command-hierarchy.md).
- Destructive commands from agents need an agent session ([ADR-007](docs/explanation/architecture/ADR-007-session-gated-deletions-for-agents.md)).
- Output defaults depend on whether stdout is a TTY ([ADR-006](docs/explanation/architecture/ADR-006-tty-aware-output-defaults.md)).
- No package may import `terrapyne.cli`, and `terrapyne.rendering` may not import `terrapyne.api`; see `.importlinter`.

## Standards and rubrics

| Read | For |
|---|---|
| [Agent workflow](docs/how-to/agent-workflow.md) | BDD/TDD red-green-refactor, adversarial review |
| [Epic handoff](docs/how-to/epic-handoff.md) | Marge → Lisa → Ralph → Bart flow |
| [Python and testing](docs/how-to/python-and-testing.md) | type hints, imports, pytest-bdd patterns |
| [BDD specifications](docs/explanation/bdd-specifications.md) | writing feature files and steps |
| [Atomic commit protocol](docs/standards/atomic-commit-protocol.md) | one reason to change, Conventional Commits |
| [Commits and review](docs/how-to/commits-and-review.md) | PR process |
| [Task decomposition](docs/standards/task-decomposition.md) | INVEST and slicing |
| [Review feedback](docs/standards/feedback.md) | `FEEDBACK.md` format |
| [Farley index](docs/reference/farley-index.md) / [Adzic index](docs/reference/adzic-index.md) | test and BDD quality rubrics, target ≥ 7.0 |
