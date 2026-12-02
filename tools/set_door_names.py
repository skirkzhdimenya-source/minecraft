import json
from pathlib import Path

LANGUAGE_FILE = Path(
    "src/generated/resources/assets/christmas_leaves/lang/ru_ru.json"
)
DOOR_NAMES = {
    "oak_door": "Рождественская дубовая дверь",
    "spruce_door": "Рождественская еловая дверь",
    "birch_door": "Рождественская берёзовая дверь",
    "jungle_door": "Рождественская дверь из тропического дерева",
    "acacia_door": "Рождественская акациевая дверь",
    "dark_oak_door": "Рождественская дверь из тёмного дуба",
    "mangrove_door": "Рождественская мангровая дверь",
    "cherry_door": "Рождественская вишнёвая дверь",
    "bamboo_door": "Рождественская бамбуковая дверь",
    "iron_door": "Рождественская железная дверь",
}


def main():
    if not LANGUAGE_FILE.is_file():
        raise SystemExit(f"Generated Russian language file is missing: {LANGUAGE_FILE}")

    translations = json.loads(LANGUAGE_FILE.read_text(encoding="utf-8"))
    for door_id, display_name in DOOR_NAMES.items():
        key = f"block.christmas_leaves.christmas_{door_id}"
        if key not in translations:
            raise SystemExit(f"Generated door translation key is missing: {key}")
        translations[key] = display_name

    LANGUAGE_FILE.write_text(
        json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Set Russian display names for {len(DOOR_NAMES)} Christmas doors")


if __name__ == "__main__":
    main()
