# Engine reference

`redherring.py` is a single zero-dependency Python file (stdlib only,
Python 3.10+). It never touches the network, never runs other programs,
never evaluates generated content, and writes every kit atomically.

## Commands

```
redherring.py check SCENARIO [--explain] [--json]
redherring.py render SCENARIO --out DIR --players N
redherring.py selfcheck
```

### check

Proves the scenario solvable **in every legal roster** - every subset of the
optional cast whose size lands inside `player_range`. Prints the verdict,
the rosters checked, the sleuth difficulty (1-5 stars, deterministic
formula pinned by tests) and the proof for the fullest roster.
`--explain` adds the round-by-round clue map per roster; `--json` emits a
machine-readable report for agent loops. `check` validates structure first:
schema findings are reported *without* attempting the proof (the proof
needs a coherent ledger to reason over), and `--json` stays machine-
readable even for malformed files. A pass means every legal roster was
proven - not just the roster the host plans to field.

### render

Renders the printable kit for exactly N players into a directory that must
not exist:

- `README.txt` - what to print
- `host-guide.md` - cast list, prep, timing script, hosting notes
- `solution.md` - sealed solution + the proof, host only
- `dossiers/<id>.md` - one private sheet per player
- `clue-cards/round-<n>.md` - cut-out cards; public cards are read aloud,
  private cards are folded to their named recipients

Render re-runs the full solvability proof first and refuses unproven
scenarios. Clues that depend on characters not in tonight's cast are
simply not printed. Optional characters join the roster in scenario
order until the player count is met.

### selfcheck

Nineteen engine invariants on a freshly built demo scenario: every
finding class fires where it must, injection payloads change no verdicts,
rendering is deterministic byte-for-byte, and refusals hold.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | success (check: proven solvable) |
| 1 | findings - refused, fix and rerun |
| 2 | operational error: missing file, unreadable JSON, bad usage, I/O |

## Finding codes

| Code | Meaning |
|---|---|
| RH-001 | unreadable file: not UTF-8, not JSON, not an object, wrong schema tag, over 256 KiB |
| RH-002 | JSON nesting too deep to parse |
| RH-010 | missing field, wrong type, or field over its limit |
| RH-011 | invalid, duplicate or reserved id (`host` is reserved) |
| RH-012 | counts out of bounds (characters, clues, rounds, players, lists) |
| RH-013 | reference to an unknown character id |
| RH-014 | control, format or surrogate characters in text |
| RH-015 | a clue privately delivered to its own revealer |
| RH-020 | culprit is not a required suspect character |
| RH-021 | fewer than three suspects |
| RH-022 | more than four optional characters |
| RH-023 | player_range cannot be covered by required + optional cast |
| RH-030 | a clue exonerates the culprit - the ledger contradicts itself |
| RH-031 | an innocent suspect is never exonerated in some roster |
| RH-032 | the culprit is never accused in some roster |
| RH-040 | the herring flag disagrees with the clue's targets |
| RH-041 | an accused character is never exonerated in some roster |
| RH-050 | a round has no clues in some roster |
| RH-060 | more than 40% of clues are flavor-only |
| RH-070 | a clue both exonerates and accuses the same character |
| RH-080 | render refused: the scenario failed the solvability check |
| RH-090 | that player count is not hostable with this scenario |
| RH-091 | render target already exists |
| RH-093 | render target parent is not an existing directory |
| RH-094 | unexpected write failure (the half-written kit is rolled back) |

## Determinism and atomicity

- Rendering inserts no timestamps and no randomness: the same scenario and
  player count always produce byte-identical kits (pinned by tests and by
  `examples/make-examples.sh`).
- A kit is assembled in a private temporary directory and moved into place
  in one step. A failed or refused render never leaves a partial kit.
- The engine writes only inside the requested output directory; dossier
  filenames come exclusively from validated ids, so no scenario content can
  steer a write outside the kit.

## Difficulty formula

`stars = 1 + (suspects >= 5) + (suspects >= 8) + (herrings >= 1)
+ (herrings >= 3) + (rounds >= 4)`, clamped to 1..5. Deliberately simple,
fully deterministic, pinned by tests - it grades the puzzle's shape, not
its prose.
