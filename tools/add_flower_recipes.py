import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
FLOWERS = (
    "allium",
    "azure_bluet",
    "blue_orchid",
    "cornflower",
    "dandelion",
    "lily_of_the_valley",
    "oxeye_daisy",
    "poppy",
    "orange_tulip",
    "pink_tulip",
    "red_tulip",
    "white_tulip",
)


def recipe_for(flower_id):
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "ingredients": [
            "minecraft:snowball",
            f"minecraft:{flower_id}",
        ],
        "result": {
            "id": f"{MOD_ID}:christmas_{flower_id}",
            "count": 1,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()

    recipe_dir = args.data / MOD_ID / "recipe"
    recipe_dir.mkdir(parents=True, exist_ok=True)

    for flower_id in FLOWERS:
        path = recipe_dir / f"christmas_{flower_id}.json"
        path.write_text(
            json.dumps(recipe_for(flower_id), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(f"Generated {len(FLOWERS)} shapeless Christmas flower recipes")


if __name__ == "__main__":
    main()
