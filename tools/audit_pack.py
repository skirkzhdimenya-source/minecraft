import argparse
import json
import re
import zipfile
from pathlib import Path, PurePosixPath


def read_json(archive, path):
    try:
        return json.loads(archive.read(path))
    except (KeyError, json.JSONDecodeError):
        return {}


def translated_ids(archive, prefix):
    data = read_json(archive, "assets/minecraft/lang/en_us.json")
    return sorted(key[len(prefix):] for key in data if key.startswith(prefix))


def registered_ids(source, array_name):
    match = re.search(
        rf"public static final String\[\] {re.escape(array_name)}\s*=\s*\{{(.*?)\}};",
        source,
        re.S,
    )
    if not match:
        return set()
    return set(re.findall(r'"([a-z0-9_]+)"', match.group(1)))


def json_file_ids(names, folder):
    prefix = f"assets/minecraft/{folder}/"
    return sorted(
        PurePosixPath(name).stem
        for name in names
        if name.startswith(prefix)
        and name.endswith(".json")
        and "/" not in name[len(prefix):]
    )


def texture_file_ids(names, folder):
    prefix = f"assets/minecraft/{folder}/"
    return sorted(
        PurePosixPath(name).stem
        for name in names
        if name.startswith(prefix)
        and name.endswith(".png")
        and "/" not in name[len(prefix):]
    )


def special_texture_groups(names):
    groups = {
        "Chest block-entity textures": "assets/minecraft/textures/entity/chest/",
        "Shulker block-entity textures": "assets/minecraft/textures/entity/shulker/",
        "Chest-boat entity textures": "assets/minecraft/textures/entity/chest_boat/",
    }
    result = {}
    for label, prefix in groups.items():
        result[label] = sorted(
            name[len(prefix):]
            for name in names
            if name.startswith(prefix) and name.endswith(".png")
        )
    for label, path in {
        "Beacon beam texture": "assets/minecraft/textures/entity/beacon_beam.png",
        "Worn elytra texture": "assets/minecraft/textures/entity/elytra.png",
    }.items():
        result[label] = [path.rsplit("/", 1)[-1]] if path in names else []
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True)
    parser.add_argument("--mod-blocks", required=True)
    parser.add_argument("--mod-items", required=True)
    args = parser.parse_args()

    with zipfile.ZipFile(args.pack) as archive:
        names = archive.namelist()
        block_source = Path(args.mod_blocks).read_text(encoding="utf-8")
        item_source = Path(args.mod_items).read_text(encoding="utf-8")
        block_ids = set().union(*(
            registered_ids(block_source, array)
            for array in ("LEAVES", "SAPLINGS", "DOORS", "CHESTS", "SHULKER_BOXES", "FLOWERS", "OTHER_BLOCKS")
        ))
        item_ids = registered_ids(item_source, "CLONED_ITEMS")
        block_translations = translated_ids(archive, "block.minecraft.")
        item_definitions = json_file_ids(names, "items")
        item_models = json_file_ids(names, "models/item")
        item_textures = texture_file_ids(names, "textures/item")
        special = special_texture_groups(names)

    translated_block_missing = sorted(set(block_translations) - block_ids)
    explicit_item_missing = sorted(set(item_definitions) - item_ids - block_ids)
    model_item_missing = sorted(set(item_models) - item_ids - block_ids - {
        "template_shulker_box", "grass"
    })
    texture_item_unmatched = sorted(set(item_textures) - item_ids - block_ids - {
        "elytra_broken", "flower_pot", "pink_petals", "wildflowers", "sugar_cane",
        "snowman", "string_lights", "string_lights_e"
    })

    lines = [
        "# Resource-pack coverage audit",
        "",
        f"Pack: {Path(args.pack).name}",
        "",
        "## Current registration totals",
        "",
        f"- Registered block IDs: {len(block_ids)}",
        f"- Registered standalone item IDs: {len(item_ids)}",
        "",
        "## Explicit identifiers declared by the resource pack",
        "",
        f"- Item-definition files: {len(item_definitions)} — {', '.join(item_definitions)}",
        f"- Item model files: {len(item_models)} — {', '.join(item_models)}",
        "",
        "## Translated block identifiers not present in the mod block list",
        "",
    ]
    lines.extend(f"- {item}" for item in translated_block_missing)
    if not translated_block_missing:
        lines.append("- None")
    lines += [
        "",
        "## Explicit item-definition identifiers not represented by a mod item or block item",
        "",
    ]
    lines.extend(f"- {item}" for item in explicit_item_missing)
    if not explicit_item_missing:
        lines.append("- None")
    lines += [
        "",
        "## Item model identifiers not represented by a mod item or block item",
        "",
    ]
    lines.extend(f"- {item}" for item in model_item_missing)
    if not model_item_missing:
        lines.append("- None")
    lines += [
        "",
        "## Item texture filenames not matched to registered IDs or known variants",
        "",
    ]
    lines.extend(f"- {item}" for item in texture_item_unmatched)
    if not texture_item_unmatched:
        lines.append("- None")
    lines += ["", "## Special-renderer texture groups", ""]
    for label, files in special.items():
        lines.append(f"### {label} ({len(files)})")
        lines.append("")
        lines.extend(f"- {name}" for name in files)
        if not files:
            lines.append("- None")
        lines.append("")
    lines += [
        "## Interpretation",
        "",
        "This report is a candidate audit, not proof that every listed texture maps to a distinct registry object. It identifies explicit resource-pack declarations and texture groups that need manual mapping. Special-renderer groups must not be considered complete merely because their PNG files were copied into the mod namespace.",
        "",
    ]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
