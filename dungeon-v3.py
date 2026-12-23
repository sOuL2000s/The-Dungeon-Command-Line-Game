#!/usr/bin/env python3
"""Number Dungeon v3 - a terminal roguelike.

Standard library only (Python 3.10 or newer). Runs the same way in:
  * Windows: cmd.exe, PowerShell, Windows Terminal
  * macOS:   Terminal, iTerm2, and any other shell
  * Linux:   any terminal emulator and shell

Usage:
    python dungeon-v3.py [--seed N] [--no-color]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

VERSION = "3.0.0"
MIN_PYTHON = (3, 10)
MAX_FLOOR = 8
SCORE_LIMIT = 10
SCORE_PATH = Path.home() / ".number_dungeon_scores.json"

RESET = "\033[0m"
COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "white": "\033[97m",
    "dim": "\033[90m",
    "bold": "\033[1m",
}
USE_COLOR = False


# ---------------------------------------------------------------------------
# Terminal helpers (work on Windows, macOS and Linux)
# ---------------------------------------------------------------------------

def enable_windows_vt() -> bool:
    """Turn on ANSI escape handling in the Windows console (Windows 10+)."""
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
    except Exception:
        return False


def enable_color(force_off: bool) -> bool:
    """Decide whether to print ANSI colour codes."""
    if force_off or os.environ.get("NO_COLOR"):
        return False
    if not sys.stdout.isatty():
        return False
    if os.name == "nt":
        return enable_windows_vt()
    return os.environ.get("TERM", "dumb") != "dumb"


def paint(text: str, color: str) -> str:
    if not USE_COLOR:
        return text
    return f"{COLORS.get(color, '')}{text}{RESET}"


def clear_screen() -> None:
    if USE_COLOR:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()
    elif sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def press_enter(text: str = "  Press Enter to continue...") -> None:
    input(paint(text, "dim"))


def read_choice(prompt: str, options: Tuple[str, ...]) -> str:
    """Ask until the player types one of the options (case-insensitive)."""
    while True:
        raw = input(prompt).strip().upper()
        if raw in options:
            return raw
        print(paint(f"  Please type one of: {', '.join(options)}", "yellow"))


def read_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = input(prompt).strip()
        if raw.isascii() and raw.isdigit() and low <= int(raw) <= high:
            return int(raw)
        print(paint(f"  Enter a number from {low} to {high}.", "yellow"))


def confirm(prompt: str) -> bool:
    return input(prompt).strip().lower() in ("y", "yes")


def banner(lines: List[str], color: str) -> None:
    width = max(len(line) for line in lines) + 8
    bar = "=" * width
    print(paint(bar, color))
    for line in lines:
        print(paint(line.center(width), color))
    print(paint(bar, color))


# ---------------------------------------------------------------------------
# Game data
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PlayerClass:
    name: str
    blurb: str
    max_hp: int
    attack: int
    armor: int
    power_chance: float  # chance the Power Strike lands
    dodge: float         # chance to dodge a monster blow
    potions: int         # starting potions
    heal: int            # HP restored per potion


CLASSES: Tuple[PlayerClass, ...] = (
    PlayerClass("Knight", "Heavy armor and steady swings.", 42, 2, 1, 0.45, 0.00, 2, 16),
    PlayerClass("Rogue", "Quick and lucky. Dodges often.", 34, 3, 0, 0.55, 0.20, 2, 14),
    PlayerClass("Cleric", "Sturdy, with potions that heal more.", 38, 1, 1, 0.40, 0.05, 3, 20),
)

SHOP_ITEMS: Tuple[Tuple[str, str, int], ...] = (
    ("Crimson Potion", "+16 HP potion", 18),
    ("Whetstone", "+2 attack", 32),
    ("Plate Padding", "+1 armor", 28),
    ("Vitality Draught", "+8 max HP", 30),
)

DOORS = (
    "  +--------------+     +--------------+     +--------------+",
    "  |  [1] LEFT    |     | [2] CENTER   |     |  [3] RIGHT   |",
    "  |   .------.   |     |   .------.   |     |   .------.   |",
    "  |   |  ()  |   |     |   | [==] |   |     |   |  /\\  |   |",
    "  |   |      |   |     |   |  ()  |   |     |   | (  ) |   |",
    "  |   '------'   |     |   '------'   |     |   '------'   |",
    "  +--------------+     +--------------+     +--------------+",
)

GOBLIN_ART = (
    "       ,      ,",
    "      /(.-\"\"-.)\\",
    "      \\/  \\/ \\/  \\/",
    "       ( o   o )",
    "        \\   ^   /",
    "         '-...-'",
)
BRUTE_ART = (
    "    .---.  .---.",
    "   /     \\/     \\",
    "  |  [X]    [X]  |",
    "  |   .------.   |",
    "  |   |######|   |",
    "   \\  '------'  /",
    "    '---.  .---'",
)
WARDEN_ART = (
    "      .---.",
    "     /  |  \\",
    "    | (o) (o) |",
    "    |   /_\\   |",
    "   /  .-----.  \\",
    "  |  | / \\ |  |",
    "   \\  '---'  /",
)
BONE_TYRANT_ART = (
    "     _.-^^^-._",
    "    /  (x) (x)  \\",
    "   |     ___     |",
    "   |    |___|    |",
    "    \\   /^^^\\   /",
    "     '-.___.-'",
)
SHRINE_ART = (
    "        .   *   .",
    "     *    .:::.    *",
    "        .::' '::.",
    "       :::   |   :::",
    "        '::. .::'",
    "     ____'::: '____",
)
CHEST_ART = (
    "   ___________________________",
    "  /  _   _   _   _   _   _    \\",
    " +----------------------------+",
    " |      T R E A S U R E       |",
    " |    [o]   LOCKED   [o]      |",
    " +----------------------------+",
)
ORACLE_ART = (
    "        .-''''-.",
    "       /  .--.  \\",
    "      |  ( oo )  |",
    "       \\  '--'  /",
    "        '-....-'",
)
HOW_TO_PLAY = (
    "Descend eight floors. Each door opens one room.",
    "Rooms hold monsters, treasure chests, shrines, oracles, and traps.",
    "Doors 1 and 3 shift the odds slightly. Door 2 is neutral.",
    "Combat: [A] Strike, [R] Power Strike (big hit, can miss),",
    "        [G] Guard (halves the blow), [P] Potion.",
    "Every even floor opens the Quartermaster's shop.",
    "The Oracle thinks of a number from 1 to 20. Guess it in four tries.",
    "Floor 8 hides the Bone Tyrant. Defeat it to conquer the dungeon.",
    "Type your choice and press Enter. Works in any terminal.",
)


# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------

@dataclass
class Hero:
    pc: PlayerClass
    hp: int
    max_hp: int
    attack: int
    armor: int
    potions: int
    gold: int = 0
    kills: int = 0
    floor: int = 1

    def heal(self, amount: int) -> int:
        """Restore HP up to max. Returns how much was actually healed."""
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before


@dataclass
class Enemy:
    name: str
    hp: int
    attack: int
    art: Tuple[str, ...]
    boss: bool = False

    def __post_init__(self) -> None:
        self.max_hp = self.hp


def new_hero(pc: PlayerClass) -> Hero:
    return Hero(
        pc=pc,
        hp=pc.max_hp,
        max_hp=pc.max_hp,
        attack=pc.attack,
        armor=pc.armor,
        potions=pc.potions,
    )


def make_enemy(floor: int) -> Enemy:
    hp = 10 + 4 * floor
    attack = 3 + floor
    if floor <= 2:
        return Enemy("Goblin Skirmisher", hp, attack, GOBLIN_ART)
    if floor <= 4:
        return Enemy("Ironbound Brute", hp, attack, BRUTE_ART)
    return Enemy("Ash Warden", hp, attack, WARDEN_ART)


def make_boss() -> Enemy:
    return Enemy("Bone Tyrant", 44, 9, BONE_TYRANT_ART, boss=True)


def use_potion(hero: Hero) -> Tuple[bool, str]:
    if hero.potions <= 0:
        return False, "Your pack is empty."
    if hero.hp >= hero.max_hp:
        return False, "You are already at full health."
    healed = hero.heal(hero.pc.heal)
    hero.potions -= 1
    return True, f"You drink a potion and recover {healed} HP."


def compute_score(hero: Hero, cleared: bool) -> int:
    score = (
        hero.gold
        + max(0, hero.hp) * 3
        + hero.potions * 10
        + hero.kills * 15
        + (hero.floor - 1) * 20
    )
    if cleared:
        score += 500
    return score


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------

def draw_hud(hero: Hero) -> None:
    line = "=" * 70
    print(paint(line, "cyan"))
    status = (
        f"  FLOOR {hero.floor}/{MAX_FLOOR}   HP {hero.hp}/{hero.max_hp}   "
        f"POTIONS {hero.potions}   GOLD {hero.gold}   "
        f"ATK +{hero.attack}   ARMOR +{hero.armor}"
    )
    print(paint(status, "white"))
    print(paint(line, "cyan"))


def draw_art(art: Tuple[str, ...], color: str) -> None:
    for line in art:
        print(paint("    " + line, color))


def draw_doors() -> None:
    for line in DOORS:
        print(line)
    print("     Left: whispering draft     Center: iron-bound oak     Right: faint torchlight")


def show_stats(hero: Hero) -> None:
    clear_screen()
    banner(["ADVENTURER DOSSIER"], "yellow")
    print(f"  Class: {hero.pc.name} - {hero.pc.blurb}")
    print(f"  HP: {hero.hp}/{hero.max_hp}")
    print(f"  Attack bonus: +{hero.attack}")
    print(f"  Armor: +{hero.armor}")
    print(f"  Potions: {hero.potions}   Gold: {hero.gold}   Enemies slain: {hero.kills}")
    press_enter()


def show_how_to_play() -> None:
    clear_screen()
    banner(["HOW TO PLAY"], "cyan")
    for line in HOW_TO_PLAY:
        print("  " + line)
    press_enter()


# ---------------------------------------------------------------------------
# Combat and rooms
# ---------------------------------------------------------------------------

def won_fight(hero: Hero, enemy: Enemy, rng: random.Random) -> None:
    hero.kills += 1
    gold = rng.randint(10, 20) + hero.floor * 5
    if enemy.boss:
        gold *= 3
    hero.gold += gold
    dropped = enemy.boss or rng.random() < 0.35
    if dropped:
        hero.potions += 1
    clear_screen()
    banner(["VICTORY"], "green")
    print(f"  The {enemy.name} is vanquished. +{gold} gold.")
    if dropped:
        print("  It left behind a healing potion.")
    press_enter()


def fight(hero: Hero, enemy: Enemy, rng: random.Random) -> bool:
    """Run a battle. Returns True if the hero wins, False if the hero falls."""
    notes: List[Tuple[str, str]] = [(f"A {enemy.name} blocks the way!", "yellow")]
    while True:
        clear_screen()
        draw_hud(hero)
        print(f"  {paint(enemy.name, 'red')}   HP {enemy.hp}/{enemy.max_hp}   ATK {enemy.attack}")
        draw_art(enemy.art, "red")
        print()
        for text, color in notes[-2:]:
            print("  " + paint(text, color))
        print()
        if hero.hp <= 0:
            press_enter("  You have fallen. Press Enter...")
            return False
        print("  [A] Strike    [R] Power Strike    [G] Guard    [P] Potion")
        cmd = read_choice("  Move: ", ("A", "R", "G", "P"))

        turn: List[Tuple[str, str]] = []
        guard = False
        if cmd == "P":
            ok, text = use_potion(hero)
            if not ok:
                text += " You lose your turn."
            turn.append((text, "green" if ok else "red"))
        elif cmd == "G":
            guard = True
            turn.append(("You brace behind your shield.", "cyan"))
        elif cmd == "R":
            if rng.random() < hero.pc.power_chance:
                dmg = 2 * (rng.randint(7, 12) + hero.attack)
                enemy.hp -= dmg
                turn.append((f"POWER STRIKE! {dmg} damage!", "yellow"))
            else:
                turn.append(("Your wild swing misses!", "red"))
        else:
            dmg = rng.randint(7, 12) + hero.attack
            enemy.hp -= dmg
            turn.append((f"You strike for {dmg} damage.", "white"))

        if enemy.hp <= 0:
            won_fight(hero, enemy, rng)
            return True

        if rng.random() < hero.pc.dodge:
            turn.append(("You slip aside from the blow!", "green"))
        else:
            roll = max(1, enemy.attack + rng.randint(-1, 1))
            dmg = max(1, roll - hero.armor)
            if guard:
                dmg //= 2
            if dmg == 0:
                turn.append(("Your shield absorbs the blow completely!", "cyan"))
            else:
                hero.hp -= dmg
                turn.append((f"{enemy.name} hits you for {dmg} damage.", "red"))
        notes = turn


def room_monster(hero: Hero, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    enemy = make_enemy(hero.floor)
    if not fight(hero, enemy, rng):
        return False, ("", "red")
    return True, (f"Defeated the {enemy.name}.", "green")


def room_treasure(hero: Hero, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    gold = rng.randint(18, 40) + hero.floor * 7
    hero.gold += gold
    clear_screen()
    print(paint("\n".join(CHEST_ART), "yellow"))
    print(f"\n  You pry open an ancient coffer and claim {gold} gold.")
    press_enter()
    return True, (f"Claimed {gold} gold from a treasure chest.", "yellow")


def room_shrine(hero: Hero, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    clear_screen()
    print(paint("\n".join(SHRINE_ART), "cyan"))
    print("\n  [R] Rest  - heal 40% of your max HP")
    print("  [P] Pray  - a coin flip: +3 max HP and a full heal, or 6 damage")
    choice = read_choice("  Choice: ", ("R", "P"))
    if choice == "R":
        healed = hero.heal(max(1, hero.max_hp * 2 // 5))
        msg = (f"The shrine restores {healed} HP.", "cyan")
    elif rng.random() < 0.5:
        hero.max_hp += 3
        hero.hp = hero.max_hp
        msg = ("The gods grant +3 max HP!", "magenta")
    else:
        hero.hp -= 6
        msg = ("The prayer backfires. 6 damage.", "red")
        if hero.hp <= 0:
            press_enter()
            return False, msg
    press_enter()
    return True, msg


def room_trap(hero: Hero, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    clear_screen()
    if rng.random() < hero.pc.dodge:
        print(paint("\n  Click! A dart trap fires, but you dodge it.", "green"))
        press_enter()
        return True, ("You dodged a dart trap.", "green")
    dmg = max(1, 5 + hero.floor * 2 - hero.armor)
    hero.hp -= dmg
    print(paint(f"\n  Click! Darts hiss from the walls. You take {dmg} damage.", "red"))
    press_enter()
    if hero.hp <= 0:
        return False, ("", "red")
    return True, (f"A dart trap hit you for {dmg}.", "red")


def room_oracle(hero: Hero, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    clear_screen()
    secret = rng.randint(1, 20)
    print(paint("\n".join(ORACLE_ART), "magenta"))
    print("\n  A hooded oracle waits in the dark, thinking of a number from 1 to 20.")
    print("  Guess it within four tries: win 40 gold and a potion.\n")
    for left in range(4, 0, -1):
        guess = read_int(f"  Guess ({left} left): ", 1, 20)
        if guess == secret:
            hero.gold += 40
            hero.potions += 1
            print(paint("  The oracle nods. 'Well guessed.' +40 gold, +1 potion.", "magenta"))
            press_enter()
            return True, ("The oracle rewarded your guess.", "magenta")
        print("  Higher." if guess < secret else "  Lower.")
    print(f"  The oracle fades. It was {secret}.")
    press_enter()
    return True, ("The oracle vanished, unsatisfied.", "dim")


def enter_room(hero: Hero, door: int, rng: random.Random) -> Tuple[bool, Tuple[str, str]]:
    bias = {1: 5, 2: 0, 3: -5}[door]
    roll = min(99, max(0, rng.randint(0, 99) + bias))
    if roll < 40:
        return room_monster(hero, rng)
    clear_screen()
    if roll < 58:
        return room_treasure(hero, rng)
    if roll < 70:
        return room_shrine(hero, rng)
    if roll < 80:
        return room_oracle(hero, rng)
    return room_trap(hero, rng)


def shop(hero: Hero) -> None:
    while True:
        clear_screen()
        draw_hud(hero)
        print(paint("  +-------------------------------------------+", "magenta"))
        print(paint("  |          WANDERING QUARTERMASTER          |", "magenta"))
        print(paint("  |  Coin buys steel; steel buys another day. |", "magenta"))
        print(paint("  +-------------------------------------------+", "magenta"))
        print()
        for index, (name, desc, price) in enumerate(SHOP_ITEMS, 1):
            print(f"  [{index}] {name:<18} {desc:<16} {price} gold")
        print("  [L] Leave the shop")
        print(f"\n  You have {hero.gold} gold.\n")
        choice = read_choice("  Buy: ", ("1", "2", "3", "4", "L"))
        if choice == "L":
            return
        index = int(choice) - 1
        name, _, price = SHOP_ITEMS[index]
        if hero.gold < price:
            print(paint("  Not enough gold.", "red"))
            press_enter()
            continue
        hero.gold -= price
        if index == 0:
            hero.potions += 1
        elif index == 1:
            hero.attack += 2
        elif index == 2:
            hero.armor += 1
        else:
            hero.max_hp += 8
            hero.hp += 8
        print(paint(f"  Bought {name}.", "green"))
        press_enter()


def run_dungeon(hero: Hero, rng: random.Random) -> Optional[bool]:
    """Play one run. Returns True if cleared, False if the hero fell, None if abandoned."""
    message: Tuple[str, str] = ("You step into the cold stone corridor.", "dim")
    while True:
        if hero.floor == MAX_FLOOR:
            clear_screen()
            draw_hud(hero)
            print(paint("  The Bone Tyrant rises from the final chamber!", "red"))
            press_enter()
            return fight(hero, make_boss(), rng)

        clear_screen()
        draw_hud(hero)
        draw_doors()
        print()
        print("  " + paint("Log: ", "dim") + paint(message[0], message[1]))
        print()
        print("  Choose a door [1-3]    [P] Potion    [S] Stats    [Q] Abandon")
        cmd = read_choice("  Action: ", ("1", "2", "3", "P", "S", "Q"))

        if cmd == "Q":
            if confirm("  Abandon this run? (y/N): "):
                return None
            continue
        if cmd == "S":
            show_stats(hero)
            continue
        if cmd == "P":
            ok, text = use_potion(hero)
            message = (text, "green" if ok else "yellow")
            continue

        alive, message = enter_room(hero, int(cmd), rng)
        if not alive:
            return False
        hero.floor += 1
        if hero.floor % 2 == 0 and hero.floor <= MAX_FLOOR:
            shop(hero)


# ---------------------------------------------------------------------------
# High scores
# ---------------------------------------------------------------------------

def _score_value(entry: dict) -> int:
    try:
        return int(entry.get("score", 0))
    except (TypeError, ValueError):
        return 0


def load_scores() -> list:
    try:
        data = json.loads(SCORE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    return [entry for entry in data if isinstance(entry, dict)]


def record_score(entry: dict) -> bool:
    scores = load_scores()
    scores.append(entry)
    scores.sort(key=_score_value, reverse=True)
    scores = scores[:SCORE_LIMIT]
    try:
        SCORE_PATH.write_text(json.dumps(scores, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def show_high_scores() -> None:
    clear_screen()
    banner(["HIGH SCORES"], "yellow")
    scores = load_scores()
    if not scores:
        print("  No scores yet. Enter the dungeon!")
    for rank, entry in enumerate(scores, 1):
        name = str(entry.get("name", "?"))[:16]
        score = str(entry.get("score", 0))
        result = str(entry.get("result", "?"))
        pc_name = str(entry.get("class", "?"))
        floor = str(entry.get("floor", "?"))
        date = str(entry.get("date", ""))
        print(f"  {rank:>2}. {name:<16} {score:>6}  {result:<8} {pc_name:<8} floor {floor}  {date}")
    print()
    press_enter()


# ---------------------------------------------------------------------------
# Menus and run flow
# ---------------------------------------------------------------------------

def ask_name() -> str:
    raw = input("  Name for the high score board (Enter to skip): ")
    cleaned = "".join(ch for ch in raw.strip() if ch.isprintable())[:16]
    return cleaned or "Adventurer"


def choose_class() -> Optional[PlayerClass]:
    clear_screen()
    banner(["CHOOSE YOUR CLASS"], "cyan")
    for index, pc in enumerate(CLASSES, 1):
        print(f"  [{index}] {pc.name:<8} HP {pc.max_hp:<3} {pc.blurb}")
    print("  [B] Back\n")
    choice = read_choice("  Class: ", ("1", "2", "3", "B"))
    if choice == "B":
        return None
    return CLASSES[int(choice) - 1]


def finish_run(hero: Hero, cleared: bool) -> None:
    clear_screen()
    if cleared:
        banner(["DUNGEON CONQUERED"], "green")
    else:
        banner(["YOU FELL"], "red")
    score = compute_score(hero, cleared)
    print(f"  Class: {hero.pc.name}   Floor reached: {hero.floor}/{MAX_FLOOR}")
    print(f"  Gold: {hero.gold}   Enemies slain: {hero.kills}   Potions left: {hero.potions}")
    print(paint(f"  SCORE: {score}", "yellow"))
    print()
    name = ask_name()
    saved = record_score({
        "name": name,
        "score": score,
        "result": "CLEARED" if cleared else "FELL",
        "class": hero.pc.name,
        "floor": hero.floor,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    if not saved:
        print(paint("  (Could not write the high score file. Your score was not saved.)", "red"))
    press_enter()


def play_once(rng: random.Random) -> None:
    pc = choose_class()
    if pc is None:
        return
    hero = new_hero(pc)
    result = run_dungeon(hero, rng)
    if result is None:
        print("\n  You abandon the run. No score is recorded.")
        press_enter()
        return
    finish_run(hero, result)


def main_menu(rng: random.Random) -> None:
    while True:
        clear_screen()
        banner(["N U M B E R   D U N G E O N"], "cyan")
        print(paint("  Open doors. Count your luck. Survive eight floors.", "dim"))
        scores = load_scores()
        if scores:
            print(paint(f"  Best score so far: {_score_value(scores[0])}", "yellow"))
        print()
        print("  [1] Enter the Dungeon   [2] How to Play   [3] High Scores   [4] Quit")
        choice = read_choice("\n  Select: ", ("1", "2", "3", "4"))
        if choice == "1":
            play_once(rng)
        elif choice == "2":
            show_how_to_play()
        elif choice == "3":
            show_high_scores()
        else:
            return


def parse_args(argv: Optional[List[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Number Dungeon v3, a terminal roguelike.")
    parser.add_argument("--seed", type=int, default=None,
                        help="fixed random seed, for repeatable runs")
    parser.add_argument("--no-color", action="store_true",
                        help="turn off coloured output")
    parser.add_argument("--version", action="version", version=f"Number Dungeon {VERSION}")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    global USE_COLOR
    if sys.version_info < MIN_PYTHON:
        required = ".".join(str(part) for part in MIN_PYTHON)
        print(f"Number Dungeon needs Python {required} or newer.")
        return 1
    args = parse_args(argv)
    USE_COLOR = enable_color(args.no_color)
    rng = random.Random(args.seed)
    try:
        main_menu(rng)
    except (KeyboardInterrupt, EOFError):
        print("\n\nFarewell, adventurer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
