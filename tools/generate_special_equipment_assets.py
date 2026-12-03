import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
SOURCE_TEXTURE = "assets/minecraft/textures/entity/elytra.png"
TARGET_TEXTURE = "assets/christmas_leaves/textures/entity/equipment/wings/christmas_elytra.png"
TARGET_ASSET = "assets/christmas_leaves/equipment/christmas_elytra.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    with zipfile.ZipFile(args.pack) as source:
        if SOURCE_TEXTURE not in source.namelist():
            raise SystemExit(f"Required worn elytra texture is missing: {SOURCE_TEXTURE}")
        texture = source.read(SOURCE_TEXTURE)

    if len(texture) < 24 or texture[:8] != bytes.fromhex("89504e470d0a1a0a") or texture[12:16] != b"IHDR":
        raise SystemExit("The source worn elytra texture is not a valid PNG")
    dimensions = (int.from_bytes(texture[16:20], "big"), int.from_bytes(texture[20:24], "big"))
    if dimensions != (64, 32):
        raise SystemExit(f"Expected a 64x32 worn elytra texture, found {dimensions}")

    texture_path = args.output / TARGET_TEXTURE
    texture_path.parent.mkdir(parents=True, exist_ok=True)
    texture_path.write_bytes(texture)

    asset_path = args.output / TARGET_ASSET
    asset_path.parent.mkdir(parents=True, exist_ok=True)
    asset = {
        "layers": {
            "wings": [{
                "texture": f"{MOD_ID}:christmas_elytra",
                "use_player_texture": False,
            }]
        }
    }
    asset_path.write_text(json.dumps(asset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated custom elytra equipment asset and copied {SOURCE_TEXTURE} byte-for-byte")


if __name__ == "__main__":
    main()
