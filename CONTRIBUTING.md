# Contributing to Red Herring

Thanks for helping. This project is small on purpose; keep it that way.

## The rules that matter

1. **Zero dependencies.** `redherring.py` uses the Python standard library
   only (3.10+). If a change needs an import outside the stdlib, the change
   is wrong.
2. **Offline forever.** No network calls, no child processes, no dynamic
   evaluation - the static source scan in `tests/test_security.py` enforces
   this against the whole engine file.
3. **Don't weaken a check to make a scenario pass.** If `check` refuses a
   scenario, the finding is doing its job. PRs that relax a finding, raise a
   bound, or special-case a scenario to pass will be declined - fix the
   scenario or fix the engine's logic, never the gate.
4. **Bugs arrive with regression tests.** Every bug fix must add the test
   that would have caught it, marked with the finding code or issue it
   pins (see `tests/test_regressions.py`).

## Workflow

- Fork, branch (`fix/...`, `feat/...`, `docs/...`), open a pull request.
- Before pushing, run all three gates:

```bash
python3 -m unittest discover -s tests
python3 redherring.py selfcheck
bash examples/make-examples.sh && git diff --exit-code -- examples/
```

- If your change touches rendering, regenerate the example kit and commit
  the diff — byte-identical output is a feature, and the diff is the review.

## Adding features

New finding codes, new ledger rules, or new roster semantics need:

- the rule implemented in the solver,
- a row in `references/engine.md` (code, meaning),
- tests proving it fires *and* that a clean scenario still passes,
- a `selfcheck` invariant if it is a safety property.

New renderable kit sections must stay deterministic: no timestamps, no
randomness, no locale-dependent formatting.

## Writing scenarios

The best contribution after bug fixes is a great scenario. It must be
original fiction (no real crimes, tragedies, or living people's names),
pass `check --explain` for every roster, and land in `examples/` with its
rendered kit regenerated via `examples/make-examples.sh`. Read
`references/mystery-craft.md` first.

## Reporting security issues

Do not open a public issue - see `SECURITY.md`.
