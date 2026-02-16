from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

MANIFEST_PATH = PROJECT_ROOT / "kata_manifest.json"
PROGRESS_PATH = PROJECT_ROOT / "progress.json"
PRACTICE_LOG_PATH = PROJECT_ROOT / "practice_log.md"

BELT_DIRS = {
    "white": "01_white_belt",
    "yellow": "02_yellow_belt",
    "green": "03_green_belt",
    "blue": "04_blue_belt",
    "purple": "05_purple_belt",
    "brown": "06_brown_belt",
    "red": "07_red_belt",
    "black": "08_black_belt",
    "gold": "09_gold_belt",
}

SOLUTIONS_DIR = PROJECT_ROOT / "solutions"
RETRO_TEMP_DIR = PROJECT_ROOT / "retro_temp"

TEMPLATES_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"
