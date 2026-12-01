# Examples

One complete, real scenario with its real rendered kit - everything here
is engine output you can reproduce byte-for-byte.

## cinema-midnight - "The Final Reel"

The last night of the Regent Cinema, November 1987. The owner who sold the
picture palace to the wrecking crew is found dead in the projection booth
at 10:02 PM, mid-gala. Six suspects, two staff, three rounds, two red
herrings - and one pair of green silk gloves.

- `scenario.json` - the authoring format in full: 8 characters with
  secrets, a 15-clue ledger, the solution. Read this first; it is the
  format reference made real.
- `check-output.txt` - the full solvability report (`check --explain`),
  committed as produced by the engine.
- `kit/` - the rendered 8-player party kit: host guide, sealed solution
  (complete with the proof the engine prints), one dossier per player,
  and clue cards per round. This kit is what goes to the printer.

Reproduce everything:

```bash
bash examples/make-examples.sh
git diff --exit-code -- examples/   # no diff: committed = regenerated
```

The script also proves the smaller rosters (6 and 7 players) render
clean, dropping the clues that die with the absent staff characters -
the engine re-proves the mystery solvable for every legal cast size.
