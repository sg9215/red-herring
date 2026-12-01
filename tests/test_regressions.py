"""Regression pins: every bug found during development or review, pinned so
it can never quietly return.

Each pin names the bug it guards against. Do not remove or weaken a pin;
if it fails, fix the engine, not the test.
"""
import json
import os

from util import ScenarioCase, clone, find_clue, make_scenario, run_cli


class RegressionCheckJsonAlwaysJson(ScenarioCase):
    """Bug (development, 2026-12-01): `check --json` printed plain-text
    findings for schema-level problems and only emitted JSON after the
    schema was clean, so agent loops parsing the report crashed on
    exactly the scenarios that needed iteration."""

    def test_json_is_emitted_for_schema_findings(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 3, "max": 6}   # RH-012, schema level
        code, out = self.check(data, "--json")
        self.assertEqual(1, code)
        report = json.loads(out)            # must parse
        self.assertEqual("fail", report["result"])
        self.assertTrue(any(f["code"] == "RH-012"
                            for f in report["findings"]))

    def test_json_is_emitted_for_malformed_files(self):
        path = os.path.join(self.dir, "broken.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("{nope")
        code, out, err = run_cli("check", path, "--json")
        self.assertEqual(2, code)
        report = json.loads(out + err if not out else out)
        self.assertEqual("fail", report["result"])
        self.assertTrue(report["findings"])

    def test_json_pass_report_stays_machine_readable(self):
        code, out = self.check(None, "--json")
        self.assertEqual(0, code)
        report = json.loads(out)
        self.assertEqual("pass", report["result"])
        self.assertEqual([], report["findings"])


class RegressionIntTypeIsFieldProblem(ScenarioCase):
    """Bug (development, 2026-12-01): a wrong *type* for player_range.min
    or rounds was reported with the count code (RH-012) instead of the
    field code (RH-010), so authors were told to change a number's value
    when the number was the wrong kind of thing entirely."""

    def test_non_integer_player_range_bound_is_a_field_problem(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": "four", "max": 6}
        self.assertIn("RH-010", self.codes(data))
        self.assertNotIn("RH-012", self.codes(data))

    def test_boolean_rounds_is_a_field_problem(self):
        data = clone(make_scenario())
        data["rounds"] = True
        self.assertIn("RH-010", self.codes(data))
        self.assertNotIn("RH-012", self.codes(data))

    def test_out_of_range_player_count_is_still_a_count_problem(self):
        data = clone(make_scenario())
        data["player_range"] = {"min": 3, "max": 6}
        self.assertIn("RH-012", self.codes(data))


class RegressionSchemaGatesProof(ScenarioCase):
    """Documented semantics pinned so they cannot drift: schema findings
    are reported without attempting the proof (the proof needs a coherent
    ledger to reason over), and a passing `check` means every legal roster
    was proven, not just the one the host plans."""

    def test_schema_findings_are_reported_without_the_proof(self):
        data = clone(make_scenario())
        find_clue(data, "t04")["clears"] = ["bram"]  # proof-level break
        data["rounds"] = 6                            # schema-level break
        self.assertEqual({"RH-012"}, self.codes(data))

    def test_proof_finding_names_the_roster_it_failed_in(self):
        data = clone(make_scenario())
        find_clue(data, "t06")["clears"] = ["bram"]   # otto's clear gone
        code, out = self.check(data)
        self.assertEqual(1, code)
        self.assertIn("RH-031", out)
        self.assertIn("never exonerated", out)

    def test_pass_requires_every_roster_not_just_the_planned_one(self):
        data = clone(make_scenario())
        # ada's alibi can only be delivered by otto, who may not attend:
        # the fullest roster is fine, the legal smaller ones are not
        find_clue(data, "t04")["revealed_by"] = "otto"
        code, out = self.check(data)
        self.assertEqual(1, code, out)
        self.assertIn("RH-031", out)
        # narrowed to exactly the full roster, the same ledger passes
        data["player_range"] = {"min": 6, "max": 6}
        code, out = self.check(data)
        self.assertEqual(0, code, out)


class RegressionRenderRefusals(ScenarioCase):
    """Bug class (review, 2026-12-01): every refusal path must leave the
    filesystem exactly as it was. Pinned per path."""

    def refuse(self, *mutate):
        data = clone(make_scenario())
        for mutate_one in mutate:
            mutate_one(data)
        target = os.path.join(self.dir, "kit")
        code, out, err = run_cli("render", self.write(data), "--out", target,
                                 "--players", "5")
        self.assertEqual(1, code, out + err)
        self.assertFalse(os.path.exists(target), "refused render left a kit")
        self.assertEqual(["scenario.json"], os.listdir(self.dir),
                         "refused render left debris")

    def test_schema_refusal_leaves_no_trace(self):
        self.refuse(lambda d: d.update(rounds=6))

    def test_proof_refusal_leaves_no_trace(self):
        self.refuse(lambda d: find_clue(d, "t04").update(clears=["bram"]))

    def test_player_count_refusal_leaves_no_trace(self):
        self.refuse(lambda d: d.update(player_range={"min": 6, "max": 6}))
