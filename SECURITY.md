# Security Policy

Red Herring is a murder-mystery party engine. Its threat surface is small
by design: it reads one JSON file the user (or their agent) wrote, and
writes one directory of printable Markdown. This page describes the model
honestly, including what is *not* protected.

## Scope

The engine (`redherring.py`), the test suite, and the example kit. The
scenario file itself is authored content — it is *input*, treated as
untrusted throughout.

## Model

**Zero dependencies.** The engine imports only the Python standard
library (`argparse`, `json`, `os`, `re`, `sys`, `tempfile`, `unicodedata`,
`dataclasses`). It makes no network calls, runs no child processes,
evaluates no generated content, and loads no dynamic code — enforced by a
static source scan in `tests/test_security.py`.

**Untrusted prose.** Every text field in a scenario is bounded (length
capped per field, file capped at 256 KiB), checked for control, format
(bidi overrides, joiners, BOM) and surrogate characters, and thereafter
handled as opaque data: stored verbatim, quoted, and rendered verbatim.
The engine never parses instructions out of prose. Prompt-injection
payloads in scenario text change no verdicts — pinned by tests and by a
`selfcheck` invariant that compares an injected scenario against a calm
twin.

**Filesystem writes.** The engine writes only inside a freshly created
private temp directory (prefix `.rh-kit-`) inside the target's parent, and
moves it into place with one atomic rename. It refuses to render if the
target exists in any form (including symlinks and dangling links), if the
target parent is not an existing directory, and it rolls back the temp
directory on any failure. Dossier filenames are derived exclusively from
ids validated against `^[a-z0-9][a-z0-9-]{0,31}$`, so no scenario content
can steer a path outside the kit. Residual risk: a local race between the
existence check and the rename (TOCTOU) — the worst case is a failed
rename, not a clobbered directory, and this is documented rather than
silently accepted.

**Bounded work.** Count caps (12 characters, 40 clues, 5 rounds), a file
size cap, and at most 4 optional characters (so at most 16 roster subsets
to prove) bound both memory and time. Deeply nested JSON is caught and
reported (`RH-002`) rather than left to the parser.

**No secrets.** The engine handles no credentials, performs no telemetry,
and contacts nothing. There is nothing to exfiltrate through it.

## What is NOT protected

- **A malicious local user** who can write to your filesystem or race the
  render. The engine is single-user tooling, not a multi-tenant service.
- **The host's own mistakes**: printing `solution.md` for the table,
  casting the family archivist as the culprit, or improvising a clue that
  breaks the ledger. The kit guards the first, `references/hosting-guide.md`
  guards the rest.
- **Semantic quality**: the engine proves the clue ledger's set logic; it
  cannot judge whether prose is witty or a timeline internally consistent.

## Reporting a vulnerability

Open a private security advisory on this repository (GitHub: Security tab →
"Report a vulnerability"). Include the scenario file that reproduces the
issue if possible. Expect a response within 7 days. Please do not open
public issues for exploitable findings.
