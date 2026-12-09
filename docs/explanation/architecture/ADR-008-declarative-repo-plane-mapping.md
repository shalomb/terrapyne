[← AGENTS](../../../AGENTS.md)

# ADR-008: Map declarative-repo knowledge planes onto the existing layout

**Date:** 2026-12-08
**Status:** Accepted · **Guards:** `catalog-info.yaml`, `AGENTS.md`, `briefs/README.md`

## Context

The declarative-repository spec (declarative-repo@0.1) fixes `briefs/BR-NNN-<slug>/brief.md` for change intent and `architecture/ADRs/` for decisions. Terrapyne already has both under other names: epics in `PLAN.md` carry problem, value, success metrics, unknowns and out-of-scope, and `.feature` scenarios are tagged `@EPIC-NNN`. ADRs and C4 views live in `docs/explanation/architecture/`, inside a Diátaxis docs tree.

## Decision

In the context of adopting declarative-repo L1 in a repo with working equivalents, facing the cost of moving eleven epics and seven ADRs and breaking scenario tags and inbound links, we decided to keep the existing homes and map them, and neglected a literal move into `briefs/` and `architecture/`, to achieve traceability without churn, accepting that agents trained on the spec must follow one extra hop.

| Spec plane | Here | ID |
|---|---|---|
| `briefs/` | `PLAN.md` epics; `briefs/README.md` points there | `EPIC-NNN` (stands for `BR-NNN`) |
| `architecture/ADRs/` | `docs/explanation/architecture/` | `ADR-NNN` |
| `architecture/context-map.md` | `docs/explanation/architecture/context-map.md` | — |

Brief status maps from epic status: Draft = *shaping*, Done = *landed*, Parked = *dropped* (until resumed under a new epic). A landed epic is not edited again; a follow-up gets a new epic that names it.

## Enforced by

Review only. Revisit if a second epic store appears or `PLAN.md` exceeds what one file can carry.
