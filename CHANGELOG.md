# Changelog

All notable changes to Red Herring are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-01

### Added

- Scenario format `red-herring.scenario/1`: characters with ids, roles,
  public bios, secrets, goals, `suspect`/`optional` flags; a clue ledger
  (round, revealer, public/private audience, `clears`, `points`,
  `herring`); victim and solution sections; bounded fields throughout.
- `check` command: schema validation plus the solvability proof across
  every legal roster (all subsets of the optional cast inside
  `player_range`): innocents exonerated (RH-031), culprit accused
  (RH-032) and never exonerated (RH-030), herrings flagged (RH-040) and
  resolvable (RH-041), no empty rounds (RH-050), hostable player range
  (RH-023), flavor-only budget (RH-060), self-conflicting clues (RH-070).
- Deterministic sleuth-difficulty rating (1-5 stars) pinned by tests.
- `render` command: printable kit (README, host guide with timing script,
  sealed solution with the proof, per-player dossiers, per-round clue
  cards), atomic directory creation, dead clues dropped automatically for
  smaller rosters, byte-identical re-renders.
- `selfcheck`: 19 engine invariants, including injection-payload
  indifference, deterministic rendering and refusal semantics.
- Finding codes RH-001..RH-094 documented in `references/engine.md`.
- Example scenario "The Final Reel" (6-8 players, 3 rounds, 2 herrings)
  with a real 8-player rendered kit, regenerated deterministically by
  `examples/make-examples.sh`.
- Test suite: schema bounds, every finding code both directions, roster
  subsetting, render refusals, determinism, adversarial prose (injection,
  hidden characters, path-shaped ids), static engine source scan,
  regression pins.
- References: scenario format, mystery craft, engine reference, hosting
  guide. SECURITY.md, CONTRIBUTING.md, CI on Python 3.10-3.13.

### Security

- Zero dependencies; no network, subprocesses, or dynamic evaluation
  (statically enforced by tests).
- All scenario prose treated as untrusted data: bounded, character-class
  checked, rendered verbatim, never interpreted.
- Atomic, path-validated kit writes with rollback on failure.

## [Unreleased]

Nothing yet.
