# Number Dungeon

A small terminal dungeon crawler, in three versions:

| Version | File | Runs on | Notes |
| --- | --- | --- | --- |
| v1 | `dungeon-v1.bat` | Windows (cmd, PowerShell) | Original, simplest. Five floors. |
| v2 | `dungeon-v2.bat` | Windows (cmd, PowerShell) | Colours, shop, stats, risky crits, saved scores. |
| v3 | `dungeon-v3.py` | **Anywhere** Python 3.10+ runs | Classes, a boss, an oracle riddle, high-score board. Recommended. |

## Download (no Python needed)

Go to the **Releases** page on GitHub. Each release is created automatically when a change to `dungeon-v1.bat`, `dungeon-v2.bat`, or `dungeon-v3.py` lands on `main`. Every release contains all three versions:

- `dungeon-v1.bat` and `dungeon-v2.bat` (Windows)
- `dungeon-v3.py` (any system with Python 3.10+)
- v3 executables for your system, listed below

| System | File |
| --- | --- |
| Windows | `number-dungeon-windows.exe` |
| macOS (Apple Silicon, M1 and later) | `number-dungeon-macos-arm` |
| macOS (Intel) | `number-dungeon-macos-intel` |
| Linux | `number-dungeon-linux` |

Run it by double-clicking (Windows) or from a terminal:

```
./number-dungeon-linux            (Linux)
chmod +x number-dungeon-macos-arm && ./number-dungeon-macos-arm    (macOS)
```

Windows and macOS may warn that the file is from an unidentified developer. That's expected for unsigned open-source builds. On Windows, choose *More info* then *Run anyway*. On macOS, right-click the file, choose *Open*, then confirm.

## Playing v3 from source (needs Python)

v3 needs only Python 3.10 or newer, with no extra packages. It works in:

- **Windows:** cmd.exe, PowerShell, and Windows Terminal
- **macOS:** Terminal, iTerm2, and any other shell
- **Linux:** any terminal emulator and shell

Check that Python is installed:

```
python --version        (Windows)
python3 --version       (macOS / Linux)
```

Then start the game from the folder that contains the file:

| Where you are | Command |
| --- | --- |
| Windows cmd or PowerShell | `python dungeon-v3.py` (or `py dungeon-v3.py`) |
| macOS or Linux shell | `python3 dungeon-v3.py` |

Options:

- `--seed 42` gives the same dungeon every time, useful for sharing a challenge.
- `--no-color` turns off colours. Colours are also off automatically when output is piped, and when the `NO_COLOR` environment variable is set.
- `--version` prints the version.

### Controls

Everything is typed at a prompt, then Enter. Keys are case-insensitive.

- Doors: `1`, `2`, `3`. Each door opens one room.
- `P` drinks a potion, `S` shows your stats, `Q` abandons the run.
- In combat: `A` strike, `R` power strike (big hit, can miss), `G` guard, `P` potion.

Rooms can hold monsters, treasure, shrines (rest or pray), oracles (guess a number from 1 to 20), or traps. Every even floor opens the Quartermaster's shop. Floor 8 holds the Bone Tyrant.

High scores are saved to `~/.number_dungeon_scores.json` (your home folder).

## Playing v1 and v2 (Windows)

Double-click the `.bat` file, or run it from cmd or PowerShell:

```
dungeon-v2.bat
```

These scores are saved to `dungeon_scores.txt` next to the batch file. If the folder is read-only (for example inside `Program Files`), move the game to a normal folder first.

## Running the tests

```
python -m unittest discover -s tests -v
```

The GitHub Actions workflow in `.github/workflows/tests.yml` runs these tests on Windows, macOS, and Linux for every push.

## Project layout

```
.
├── dungeon-v1.bat        Batch version 1 (Windows)
├── dungeon-v2.bat        Batch version 2 (Windows)
├── dungeon-v3.py         Cross-platform version 3 (Python)
├── tests/
│   └── test_dungeon.py   Unit and smoke tests for v3
├── .github/workflows/
│   ├── tests.yml         CI across Windows, macOS, and Linux
│   └── release.yml       Automatic release on changes to the game files: builds all v3 executables and publishes v1, v2, v3 together
├── LICENSE
└── README.md
```

## Changelog

### v3.0.0
- New cross-platform version written in Python, using only the standard library.
- Three classes (Knight, Rogue, Cleric) with different strengths.
- Enemy tiers, a final boss, and an oracle riddle room.
- Persistent high-score board.
- Input is line-based, so the game works in any terminal, including ones that don't support raw key presses.

### v2.0.1 (batch)
- Fixed stray exclamation marks that mangled messages (delayed expansion treated the text between them as variable names).
- Fixed an unescaped pipe in the victory banner that tried to run a non-existent command.
- Fixed the combat art and the messages shown during combat.

### v1.0.1 (batch)
- Fixed mangled messages caused by stray exclamation marks.
- Unknown combat keys now ask again instead of silently attacking.
- Spaces in typed input are ignored, so `1 ` works.

## License

MIT. See [LICENSE](LICENSE).
