# Resource generators

The source pack is committed in the repository and used directly by GitHub Actions:
- Project ID: 353232
- File ID: 9505866
- File: `assets-source/packs/ChristmasPack_26.3_v3.3.zip`

`cleanup_actions_artifacts.py` removes stored Actions artifacts from this repository at the start of a main-branch production build. It only deletes GitHub Actions artifact records; it does not touch committed files, Git LFS objects, GitHub Packages or the separate Actions cache.

The ordinary generator is stored compressed as `generate_pack_resources.py.gz`. The build workflow expands it, then generates the standard block/item resources. `generate_piston_head_assets.py` adds the dedicated transient Christmas sticky-piston head blockstate and its sticky/short models, copying `piston_top_sticky.png` byte-for-byte from the committed pack.

After ordinary resources are generated, `add_chest_mining_tags.py` merges the Christmas normal/trapped chests into Minecraft's axe mining tag and the Christmas ender chest into its pickaxe mining tag. It edits the generated tag files in place, preserving their vanilla entries and avoiding duplicate resource paths.
- `add_dyeable_item_tags.py` appends all 17 Christmas stockings to the generated vanilla `minecraft:bundles` tag and all 17 Christmas gifts to `minecraft:shulker_boxes`. It edits the resource-pack-generated files in place, keeping all vanilla entries and setting `replace: false`.

- `add_flower_recipes.py` creates forward recipes that combine one snowball with the matching vanilla flower, plus reverse 1:1 recipes from Christmas flowers back to their vanilla versions.
- `normalize_cocoa_loot.py` redirects cocoa plant drops to the one canonical `christmas_cocoa_beans` item.
- `add_transmute_recipes.py` creates visible shapeless conversions for every untested copy with a unique standalone item: 39 block items and 33 other items (144 recipes). It also adds a separate 3×3 recipe converting nine Christmas slime balls into one Christmas slime block. It adds a snowball to the forward recipe for cocoa beans, sugar cane, slime blocks, pink petals, peonies, lilacs, rose bushes, sunflowers and wildflowers because those vanilla items already have single-input crafting recipes. Reverse conversions remain 1:1.
- `generate_garland_assets.py` converts the committed `assets-source/blockbench/oeoqf.bbmodel` project into the ordinary Christmas garland model and `assets-source/blockbench/stypenka.bbmodel` into conditional stair-side models. It extracts both projects' base and LabPBR PNGs byte-for-byte, marks model elements named `light` with `light_emission: 15`, and generates four horizontal player-facing orientations. The same garland block selects the stair-side geometry only when attached to a bottom-half straight stair; the mirrored model keeps the cable running downhill from the high side to the low side on either side of the stair. The separate outer-corner overlay is emitted independently of the selected main model. Its height and owning block are selected from the exact start/end geometry of both perpendicular garland models, including the lower stypenka2 endpoint; one connector is emitted per physical join. At runtime, each neighbor endpoint profile is recalculated from current support, facing and mode inputs rather than using cached derived flags; the placed block itself is also recalculated in `setPlacedBy()` after insertion into the world. When any neighbor's derived state changes, the refresh scans its full 3×3×3 inverse-dependency neighborhood (including diagonal pairs) and continues propagating through changed garlands instead of stopping after one support ring. Manual model cycling also recalculates the changed block and propagates endpoint updates. The block/item registry IDs do not change.
- `set_christmas_names.py` replaces fallback names in both `en_us` and `ru_ru` with reviewed, natural display names for all 91 block copies and 34 registered item IDs, and adds the separate wall-garland name. It runs after ordinary, chest, shulker and garland resources are generated.
- `TransmuteRecipeMixin` keeps dyed Christmas shulker gifts and bundle stockings as their matching Christmas color variants instead of returning vanilla items; stack components and contents are preserved.
- `src/main/resources/data/minecraft/tags/item/bundles.json` adds all 17 Christmas stockings to `minecraft:bundles`, and `shulker_boxes.json` adds all 17 Christmas gifts to `minecraft:shulker_boxes`. Both use `replace: false` to extend, not overwrite, vanilla membership so the native 26.3 dyeing recipes accept the modded items.

The standalone garland uses `assets-source/blockbench/oeoqf.bbmodel` as its sole main geometry source. The dual-mount geometry is independently sourced from `assets-source/blockbench/stikblockov.bbmodel`, preserves all 115 source cubes including 56 Y-axis quarter-turn element rotations, reuses both original garland textures byte-for-byte, and is selected only when the same block stores two perpendicular mount directions. The generator derives 8-pixel and 13-pixel lowered variants from that model, Outer-corner connectors are independent multipart overlays for automatic and manual stypenka/stypenka2 variants and dual-mount mode. Dual-mount states calculate a second pair of corner flags from the second mount's own support and render those overlays rotated to the secondary facing, reusing the existing pair_up and pair_reversed state properties only while mode=9 so no additional blockstate combinations are introduced. Each corner is assigned to exactly one owning block after comparing the relevant model endpoints; for dual mounts, both perpendicular supports are checked independently, with a separate rotated overlay pair for the second arm; endpoint-specific offsets include 0, 8, 13 and 15.75 pixels. No new model source, texture or registry ID is introduced. The 8-pixel variant is selected for bottom slabs and the low face of bottom stairs; the 13-pixel variant is selected for closed bottom trapdoors. The same block exposes `snow_layers` from 0 to 8, overlays the corresponding vanilla snow model, consumes the vanilla Snow item to add layers, and accepts shovel-tagged items to remove them. Mirrored `stypenka` and `stypenka2` variants remain separate.
To generate the garland assets locally:

```bash
python3 tools/generate_garland_assets.py --model assets-source/blockbench/oeoqf.bbmodel --output src/generated/resources
```

Dedicated block-entity generators add the special resources that cannot be handled by the ordinary block/item path:
- `generate_shulker_assets.py` — shulker textures, special item models, blockstates, loot tables, tags, atlas sprites and translations.
- `generate_chest_assets.py` — chest textures, special item models, blockstates, loot tables, chest atlas sprites and translations.
- `generate_special_equipment_assets.py` — copies the resource pack's worn elytra texture and writes the Minecraft 26.3 equipment asset used by the Christmas glider item.
- `generate_menu_assets.py` — copies the six main-menu panorama faces, edition badge, screen backgrounds/dividers, widget sprites and the complete 47-file HUD + 7-file social-interaction GUI set, preserving `.mcmeta` nine-slice rules. It also copies three new painting textures, creates their data-driven variants and merges them into the vanilla placeable-painting tag, and copies 54 holiday splash texts for the client mixin to append to vanilla splashes.
- `generate_special_entity_assets.py` — copies the beacon beam, eight custom chest-boat entity textures and the bamboo chest-raft texture byte-for-byte from the committed pack. Boat model layers and dedicated entity types are registered in the client/common Java initializers.
- `generate_special_block_item_aliases.py` — fixes special item definitions for the bookshelf, frozen lily pad and leaf-litter icon, plus the shared cocoa and flower-pot aliases.

The CI workflow runs the corresponding validators after generation:
- `validate_shulker_assets.py`
- `validate_chest_assets.py`

To run the special chest generator locally:

```bash
python3 tools/generate_chest_assets.py --pack assets-source/packs/ChristmasPack_26.3_v3.3.zip --output src/generated/resources
python3 tools/validate_chest_assets.py --assets src/generated/resources/assets
```

The recipe and localization generators run after the ordinary resources, block-entity assets and aliases are generated:

```bash
python3 tools/normalize_cocoa_loot.py --data src/generated/resources/data
python3 tools/add_flower_recipes.py --data src/generated/resources/data
python3 tools/add_transmute_recipes.py --data src/generated/resources/data
python3 tools/set_christmas_names.py
```

- The garland generator converts `assets-source/blockbench/2vodnoi.bbmodel` into a crossed two-strand stypenka2 model. The two embedded textures are checked byte-for-byte against stypenka2; its 64 `[180, 0, 180]` Euler rotations are emitted as equivalent 180° Y element rotations without changing geometry or UVs. Automatic mode 2vodnoi is selected only when all four endpoint-aware diagonal candidates (two sides × one block above/below) connect. The matcher supports both the original shared-support diagonal layout (where perpendicular facings meet at one support) and the same-facing layout around the target block (neighbor at `pos.relative(side).above(±1)`, without a shared support X/Z). Both paths compare live, endpoint-specific height intervals; visible corner ownership still uses the single canonical owner rule. The same model is independently selectable with right-click.
- The garland generator converts `assets-source/blockbench/2vodnoiforstairs.bbmodel` into a one-upper-strand variant. It preserves 66 normal + 37 mirrored elements and reuses stypenka2 base/LabPBR texture bytes. Normal and reversed generated models put the high branch on opposite sides. Automatic modes 12/13 require both lower diagonal endpoint matches and one high endpoint on the corresponding upper side; modes 14/15 keep both orientations manually selectable through right-click. The three joins receive separate overlays: one full-height upper corner and two lower `corner_offset_15_75` corners, with one canonical owner per physical join.

- `generate_christmas_mob_assets.py` — copies eight mob texture sets, four actual mob CEM models, Bee/Shulker ETF random textures and spawn-egg item-model definitions into the isolated `christmas_leaves` namespace. Excludes block-entity CEM files and deferred `emissive.properties`.


## Production JAR archive retention

`prune_jar_archive.py` keeps the 10 newest previous production JARs in `archive/`; the current JAR stays separately in the repository root. It parses numeric version components, removes only older archived JARs and duplicate copies of the current root version, and is called by both the production and pull-request JAR-publication paths. Run `python3 tools/prune_jar_archive.py --root . --keep-archived 10 --dry-run` to preview removals.

  
## Preflight maintenance invariants

- When a feature changes a source-code branch guarded by exact source-text assertions in Preflight, update the assertions in the same change to verify the new behavior. Do not retain obsolete one-line expectations; preserve adjacent regression assertions.
- Keep `validate()` and `check_jar()` variable scopes separate. Before adding a packaged-JAR assertion, use the canonical source object already loaded in that function or explicitly load it before first use; never rely on a variable assigned later.
