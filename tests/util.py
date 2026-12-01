"""Shared test helpers for the Red Herring test suite."""
import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "redherring.py")


def run_cli(*argv, cwd=None):
    """Run the engine as a subprocess; return (returncode, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, ENGINE, *argv],
        capture_output=True, text=True, timeout=60, cwd=cwd)
    return proc.returncode, proc.stdout, proc.stderr


def load_engine():
    """Import the engine module directly for API-level tests."""
    spec = importlib.util.spec_from_file_location("redherring", ENGINE)
    module = importlib.util.module_from_spec(spec)
    sys.modules["redherring"] = module   # dataclasses needs this entry
    spec.loader.exec_module(module)
    return module


class ScenarioCase(unittest.TestCase):
    """Test case with a temp directory and scenario helpers."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name
        self.scenario_path = os.path.join(self.dir, "scenario.json")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, data, name="scenario.json"):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        self.scenario_path = path
        return path

    def read(self):
        with open(self.scenario_path, "r", encoding="utf-8") as handle:
            return json.load(handle)

    def check(self, data=None, *extra):
        """Run `check` on a (mutated) scenario; return (code, output)."""
        path = self.write(data if data is not None else self.base())
        code, out, err = run_cli("check", path, *extra)
        return code, out + err

    def codes(self, data=None):
        """Finding codes from `check` on a mutated scenario."""
        code, out = self.check(data, "--json")
        self.assertIn(code, (0, 1))
        return {f["code"] for f in json.loads(out)["findings"]}

    def base(self):
        return make_scenario()


def make_char(cid, name=None, role="Performer", suspect=True, optional=False,
              bio="A travelling player of honest habits.", secret=None,
              goal="Survive the season."):
    return {
        "id": cid,
        "name": name or cid.title(),
        "role": role,
        "public_bio": bio,
        "secret": secret or f"{cid.title()} keeps one small scandal hidden.",
        "goal": goal,
        "suspect": suspect,
        "optional": optional,
    }


def make_clue(kid, rnd=1, revealed_by="host", to="all", clears=(), points=(),
              herring=False, statement=None):
    return {
        "id": kid,
        "round": rnd,
        "revealed_by": revealed_by,
        "to": to,
        "statement": statement or f"Clue {kid}: something the table learns.",
        "clears": list(clears),
        "points": list(points),
        "herring": herring,
    }


def make_scenario():
    """A valid baseline scenario: a travelling troupe, 4 required + 2 optional
    characters (one optional suspect), 8 clues over 2 rounds, 1 herring.

    Culprit: mori. Innocents ada, bram (required) and otto (optional).
    Every roster in 4..6 players is provably solvable.
    """
    return {
        "schema": "red-herring.scenario/1",
        "title": "The Travelling Troupe",
        "setting": "The last night of the carnival. The troupe's patron is "
                   "found beneath the trapeze rigging at half past eight, "
                   "and the show cannot go on until someone confesses.",
        "victim": {
            "name": "Aurelia Fenwick",
            "blurb": "Troupe patron, found beneath the rigging, no wound, "
                     "a bitter smell on her gloves.",
        },
        "player_range": {"min": 4, "max": 6},
        "rounds": 2,
        "characters": [
            make_char("ada", name="Ada Kestrel", role="Trapeze artist",
                      bio="The headline act for nine seasons."),
            make_char("bram", name="Bram Toole", role="Roustabout",
                      bio="Raises the big top and lowers his voice."),
            make_char("mori", name="Mori Savin", role="Troupe accountant",
                      bio="Counts the takings twice, trusts no one once."),
            make_char("pip", name="Pip Farrow", role="Candy-seller",
                      bio="Sells the sweets, hears the gossip.",
                      suspect=False),
            make_char("nell", name="Nell Quarle", role="Fortune teller",
                      bio="Reads palms, keeps confidences.",
                      suspect=False, optional=True),
            make_char("otto", name="Otto Grimm", role="Fire-breather",
                      bio="Eats flame for coin, dines alone.",
                      optional=True),
        ],
        "clues": [
            make_clue("t01", 1, "host",
                     statement="The patron's gloves smell bitter; the "
                               "rigging above is untouched."),
            make_clue("t02", 1, "bram",
                     statement="Ada and the patron argued over the contract "
                               "at seven, in front of the whole tent.",
                     points=["ada"], herring=True),
            make_clue("t03", 1, "ada",
                     statement="Mori was seen climbing the rigging ladder "
                               "at half past seven, wearing the patron's "
                               "missing gloves.",
                     points=["mori"]),
            make_clue("t04", 2, "bram",
                     statement="Ada was on the trapeze, mid-act, in front "
                               "of two hundred people at the fatal hour.",
                     clears=["ada"]),
            make_clue("t05", 2, "pip",
                     statement="Bram was under the big top hauling stakes "
                               "with three witnesses until the whistle.",
                     clears=["bram"]),
            make_clue("t06", 2, "ada",
                     statement="Otto was breathering fire for the crowd "
                               "beside me the whole first half of the show.",
                     clears=["otto"]),
            make_clue("t07", 2, "nell",
                     statement="The fortune teller reads a bad season in "
                               "the cards, and nothing else tonight."),
            make_clue("t08", 1, "nell", to=["pip"],
                     statement="Privately, Nell tells Pip: the patron owed "
                               "everyone here something."),
        ],
        "solution": {
            "culprit": "mori",
            "means": "A bitter draught tipped into the patron's evening "
                     "tonic.",
            "motive": "The patron audited the books; Mori is the books.",
            "reveal": "The gloves were the confession: Mori wore them so "
                      "the draught would never touch the accountant's "
                      "hands, and forgot that gloves keep secrets only "
                      "from their owner.",
        },
    }


def clone(data):
    return copy.deepcopy(data)


def find_char(data, cid):
    return next(c for c in data["characters"] if c["id"] == cid)


def find_clue(data, kid):
    return next(c for c in data["clues"] if c["id"] == kid)
