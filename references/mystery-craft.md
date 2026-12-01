# Mystery craft - how to write one that passes

The engine proves the ledger; you write the story. This page is how the two
meet. Read it before drafting, not after the findings arrive.

## Write in this order

1. **The crime.** Culprit, victim, means, motive - before any character.
2. **The secret timeline.** Every minute from arrival to discovery, from
   *both* sides: what the table could have seen, what the killer actually
   did. Keep the murder window tight (10-15 minutes).
3. **The ledger.** For each suspect: one exonerating clue (with a witness);
   for the culprit: at least one accusing clue; herrings first, resolutions
   second.
4. **The prose.** Only now write bios, secrets, statements, the reveal.
   Prose that fights the ledger will lose - the ledger is what gets proven.

## Cast design

Six to eight characters plays best at a dinner table. Use these archetypes
as starting points, then bend them:

- **The witness** - saw something fragmentary; unreliable for a charming
  reason (age, drink, fog, embarrassment).
- **The heir** - had money on the outcome; argues loudly; excellent herring.
- **The keeper** - staff, loyal, hiding a small theft that looks enormous.
- **The obsessive** - the campaigner/collector whose cause the victim
  threatened; motive without means.
- **The outsider** - arrived recently, too composed, asks odd questions.
- **The culprit** - needs an alibi that is *almost* perfect: a gap of
  ten quiet minutes is exactly the right size.

Give every character a secret, even the innocent - innocent secrets are
what herrings are made of. Keep secrets shameful-but-not-criminal unless
they are herrings.

## Herrings that play fair

A herring is a clue whose `points` include an innocent, flagged
`"herring": true`. Three rules of fair play:

1. The smear must be earned (their secret, their argument, their blade by
   the body).
2. The resolution must exist: a *different* clue exonerates them, and the
   engine will refuse the scenario without it (RH-041).
3. The resolution should land a round later than the smear, so the table
   enjoys being wrong.

Two herrings is a good evening; three is a gauntlet (and moves the
difficulty rating up a star).

## Rosters and optionals

Make the required cast the heart of the mystery: culprit, witness, both
herrings, and the confirmers. Optional characters should be texture -
staff, press, tradespeople - whose clues are supporting color, never the
only clearance, the only accusation, or the only clue in a round. The
engine checks every subset, so a structural dependency on an optional
character will be caught (RH-031/RH-032/RH-050).

## The reveal

The `solution.reveal` paragraph is read aloud at the climax. Structure it
like a verdict: the timeline of the murder, then the alibis falling one by
one (the engine's proof, dramatized), then the single name that remains.
Keep it under 900 characters - brevity reads as confidence.

## Tone and taste

Keep it camp rather than grim: poison over gore, inheritance over
cruelty, and a victim nobody quite mourns. Avoid copies of real crimes,
real tragedies and living people's names (use `references` for inspiration,
never the news). If the host is writing for a workplace or a mixed-age
family table, keep innuendo out of the secrets. When in doubt, aim for
Agatha Christie rather than true crime.

## Common failures, by finding code

| Finding | What you probably did | Fix |
|---|---|---|
| RH-031 | Forgot an alibi for someone | Every suspect needs a clearing clue, in every roster |
| RH-032 | Only the victim ever pointed at the killer | Add one accusing clue the table can reach |
| RH-030 | Gave the culprit an alibi | Remove the clear, or change the culprit |
| RH-040 | Smearing an innocent without the flag | Set `herring: true` and write the resolution |
| RH-050 | A round hinged on an optional character | Move the clue to a required revealer |
| RH-060 | Wrote atmosphere, forgot evidence | Convert flavor clues to leads, or cut them |

## Workflow

Draft the scenario as JSON, then run:

```
python3 redherring.py check scenario.json --json
```

Iterate until it reports `pass`. The engine is your editor: it does not
care how lovely the prose is if the puzzle leaks. When it passes, render
for the real guest count, print, and read `references/hosting-guide.md`.
