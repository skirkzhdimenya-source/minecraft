import json
from pathlib import Path

LANGUAGE_FILE = Path(
    "src/generated/resources/assets/christmas_leaves/lang/ru_ru.json"
)
SAPLING_NAMES = {
    "oak_sapling": "Саженец рождественского дуба",
    "spruce_sapling": "Саженец рождественской ели",
    "birch_sapling": "Саженец рождественской берёзы",
    "jungle_sapling": "Саженец рождественского тропического дерева",
    "acacia_sapling": "Саженец рождественской акации",
    "dark_oak_sapling": "Саженец рождественского тёмного дуба",
    "cherry_sapling": "Саженец рождественской вишни",
    "pale_oak_sapling": "Саженец рождественского бледного дуба",
}


def main():
    if not LANGUAGE_FILE.is_file():
        raise SystemExit(f"Generated Russian language file is missing: {LANGUAGE_FILE}")

    translations = json.loads(LANGUAGE_FILE.read_text(encoding="utf-8"))
    for sapling_id, display_name in SAPLING_NAMES.items():
        key = f"block.christmas_leaves.christmas_{sapling_id}"
        if key not in translations:
            raise SystemExit(f"Generated sapling translation key is missing: {key}")
        translations[key] = display_name

    LANGUAGE_FILE.write_text(
        json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Set Russian display names for {len(SAPLING_NAMES)} Christmas saplings")


if __name__ == "__main__":
    main()
