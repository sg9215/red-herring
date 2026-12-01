"""Schema validation tests: bounds, ids, references, text safety."""
import json
import os

from util import (ScenarioCase, clone, find_char, make_char, make_clue,
                  make_scenario, run_cli)


class TestBaselinePasses(ScenarioCase):

    def test_baseline_scenario_passes(self):
        code, out = self.check()
        self.assertEqual(0, code, out)
        self.assertIn("PROVEN SOLVABLE", out)

    def test_example_scenario_passes(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(root, "examples", "cinema-midnight",
                            "scenario.json")
        code, out, err = run_cli("check", path)
        self.assertEqual(0, code, out + err)
        self.assertIn("PROVEN SOLVABLE", out + err)


class TestMalformedFiles(ScenarioCase):

    def test_missing_file_is_operational_error(self):
        code, out, err = run_cli("check", os.path.join(self.dir, "nope.json"))
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_directory_as_scenario_file(self):
        code, out, err = run_cli("check", self.dir)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_invalid_json_is_operational_error(self):
        path = os.path.join(self.dir, "bad.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        code, out, err = run_cli("check", path)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_root_array_is_operational_error(self):
        path = os.path.join(self.dir, "arr.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("[1, 2, 3]")
        code, out, err = run_cli("check", path)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_non_utf8_is_operational_error(self):
        path = os.path.join(self.dir, "bin.json")
        with open(path, "wb") as handle:
            handle.write(b'{"schema": "\xff\xfe"}')
        code, out, err = run_cli("check", path)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_wrong_schema_tag_is_operational_error(self):
        data = clone(make_scenario())
        data["schema"] = "red-herring.scenario/2"
        self.write(data)
        code, out, err = run_cli("check", self.scenario_path)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_oversized_file_is_operational_error(self):
        data = clone(make_scenario())
        data["title"] = "x" * 200_000
        self.write(data)  # ~200 KB, still under content limits by bytes
        path = self.scenario_path
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(" " * 100_000)  # push past 256 KiB
        code, out, err = run_cli("check", path)
        self.assertEqual(2, code)
        self.assertIn("RH-001", out + err)

    def test_deep_json_nesting_is_caught_not_crashed(self):
        path = os.path.join(self.dir, "deep.json")
        payload = "[" * 100_000 + "]" * 100_000
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(payload)
        code, out, err = run_cli("check", path)
        self.assertEqual(2, code)
        self.assertIn("RH-002", out + err)


class TestFieldBounds(ScenarioCase):

    def test_missing_title(self):
        data = clone(make_scenario())
        del data["title"]
        self.assertIn("RH-010", self.codes(data))

    def test_title_too_short(self):
        data = clone(make_scenario())
        data["title"] = "ab"
        self.assertIn("RH-010", self.codes(data))

    def test_title_too_long(self):
        data = clone(make_scenario())
        data["title"] = "t" * 121
        self.assertIn("RH-010", self.codes(data))

    def test_setting_too_long(self):
        data = clone(make_scenario())
        data["setting"] = "s" * 601
        self.assertIn("RH-010", self.codes(data))

    def test_victim_not_object(self):
        data = clone(make_scenario())
        data["victim"] = "Aurelia"
        self.assertIn("RH-010", self.codes(data))

    def test_victim_name_too_short(self):
        data = clone(make_scenario())
        data["victim"]["name"] = "A"
        self.assertIn("RH-010", self.codes(data))

    def test_victim_blurb_missing(self):
        data = clone(make_scenario())
        del data["victim"]["blurb"]
        self.assertIn("RH-010", self.codes(data))

    def test_player_range_below_minimum(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 3, "max": 6}
        self.assertIn("RH-012", self.codes(data))

    def test_player_range_above_maximum(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 4, "max": 13}
        self.assertIn("RH-012", self.codes(data))

    def test_player_range_min_above_max(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 6, "max": 4}
        self.assertIn("RH-012", self.codes(data))

    def test_player_range_spread_too_wide(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 4, "max": 9}
        self.assertIn("RH-012", self.codes(data))

    def test_player_range_non_integer(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": "four", "max": 6}
        self.assertIn("RH-010", self.codes(data))

    def test_rounds_below_minimum(self):
        data = clone(make_scenario())
        data["rounds"] = 1
        self.assertIn("RH-012", self.codes(data))

    def test_rounds_above_maximum(self):
        data = clone(make_scenario())
        data["rounds"] = 6
        self.assertIn("RH-012", self.codes(data))

    def test_rounds_boolean_is_not_an_integer(self):
        data = clone(make_scenario())
        data["rounds"] = True
        self.assertIn("RH-010", self.codes(data))

    def test_too_few_characters(self):
        data = clone(make_scenario())
        data["characters"] = data["characters"][:4]
        self.assertIn("RH-012", self.codes(data))

    def test_too_many_characters(self):
        data = clone(make_scenario())
        data["characters"] = [clone(data["characters"][0])
                               for _ in range(13)]
        self.assertIn("RH-012", self.codes(data))

    def test_character_name_too_short(self):
        data = clone(make_scenario())
        data["characters"][0]["name"] = "A"
        self.assertIn("RH-010", self.codes(data))

    def test_character_role_too_short(self):
        data = clone(make_scenario())
        data["characters"][0]["role"] = "X"
        self.assertIn("RH-010", self.codes(data))

    def test_secret_too_long(self):
        data = clone(make_scenario())
        data["characters"][0]["secret"] = "s" * 601
        self.assertIn("RH-010", self.codes(data))

    def test_goal_too_long(self):
        data = clone(make_scenario())
        data["characters"][0]["goal"] = "g" * 301
        self.assertIn("RH-010", self.codes(data))

    def test_suspect_flag_not_boolean(self):
        data = clone(make_scenario())
        data["characters"][0]["suspect"] = "yes"
        self.assertIn("RH-010", self.codes(data))

    def test_too_few_clues(self):
        data = clone(make_scenario())
        data["clues"] = data["clues"][:4]
        self.assertIn("RH-012", self.codes(data))

    def test_too_many_clues(self):
        data = clone(make_scenario())
        data["clues"] = [clone(data["clues"][0]) for _ in range(41)]
        for i, clue in enumerate(data["clues"]):
            clue["id"] = f"c{i:02d}"
        self.assertIn("RH-012", self.codes(data))

    def test_solution_means_too_short(self):
        data = clone(make_scenario())
        data["solution"]["means"] = "ab"
        self.assertIn("RH-010", self.codes(data))

    def test_solution_reveal_too_long(self):
        data = clone(make_scenario())
        data["solution"]["reveal"] = "r" * 901
        self.assertIn("RH-010", self.codes(data))


class TestIds(ScenarioCase):

    def test_uppercase_id_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["id"] = "Ada"
        self.assertIn("RH-011", self.codes(data))

    def test_underscore_id_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["id"] = "ada_kestrel"
        self.assertIn("RH-011", self.codes(data))

    def test_path_traversal_id_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["id"] = "../etc-passwd"
        self.assertIn("RH-011", self.codes(data))

    def test_reserved_host_id_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["id"] = "host"
        self.assertIn("RH-011", self.codes(data))

    def test_duplicate_character_id_rejected(self):
        data = clone(make_scenario())
        data["characters"][1]["id"] = data["characters"][0]["id"]
        self.assertIn("RH-011", self.codes(data))

    def test_duplicate_clue_id_rejected(self):
        data = clone(make_scenario())
        data["clues"][1]["id"] = data["clues"][0]["id"]
        self.assertIn("RH-011", self.codes(data))

    def test_clue_id_colliding_with_character_id_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["id"] = data["characters"][0]["id"]
        self.assertIn("RH-011", self.codes(data))

    def test_longest_legal_id_accepted(self):
        data = clone(make_scenario())
        new_id = "a" + "b" * 31
        find_char(data, "ada")["id"] = new_id
        for clue in data["clues"]:
            if clue["revealed_by"] == "ada":
                clue["revealed_by"] = new_id
            clue["points"] = [new_id if p == "ada" else p
                               for p in clue["points"]]
            clue["clears"] = [new_id if c == "ada" else c
                              for c in clue["clears"]]
        self.assertEqual(set(), self.codes(data))


class TestReferences(ScenarioCase):

    def test_unknown_revealer_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["revealed_by"] = "stranger"
        self.assertIn("RH-013", self.codes(data))

    def test_clue_round_out_of_range(self):
        data = clone(make_scenario())
        data["clues"][0]["round"] = 3
        self.assertIn("RH-010", self.codes(data))

    def test_clue_round_zero_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["round"] = 0
        self.assertIn("RH-010", self.codes(data))

    def test_unknown_recipient_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["to"] = ["stranger"]
        self.assertIn("RH-013", self.codes(data))

    def test_duplicate_recipient_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["to"] = ["ada", "ada"]
        self.assertIn("RH-013", self.codes(data))

    def test_clue_delivered_to_its_own_revealer_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["revealed_by"] = "ada"
        data["clues"][0]["to"] = ["ada"]
        self.assertIn("RH-015", self.codes(data))

    def test_recipient_list_over_bound(self):
        data = clone(make_scenario())
        data["clues"][0]["to"] = ["who"] * 7
        self.assertIn("RH-012", self.codes(data))

    def test_clears_list_over_bound(self):
        data = clone(make_scenario())
        data["clues"][0]["clears"] = ["who"] * 7
        self.assertIn("RH-012", self.codes(data))

    def test_unknown_cleared_id_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["clears"] = ["stranger"]
        self.assertIn("RH-013", self.codes(data))

    def test_unknown_pointed_id_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["points"] = ["stranger"]
        self.assertIn("RH-013", self.codes(data))

    def test_duplicate_cleared_id_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["clears"] = ["ada", "ada"]
        self.assertIn("RH-013", self.codes(data))

    def test_unknown_culprit_rejected(self):
        data = clone(make_scenario())
        data["solution"]["culprit"] = "stranger"
        self.assertIn("RH-013", self.codes(data))

    def test_culprit_must_be_a_suspect(self):
        data = clone(make_scenario())
        data["solution"]["culprit"] = "pip"
        self.assertIn("RH-020", self.codes(data))

    def test_culprit_must_be_required(self):
        data = clone(make_scenario())
        data["solution"]["culprit"] = "otto"
        self.assertIn("RH-020", self.codes(data))

    def test_fewer_than_three_suspects_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["suspect"] = False
        data["characters"][1]["suspect"] = False
        self.assertIn("RH-021", self.codes(data))

    def test_more_than_four_optional_characters_rejected(self):
        data = clone(make_scenario())
        for char in data["characters"]:
            char["optional"] = True
        self.assertIn("RH-022", self.codes(data))


class TestLedgerShape(ScenarioCase):

    def test_to_audience_string_must_be_all(self):
        data = clone(make_scenario())
        data["clues"][0]["to"] = "everyone"
        self.assertIn("RH-010", self.codes(data))

    def test_to_audience_cannot_be_empty_list(self):
        data = clone(make_scenario())
        data["clues"][0]["to"] = []
        self.assertIn("RH-012", self.codes(data))

    def test_clears_must_be_a_list(self):
        data = clone(make_scenario())
        data["clues"][0]["clears"] = "ada"
        self.assertIn("RH-010", self.codes(data))

    def test_herring_flag_must_be_boolean(self):
        data = clone(make_scenario())
        data["clues"][0]["herring"] = "maybe"
        self.assertIn("RH-010", self.codes(data))

    def test_clue_clearing_and_accusing_same_character_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["revealed_by"] = "bram"
        data["clues"][0]["clears"] = ["ada"]
        data["clues"][0]["points"] = ["ada"]
        self.assertIn("RH-070", self.codes(data))

    def test_flavor_over_budget_rejected(self):
        data = clone(make_scenario())
        data["clues"][2]["points"] = []   # 4 of 8 flavor-only = 50%
        self.assertIn("RH-060", self.codes(data))

    def test_flavor_within_budget_accepted(self):
        data = clone(make_scenario())
        self.assertEqual(set(), self.codes(data))  # 3 of 8 = 37.5%


class TestTextSafety(ScenarioCase):

    def test_control_character_in_statement_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "safe\x1b[0m text"
        self.assertIn("RH-014", self.codes(data))

    def test_nul_character_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "a\x00b"
        self.assertIn("RH-014", self.codes(data))

    def test_bidi_override_rejected(self):
        data = clone(make_scenario())
        data["characters"][0]["name"] = "Ada\u202EKestrel"
        self.assertIn("RH-014", self.codes(data))

    def test_word_joiner_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "joins\u2060invisibly"
        self.assertIn("RH-014", self.codes(data))

    def test_bom_in_text_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "\ufeffleading bom"
        self.assertIn("RH-014", self.codes(data))

    def test_surrogate_escape_rejected(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "broken\ud800half"
        # write with ASCII escapes so the lone surrogate reaches the file
        path = os.path.join(self.dir, "surrogate.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=True, indent=2)
        code, out, err = run_cli("check", path)
        self.assertEqual(1, code)
        self.assertIn("RH-014", out + err)

    def test_newline_allowed_in_multiline_statement(self):
        data = clone(make_scenario())
        data["clues"][0]["statement"] = "line one\nline two"
        self.assertEqual(set(), self.codes(data))

    def test_unicode_prose_accepted(self):
        data = clone(make_scenario())
        data["characters"][0]["name"] = "Adéle Kestrel-Träser ★"
        data["clues"][0]["statement"] = "L’amour du cirque, n’est-ce pas?"
        self.assertEqual(set(), self.codes(data))
