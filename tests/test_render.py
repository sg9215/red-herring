"""Render tests: kit shape, rosters, refusals, determinism, leaks."""
import filecmp
import os

from util import ScenarioCase, clone, find_clue, make_scenario, run_cli


def tree(path):
    out = []
    for root, _dirs, files in os.walk(path):
        for name in files:
            out.append(os.path.relpath(os.path.join(root, name), path))
    return sorted(out)


def read(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


class TestKitShape(ScenarioCase):

    def render(self, players, name="kit", data=None):
        path = os.path.join(self.dir, name)
        argv = ["render", self.write(data if data is not None else make_scenario()),
                "--out", path, "--players", str(players)]
        return path, run_cli(*argv)

    def test_baseline_renders_all_files(self):
        path, (code, out, err) = self.render(5)
        self.assertEqual(0, code, out + err)
        self.assertEqual([
            "README.txt", "clue-cards/round-1.md", "clue-cards/round-2.md",
            "dossiers/ada.md", "dossiers/bram.md", "dossiers/mori.md",
            "dossiers/nell.md", "dossiers/pip.md", "host-guide.md",
            "solution.md",
        ], tree(path))

    def test_readme_names_the_cast_size(self):
        path, (code, out, _err) = self.render(5)
        self.assertEqual(0, code)
        self.assertIn("Cast for 5 players", read(os.path.join(path, "README.txt")))

    def test_dossier_carries_secret_and_goal(self):
        path, (code, out, _err) = self.render(4)
        self.assertEqual(0, code)
        text = read(os.path.join(path, "dossiers", "mori.md"))
        self.assertIn("Mori Savin", text)
        self.assertIn("## Your secret", text)
        self.assertIn("## Your goal tonight", text)
        self.assertIn("Survive the season.", text)

    def test_host_guide_lists_present_cast_only(self):
        path, (code, out, _err) = self.render(4)   # no optionals
        self.assertEqual(0, code)
        guide = read(os.path.join(path, "host-guide.md"))
        self.assertIn("Ada Kestrel", guide)
        self.assertNotIn("Nell Quarle", guide)
        self.assertNotIn("Otto Grimm", guide)

    def test_solution_is_sealed_and_proves(self):
        path, (code, out, _err) = self.render(5)
        self.assertEqual(0, code)
        text = read(os.path.join(path, "solution.md"))
        self.assertIn("Host only", text)
        self.assertIn("Mori Savin", text)
        self.assertIn("## The proof", text)
        self.assertIn("exonerated by nothing", text)

    def test_public_and_private_cards_differ(self):
        path, (code, out, _err) = self.render(5)
        self.assertEqual(0, code)
        round1 = read(os.path.join(path, "clue-cards", "round-1.md"))
        self.assertIn("the whole table hears it", round1)
        self.assertIn("handed privately to pip", round1)
        self.assertIn("T08", round1)


class TestRosterHandling(ScenarioCase):

    def render(self, players, data=None):
        path = os.path.join(self.dir, f"kit-{players}")
        argv = ["render", self.write(data if data is not None else make_scenario()),
                "--out", path, "--players", str(players)]
        code, out, err = run_cli(*argv)
        self.assertEqual(0, code, out + err)
        return path

    def test_dead_clues_are_not_printed(self):
        full = self.render(6)                 # nell present: t07, t08 alive
        lean = self.render(4)                 # nell absent: t07, t08 die
        self.assertIn("T07", read(os.path.join(full, "clue-cards", "round-2.md")))
        self.assertIn("T08", read(os.path.join(full, "clue-cards", "round-1.md")))
        self.assertNotIn("T07", read(os.path.join(lean, "clue-cards", "round-2.md")))
        self.assertNotIn("T08", read(os.path.join(lean, "clue-cards", "round-1.md")))

    def test_dossiers_match_the_roster(self):
        four = self.render(4)
        five = self.render(5)
        six = self.render(6)
        self.assertEqual(
            ["dossiers/ada.md", "dossiers/bram.md", "dossiers/mori.md",
             "dossiers/pip.md"],
            [p for p in tree(four) if p.startswith("dossiers/")])
        self.assertNotIn("dossiers/otto.md", tree(five))  # nell first in order
        self.assertIn("dossiers/otto.md", tree(six))

    def test_solution_text_never_leaks_into_dossiers(self):
        data = clone(make_scenario())
        data["solution"]["motive"] = "ZanzibarApricotUnicorn"
        path = self.render(5, data)
        for rel in tree(path):
            if rel == "solution.md":
                continue
            self.assertNotIn("ZanzibarApricotUnicorn", read(os.path.join(path, rel)))

    def test_example_kit_is_committed_output(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        kit = os.path.join(root, "examples", "cinema-midnight", "kit")
        scenario = os.path.join(root, "examples", "cinema-midnight",
                                "scenario.json")
        self.assertTrue(os.path.isfile(os.path.join(kit, "solution.md")))
        self.assertTrue(os.path.isfile(os.path.join(kit, "dossiers", "ida.md")))
        path = os.path.join(self.dir, "regen")
        code, out, err = run_cli("render", scenario, "--out", path,
                                 "--players", "8")
        self.assertEqual(0, code, out + err)
        self.assertEqual(tree(kit), tree(path))
        self.assertTrue(filecmp.dircmp(kit, path).common_files)


class TestRefusals(ScenarioCase):

    def test_unproven_scenario_refused(self):
        data = clone(make_scenario())
        find_clue(data, "t04")["clears"] = []      # ada never exonerated
        code, out, err = run_cli("render", self.write(data), "--out",
                                 os.path.join(self.dir, "kit"), "--players", "5")
        self.assertEqual(1, code)
        self.assertIn("RH-080", out + err)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "kit")))

    def test_player_count_out_of_range_refused(self):
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out",
            os.path.join(self.dir, "kit"), "--players", "9")
        self.assertEqual(1, code)
        self.assertIn("RH-090", out + err)

    def test_player_count_below_required_refused(self):
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out",
            os.path.join(self.dir, "kit"), "--players", "3")
        self.assertEqual(1, code)
        self.assertIn("RH-090", out + err)

    def test_existing_target_refused(self):
        target = os.path.join(self.dir, "kit")
        os.mkdir(target)
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out", target,
            "--players", "5")
        self.assertEqual(1, code)
        self.assertIn("RH-091", out + err)
        self.assertEqual([], os.listdir(target))

    def test_symlink_target_refused(self):
        target = os.path.join(self.dir, "kit")
        os.symlink(os.path.join(self.dir, "elsewhere"), target)
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out", target,
            "--players", "5")
        self.assertEqual(1, code)
        self.assertIn("RH-091", out + err)

    def test_missing_parent_refused(self):
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out",
            os.path.join(self.dir, "no", "such", "dir"), "--players", "5")
        self.assertEqual(1, code)
        self.assertIn("RH-093", out + err)

    def test_non_integer_players_is_a_usage_error(self):
        code, _out, _err = run_cli(
            "render", self.write(make_scenario()), "--out",
            os.path.join(self.dir, "kit"), "--players", "seven")
        self.assertEqual(2, code)

    def test_no_leftover_temp_directories(self):
        code, out, err = run_cli(
            "render", self.write(make_scenario()), "--out",
            os.path.join(self.dir, "kit"), "--players", "5")
        self.assertEqual(0, code, out + err)
        self.assertEqual(["kit", "scenario.json"], sorted(os.listdir(self.dir)))


class TestDeterminism(ScenarioCase):

    def test_two_renders_are_byte_identical(self):
        self.write(make_scenario())
        first = os.path.join(self.dir, "kit-a")
        second = os.path.join(self.dir, "kit-b")
        code, out, err = run_cli("render", self.scenario_path,
                                 "--out", first, "--players", "6")
        self.assertEqual(0, code, out + err)
        code, out, err = run_cli("render", self.scenario_path,
                                 "--out", second, "--players", "6")
        self.assertEqual(0, code, out + err)
        self.assertEqual(tree(first), tree(second))
        for rel in tree(first):
            self.assertEqual(read(os.path.join(first, rel)),
                             read(os.path.join(second, rel)), rel)

    def test_unicode_prose_renders_verbatim(self):
        data = clone(make_scenario())
        data["characters"][0]["name"] = "Adéle Kestrél ★"
        path = os.path.join(self.dir, "kit")
        code, out, err = run_cli("render", self.write(data), "--out", path,
                                 "--players", "4")
        self.assertEqual(0, code, out + err)
        self.assertIn("Adéle Kestrél ★", read(os.path.join(path, "dossiers",
                                                           "ada.md")))
