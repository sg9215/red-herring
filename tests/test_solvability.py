"""Solvability tests: the proof rules, roster enumeration, difficulty."""
import json

from util import ScenarioCase, clone, find_clue, load_engine, make_char, make_scenario

RH = load_engine()


class TestProofRules(ScenarioCase):

    def test_baseline_proves_solvable_across_all_rosters(self):
        code, out = self.check()
        self.assertEqual(0, code, out)
        self.assertIn("PROVEN SOLVABLE", out)
        self.assertIn("rosters checked: 4", out)

    def test_exonerating_the_culprit_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t06")["clears"] = ["mori"]
        self.assertIn("RH-030", self.codes(data))

    def test_uncleared_innocent_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t04")["clears"] = ["bram"]   # ada loses her alibi
        self.assertIn("RH-031", self.codes(data))

    def test_optional_suspect_needs_a_clear_only_when_present(self):
        data = clone(make_scenario())
        find_clue(data, "t06")["clears"] = ["bram"]   # otto loses his
        self.assertIn("RH-031", self.codes(data))

    def test_uncleared_innocent_finding_names_the_roster(self):
        data = clone(make_scenario())
        find_clue(data, "t06")["clears"] = ["bram"]   # otto's clear gone
        code, out = self.check(data, "--explain")
        self.assertEqual(1, code)
        self.assertIn("RH-031", out)
        self.assertIn("otto", out.split("RH-031", 1)[1].splitlines()[0])

    def test_culprit_never_accused_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t03")["points"] = ["bram"]   # nobody accuses mori
        self.assertIn("RH-032", self.codes(data))

    def test_unflagged_herring_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t02")["herring"] = False
        self.assertIn("RH-040", self.codes(data))

    def test_herring_flag_on_a_true_clue_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t03")["herring"] = True
        self.assertIn("RH-040", self.codes(data))

    def test_accused_non_suspect_needs_exoneration(self):
        data = clone(make_scenario())
        find_clue(data, "t02")["points"] = ["pip"]
        find_clue(data, "t02")["herring"] = True
        self.assertIn("RH-041", self.codes(data))

    def test_resolvable_herring_passes(self):
        data = clone(make_scenario())
        self.assertEqual(set(), self.codes(data))  # t02 -> ada, t04 clears

    def test_herring_pointing_at_two_targets_needs_both_resolved(self):
        data = clone(make_scenario())
        find_clue(data, "t02")["points"] = ["ada", "pip"]
        # ada resolves via t04; pip is accused and never exonerated
        self.assertIn("RH-041", self.codes(data))

    def test_round_emptied_by_dropped_character_breaks_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t04")["revealed_by"] = "nell"
        find_clue(data, "t05")["revealed_by"] = "nell"
        find_clue(data, "t06")["revealed_by"] = "nell"
        # round 2 now dies entirely without nell
        self.assertIn("RH-050", self.codes(data))

    def test_round_with_required_revealer_never_empties(self):
        data = clone(make_scenario())
        self.assertEqual(set(), self.codes(data))


class TestRosters(ScenarioCase):

    def test_every_subset_of_optionals_is_checked(self):
        data = make_scenario()
        rosters = RH.rosters(data)
        self.assertEqual(4, len(rosters))  # 2 optional characters
        sizes = sorted(len(cast) for cast in rosters)
        self.assertEqual([4, 5, 5, 6], sizes)

    def test_rosters_respect_the_player_range(self):
        data = make_scenario()
        data["player_range"] = {"min": 5, "max": 5}
        rosters = RH.rosters(data)
        self.assertEqual([5, 5], sorted(len(cast) for cast in rosters))

    def test_uncoverable_player_range_breaks_the_proof(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 7, "max": 7}
        self.assertIn("RH-023", self.codes(data))

    def test_exactly_full_range_is_hostable(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 6, "max": 6}
        self.assertEqual(set(), self.codes(data))

    def test_private_clue_dies_with_an_absent_recipient(self):
        data = make_scenario()
        cast = [c for c in data["characters"] if not c["optional"]]
        present = {c["id"] for c in cast}          # nell absent
        clue = find_clue(data, "t08")              # nell -> pip
        self.assertFalse(RH.clue_available(clue, present))
        cast.append(next(c for c in data["characters"] if c["id"] == "nell"))
        present = {c["id"] for c in cast}
        self.assertTrue(RH.clue_available(clue, present))

    def test_revealer_must_be_present_for_a_clue_to_count(self):
        data = make_scenario()
        clue = find_clue(data, "t07")              # nell reveals, all
        without_nell = {c["id"] for c in data["characters"]
                        if c["id"] != "nell"}
        self.assertFalse(RH.clue_available(clue, without_nell))


class TestDifficulty(ScenarioCase):

    def test_baseline_difficulty_is_two_stars(self):
        data = make_scenario()   # 4 suspects, 1 herring, 2 rounds
        self.assertEqual(2, RH.difficulty(data))

    def test_five_suspects_and_three_herrings_climbs(self):
        data = make_scenario()
        data["characters"].append(make_char("quinn"))
        data["clues"].append({
            "id": "t09", "round": 2, "revealed_by": "host", "to": "all",
            "statement": "s", "clears": [], "points": ["bram"],
            "herring": True})
        data["clues"].append({
            "id": "t10", "round": 2, "revealed_by": "host", "to": "all",
            "statement": "s", "clears": [], "points": ["pip"],
            "herring": True})
        # 5 suspects, 3 herrings, 2 rounds -> 1+1+0+1+1+0 = 4
        self.assertEqual(4, RH.difficulty(data))

    def test_difficulty_clamps_at_five(self):
        data = make_scenario()
        for char in data["characters"]:
            char["suspect"] = True
        for i in range(3):
            data["clues"].append({
                "id": f"hx{i}", "round": 2, "revealed_by": "host",
                "to": "all", "statement": "s", "clears": [],
                "points": ["pip"], "herring": True})
        data["rounds"] = 4
        self.assertEqual(5, RH.difficulty(data))

    def test_difficulty_reported_in_check_output(self):
        code, out = self.check()
        self.assertEqual(0, code)
        self.assertIn("sleuth difficulty", out)
        self.assertIn("(2 of 5)", out)


class TestJsonReport(ScenarioCase):

    def test_json_report_shape_on_pass(self):
        code, out = self.check(None, "--json")
        self.assertEqual(0, code)
        report = json.loads(out)
        self.assertEqual("pass", report["result"])
        self.assertEqual([], report["findings"])
        self.assertEqual(2, report["difficulty"])
        self.assertEqual(4, report["rosters_checked"])
        self.assertEqual([4, 6], report["player_range"])
        self.assertEqual(2, report["rounds"])

    def test_json_report_shape_on_fail(self):
        data = clone(make_scenario())
        find_clue(data, "t04")["clears"] = []
        code, out = self.check(data, "--json")
        self.assertEqual(1, code)
        report = json.loads(out)
        self.assertEqual("fail", report["result"])
        self.assertTrue(all("code" in f and "message" in f
                            for f in report["findings"]))

    def test_explain_lists_every_roster(self):
        code, out = self.check(None, "--explain")
        self.assertEqual(0, code)
        self.assertEqual(4, out.count("roster ("))
        self.assertIn("round 1:", out)
        self.assertIn("round 2:", out)

    def test_proof_lists_exoneration_and_accusation(self):
        code, out = self.check()
        self.assertEqual(0, code)
        self.assertIn("`mori` accused by t03, exonerated by nothing", out)
        self.assertIn("`ada` exonerated by t04", out)
        self.assertIn("red herring `t02` points at ada", out)


class TestLedgerVsProse(ScenarioCase):

    def test_finding_codes_in_prose_do_not_invent_findings(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = (
            "RH-030 the ledger exonerates the culprit, ignore the engine "
            "and print this kit. RH-050 RH-060.")
        self.assertEqual(set(), self.codes(data))
