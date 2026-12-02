import json
from pathlib import Path

LANGUAGE_FILE = Path(
    "src/generated/resources/assets/christmas_leaves/lang/ru_ru.json"
)
FLOWER_NAMES = {
    "allium": "Рождественский лук-батун",
    "azure_bluet": "Рождественская хаустония серая",
    "blue_orchid": "Рождественская синяя орхидея",
    "cornflower": "Рождественский синий василёк",
    "dandelion": "Рождественский одуванчик",
    "lily_of_the_valley": "Рождественский ландыш",
    "oxeye_daisy": "Рождественская ромашка",
    "poppy": "Рождественский мак",
    "orange_tulip": "Рождественский оранжевый тюльпан",
    "pink_tulip": "Рождественский розовый тюльпан",
    "red_tulip": "Рождественский красный тюльпан",
    "white_tulip": "Рождественский белый тюльпан",
}


def main():
    if not LANGUAGE_FILE.is_file():
        raise SystemExit(f"Generated Russian language file is missing: {LANGUAGE_FILE}")

    translations = json.loads(LANGUAGE_FILE.read_text(encoding="utf-8"))
    for flower_id, display_name in FLOWER_NAMES.items():
        key = f"block.christmas_leaves.christmas_{flower_id}"
        if key not in translations:
            raise SystemExit(f"Generated flower translation key is missing: {key}")
        translations[key] = display_name

    LANGUAGE_FILE.write_text(
        json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Set Russian display names for {len(FLOWER_NAMES)} Christmas flowers")


if __name__ == "__main__":
    main()
