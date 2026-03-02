# Glyndwr Yacht Agent Context

This repository is in early setup. Agents must prioritize adding working code over creating process artifacts.

## Mission
- Build a non-CFD foiling RC yacht VPP in Python.
- Primary model: steady 6-DOF quasi-static equilibrium with modular force build-up.
- Optimize for design-space sweeps on household hardware.

## Source Of Truth
- Core project brief: `docs/Glyndwr_foiling_rc_yacht.md`
- Structured context: `docs/context/`

## Non-Negotiable Constraints
- No CFD in the core loop.
- Prefer physically consistent, computationally light methods.
- Keep interfaces explicit and unit-consistent.
- Every nontrivial model choice must be captured in `docs/context/modeling-decisions.md`.

## Working Rules
- Before coding, read:
  - `docs/context/current-focus.md`
  - `docs/context/interfaces.md`
  - `docs/context/verification.md`
- If a required assumption is missing, add `TODO:` in the relevant context file and proceed with the safest default.
- Do not invent datasets. If data is missing, define the contract and mark `TODO: data source`.

## Definition Of Done (Per Change)
- Interfaces updated if module contracts changed.
- Verification criteria updated if behavior changed.
- Open decisions tracked with `TODO:` markers.

## Resolved Setup Items
- Canonical package/module layout confirmed with first scaffold under `src/glyndwr_yacht/`.
- Canonical package naming confirmed as `glyndwr_yacht` to align with repository `Glyndwr-Yacht`.
