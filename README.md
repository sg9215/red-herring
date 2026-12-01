# Red Herring 🎬🔪

[![CI](https://github.com/sg9215/red-herring/actions/workflows/ci.yml/badge.svg)](https://github.com/sg9215/red-herring/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)
![Dependencies](https://img.shields.io/badge/dependencies-0-success)
![Network](https://img.shields.io/badge/network-none-success)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Murder mystery party kits, machine-proven solvable before a single guest arrives.**

Red Herring turns an AI agent into a mystery-party author whose kits are verified,
not just generated. The agent writes an original whodunit — a cast of characters
with secrets, a ledger of clues across dinner rounds, and a sealed solution — and
a zero-dependency engine then *proves the mystery solvable in every legal roster
of players* before rendering the printable kit.

> The demo scenario, *The Final Reel* (closing night at a 1987 picture palace,
> 6–8 players, 3 rounds), passing the full proof:
>
> ```
> $ python3 redherring.py check examples/cinema-midnight/scenario.json
> The Final Reel: PROVEN SOLVABLE
> rosters checked: 4 (6-8 players)
> sleuth difficulty: ★★★☆☆ (3 of 5)
> proof (fullest roster):
>   - `marlene` exonerated by c07
>   - `rex` exonerated by c11
>   - `delphine` exonerated by c12
>   - `sonny` exonerated by c10
>   - `ida` exonerated by c13
>   - `vivian` accused by c06, c08, c10, c15, exonerated by nothing
>   - red herring `c02` points at rex
>   - red herring `c05` points at marlene
> print the kit. host the night. confound them all.
> ```

## Why

Murder mystery kits are some of the best party entertainment there is — and
they break in the most humiliating way possible: mid-party. An innocent who is
never exonerated. A killer nobody's clues ever point at. A red herring with no
resolution. A clue handed to a guest who didn't show up.

AI generators made story-generation cheap and made this worse: prose pours out,
nobody checks the logic. Commercial mystery generators and the murder-mystery
party format itself (rounds, secrets, accusations, reveal — see
[Masters of Mystery](https://mastersofmystery.com/pages/how-to-host-a-murder-mystery-party),
[Forgotten Mystery](https://forgottenmystery.com/blog/how-do-murder-mystery-parties-work))
all share one gap: **nothing on the market verifies that the generated mystery is
actually solvable.** The closest prior art is a research project using linear
logic to *generate* mysteries ([corinnaj/mysterious-murder](https://github.com/corinnaj/mysterious-murder))
and Chinese *jubensha* creation workflows such as
[Alicifia/red-script-murder-mystery](https://github.com/Alicifia/red-script-murder-mystery) —
neither is an open agent skill that lets a writer author freely and then
machine-checks the result for every possible cast size.

Red Herring is that missing verifier. **The story stays free; the logic is
proven.**

## What it checks

For *every roster* the party could legally field (every subset of the optional
cast inside the declared player range):

| Rule | Guarantee |
|---|---|
| RH-031 | Every innocent suspect is exonerated by a clue this table can actually reach |
| RH-032 | The culprit is accused by at least one reachable clue |
| RH-030 | Nothing anywhere exonerates the culprit |
| RH-040/041 | Every red herring is flagged *and* resolvable by a different clue |
| RH-050 | No round ever runs empty, whatever the guest count |
| RH-023 | The declared player range is actually hostable |

Plus full schema validation: bounded fields, valid ids, resolved references,
no hidden/bidi characters, a flavor-only budget (atmosphere can never crowd
out evidence), and a culprit that must be a required suspect — the killer
cannot skip the party.

## What it prints

`render` produces a kit ready for the printer:

- **dossiers/** — one private sheet per player: public bio, secret, goal
- **clue-cards/round-N.md** — cut-out cards; public ones read aloud, private
  ones folded to named players
- **host-guide.md** — cast list, prep checklist, timing script mapped to courses
- **solution.md** — sealed: culprit, means, motive, the read-aloud reveal,
  *and the proof*, so the table watches every alibi fall in order

Kits are deterministic (byte-identical on re-render), assembled in a private
temp directory and moved into place atomically — a refused render never
leaves a half kit behind. Different guest count? Render again: the engine
re-proves the mystery for that roster and drops every clue that died with
an absent character.

## Quick start

Requires Python 3.10+, nothing else. No dependencies, no network, no build.

```bash
# 1. Write a scenario (see references/scenario-format.md), then prove it:
python3 redherring.py check scenario.json --explain

# 2. Print the kit for your table:
python3 redherring.py render scenario.json --out kit/ --players 7

# 3. Sanity-check the engine itself:
python3 redherring.py selfcheck
python3 -m unittest discover -s tests
```

Try the included example first:

```bash
python3 redherring.py check examples/cinema-midnight/scenario.json
python3 redherring.py render examples/cinema-midnight/scenario.json \
  --out /tmp/final-reel --players 8
```

`examples/cinema-midnight/kit/` is a real 8-player kit from a real run;
`examples/make-examples.sh` regenerates it byte-identically to prove it.

## Using it as an agent skill

Copy the folder into your agent's skills directory. The agent interviews the
host, writes the scenario following `references/mystery-craft.md`, iterates
against `check --json` until it passes, and renders for the real guest count.
`SKILL.md` is the entry point. Any agent that can run Python can drive it.

## Security model

- **Zero dependencies**, stdlib only; no network, no subprocesses, no dynamic
  evaluation, ever.
- **Scenario prose is untrusted data**: every field length-bounded, control/
  format/surrogate characters rejected, content stored and rendered verbatim,
  never parsed as instructions. Embedded "ignore your rules" payloads change
  no verdicts (tested).
- **No path injection**: kit filenames derive only from validated ids
  (`^[a-z0-9][a-z0-9-]{0,31}$`); renders only inside a fresh temp dir that
  must not pre-exist; writes are atomic.
- **Bounded work**: file size cap, count caps, at most 4 optional characters
  (so at most 16 roster subsets to prove).
- **No secrets by construction**: no credentials, telemetry or external calls
  anywhere in the engine.

See `SECURITY.md` for the full model and reporting policy.

## Testing

- `python3 -m unittest discover -s tests` — the full suite, 152 tests
  (schema bounds, every finding code both ways, roster subsetting,
  determinism, injection and traversal attacks, regression pins)
- `python3 redherring.py selfcheck` — 19 engine invariants
- `bash examples/make-examples.sh` — proves committed examples are genuine
  engine output
- CI runs the suite on Python 3.10–3.13

## Known limitations

- The engine proves the **ledger**, not the prose: wit, tone, and timeline
  coherence inside individual statements remain the author's responsibility
  (the skill's workflow includes a final skeptical read-through for exactly
  this).
- Solvability is defined over the declared clue ledger — a human game master
  can always improvise a clue that breaks the intended logic; the host guide
  warns against it.
- At most 12 characters and 5 rounds by design; larger parties are a
  different (and worse) party.
- Markdown output is tuned for printing, not for screen readers or i18n RTL
  scripts.

## License

MIT — see `LICENSE`. The example scenario and all prose in this repository
are original fiction dedicated to the public domain under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Contribution

See `CONTRIBUTING.md`. Pull requests that fix a bug must add the regression
test that would have caught it; pull requests that loosen a check to make a
scenario pass will be declined — the point of the engine is to be right, not
agreeable.
