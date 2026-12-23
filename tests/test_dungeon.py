"""Tests for Number Dungeon v3. Run with: python -m unittest discover -s tests -v"""
import importlib.util
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "dungeon-v3.py"

spec = importlib.util.spec_from_file_location("dungeon_v3", SCRIPT)
dungeon = importlib.util.module_from_spec(spec)
sys.modules["dungeon_v3"] = dungeon
spec.loader.exec_module(dungeon)


def make_hero(pc_index=0):
    return dungeon.new_hero(dungeon.CLASSES[pc_index])


class HeroTests(unittest.TestCase):
    def test_heal_never_exceeds_max(self):
        hero = make_hero()
        hero.hp = hero.max_hp - 5
        self.assertEqual(hero.heal(100), 5)
        self.assertEqual(hero.hp, hero.max_hp)

    def test_potion_refused_at_full_health(self):
        hero = make_hero()
        ok, _ = dungeon.use_potion(hero)
        self.assertFalse(ok)
        self.assertEqual(hero.potions, hero.pc.potions)

    def test_potion_consumed_when_hurt(self):
        hero = make_hero()
        hero.hp = 10
        ok, _ = dungeon.use_potion(hero)
        self.assertTrue(ok)
        self.assertEqual(hero.potions, hero.pc.potions - 1)
        self.assertEqual(hero.hp, 10 + hero.pc.heal)

    def test_empty_pack_refuses_potion(self):
        hero = make_hero()
        hero.potions = 0
        hero.hp = 1
        ok, _ = dungeon.use_potion(hero)
        self.assertFalse(ok)


class EnemyTests(unittest.TestCase):
    def test_enemy_tiers(self):
        self.assertEqual(dungeon.make_enemy(1).name, "Goblin Skirmisher")
        self.assertEqual(dungeon.make_enemy(3).name, "Ironbound Brute")
        self.assertEqual(dungeon.make_enemy(7).name, "Ash Warden")

    def test_enemies_get_stronger(self):
        self.assertLess(dungeon.make_enemy(1).hp, dungeon.make_enemy(6).hp)
        self.assertLess(dungeon.make_enemy(1).attack, dungeon.make_enemy(6).attack)

    def test_boss_is_flagged(self):
        boss = dungeon.make_boss()
        self.assertTrue(boss.boss)
        self.assertEqual(boss.name, "Bone Tyrant")


class ScoreTests(unittest.TestCase):
    def test_cleared_bonus(self):
        hero = make_hero()
        fell = dungeon.compute_score(hero, cleared=False)
        cleared = dungeon.compute_score(hero, cleared=True)
        self.assertEqual(cleared - fell, 500)

    def test_negative_hp_does_not_lower_score(self):
        hero = make_hero()
        hero.gold = 0
        hero.potions = 0
        hero.kills = 0
        hero.floor = 1
        hero.hp = -20
        self.assertEqual(dungeon.compute_score(hero, cleared=False), 0)

    def test_record_score_keeps_best_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            with mock.patch.object(dungeon, "SCORE_PATH", path):
                for value in range(1, 15):
                    dungeon.record_score({"name": "t", "score": value})
                saved = dungeon.load_scores()
        self.assertEqual(len(saved), dungeon.SCORE_LIMIT)
        self.assertEqual(saved[0]["score"], 14)

    def test_corrupt_score_file_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            path.write_text("this is not json", encoding="utf-8")
            with mock.patch.object(dungeon, "SCORE_PATH", path):
                self.assertEqual(dungeon.load_scores(), [])


class InputTests(unittest.TestCase):
    def test_read_choice_retries_until_valid(self):
        answers = iter(["zzz", "  b ", "2"])
        with mock.patch("builtins.input", side_effect=lambda prompt="": next(answers)):
            with mock.patch("sys.stdout"):
                self.assertEqual(dungeon.read_choice("? ", ("1", "2", "B")), "B")

    def test_read_int_rejects_out_of_range(self):
        answers = iter(["99", "abc", "7"])
        with mock.patch("builtins.input", side_effect=lambda prompt="": next(answers)):
            with mock.patch("sys.stdout"):
                self.assertEqual(dungeon.read_int("? ", 1, 20), 7)


class RoomTests(unittest.TestCase):
    def test_oracle_rewards_correct_guess(self):
        seed = 3
        secret = random.Random(seed).randint(1, 20)
        hero = make_hero()
        gold_before = hero.gold
        answers = iter([str(secret)])
        with mock.patch("builtins.input", side_effect=lambda prompt="": next(answers)), \
                mock.patch.object(dungeon, "press_enter"), \
                mock.patch("sys.stdout"):
            alive, _ = dungeon.room_oracle(hero, random.Random(seed))
        self.assertTrue(alive)
        self.assertEqual(hero.gold, gold_before + 40)

    def test_fight_always_ends(self):
        for seed in range(20):
            hero = make_hero(seed % 3)
            enemy = dungeon.make_enemy(1 + seed % 6)
            with mock.patch("builtins.input", return_value="A"), \
                    mock.patch.object(dungeon, "press_enter"), \
                    mock.patch.object(dungeon, "clear_screen"), \
                    mock.patch("sys.stdout"):
                won = dungeon.fight(hero, enemy, random.Random(seed))
            self.assertIsInstance(won, bool)
            if won:
                self.assertGreater(hero.kills, 0)
            else:
                self.assertLessEqual(hero.hp, 0)


class CommandLineTests(unittest.TestCase):
    def test_menu_how_to_play_then_quit(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--no-color", "--seed", "1"],
            input="2\n\n4\n",
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HOW TO PLAY", result.stdout)

    def test_version_flag(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--version"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn(dungeon.VERSION, result.stdout)


if __name__ == "__main__":
    unittest.main()
