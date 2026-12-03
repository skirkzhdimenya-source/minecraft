import argparse
import zipfile
from pathlib import Path

SOURCE_TEXTURE = "assets/minecraft/textures/entity/beacon_beam.png"
TARGET_TEXTURE = "assets/christmas_leaves/textures/entity/beacon_beam.png"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    with zipfile.ZipFile(args.pack) as source:
        if SOURCE_TEXTURE not in source.namelist():
            raise SystemExit(f"Required beacon beam texture is missing: {SOURCE_TEXTURE}")
        texture = source.read(SOURCE_TEXTURE)

    if len(texture) < 24 or texture[:8] != bytes.fromhex("89504e470d0a1a0a") or texture[12:16] != b"IHDR":
        raise SystemExit("The source beacon beam texture is not a valid PNG")
    dimensions = (int.from_bytes(texture[16:20], "big"), int.from_bytes(texture[20:24], "big"))
    if dimensions != (16, 16):
        raise SystemExit(f"Expected a 16x16 beacon beam texture, found {dimensions}")

    target = args.output / TARGET_TEXTURE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(texture)
    print(f"Copied {SOURCE_TEXTURE} byte-for-byte to {TARGET_TEXTURE}")


if __name__ == "__main__":
    main()
