import argparse
import zipfile
from pathlib import Path

BEACON_SOURCE = "assets/minecraft/textures/entity/beacon_beam.png"
BEACON_TARGET = "assets/christmas_leaves/textures/entity/beacon_beam.png"
CHEST_BOAT_WOODS = (
    "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry"
)
CHEST_RAFT_SOURCE = "assets/minecraft/textures/entity/chest_boat/bamboo.png"
CHEST_RAFT_TARGET = "assets/christmas_leaves/textures/entity/chest_boat/bamboo.png"


def read_png(source, path, expected_dimensions):
    if path not in source.namelist():
        raise SystemExit(f"Required entity texture is missing: {path}")
    texture = source.read(path)
    if len(texture) < 24 or texture[:8] != bytes.fromhex("89504e470d0a1a0a") or texture[12:16] != b"IHDR":
        raise SystemExit(f"Entity texture is not a valid PNG: {path}")
    dimensions = (int.from_bytes(texture[16:20], "big"), int.from_bytes(texture[20:24], "big"))
    if dimensions != expected_dimensions:
        raise SystemExit(f"Expected {expected_dimensions} PNG for {path}, found {dimensions}")
    return texture


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    with zipfile.ZipFile(args.pack) as source:
        beacon = read_png(source, BEACON_SOURCE, (16, 16))
        chest_boat_textures = {
            wood: read_png(
                source,
                f"assets/minecraft/textures/entity/chest_boat/{wood}.png",
                (128, 128),
            )
            for wood in CHEST_BOAT_WOODS
        }
        bamboo_raft = read_png(source, CHEST_RAFT_SOURCE, (128, 128))
        actual_boat_textures = {
            name.rsplit("/", 1)[-1][:-4]
            for name in source.namelist()
            if name.startswith("assets/minecraft/textures/entity/chest_boat/") and name.endswith(".png")
        }
        expected_textures = set(CHEST_BOAT_WOODS) | {"bamboo"}
        if actual_boat_textures != expected_textures:
            raise SystemExit(
                "Unexpected chest-boat texture set; "
                f"missing={sorted(expected_textures - actual_boat_textures)}, "
                f"unexpected={sorted(actual_boat_textures - expected_textures)}"
            )

    beacon_target = args.output / BEACON_TARGET
    beacon_target.parent.mkdir(parents=True, exist_ok=True)
    beacon_target.write_bytes(beacon)

    texture_targets = {
        **chest_boat_textures,
        "bamboo": bamboo_raft,
    }
    for wood, texture in texture_targets.items():
        target = args.output / "assets/christmas_leaves/textures/entity/chest_boat" / f"{wood}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(texture)

    print(
        f"Copied the beacon beam and {len(texture_targets)} chest-boat/raft entity textures "
        "byte-for-byte from the committed resource pack"
    )


if __name__ == "__main__":
    main()
