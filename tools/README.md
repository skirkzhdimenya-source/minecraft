# Resource generators

The source pack is committed in the repository and used directly by GitHub Actions:
- Project ID: 353232
- File ID: 9505866
- File: `ChristmasPack_26.3_v3.3.zip`

The ordinary generator is stored compressed as `generate_pack_resources.py.gz`. The build workflow expands it, then generates the standard block/item resources and reversible crafting recipe.

After ordinary resources are generated, `add_chest_mining_tags.py` merges the Christmas normal/trapped chests into Minecraft's axe mining tag and the Christmas ender chest into its pickaxe mining tag. It edits the generated tag files in place, preserving their vanilla entries and avoiding duplicate resource paths.

Small localization overrides run after the ordinary generator to set the Russian names of Christmas saplings and doors.
- `add_flower_recipes.py` creates the 12 shapeless recipes that combine one snowball with the matching vanilla flower to craft its Christmas copy.
- `set_christmas_names.py` replaces fallback names in both `en_us` and `ru_ru` with reviewed display names for all 91 block copies and 34 registered item IDs.
- `add_transmute_recipes.py` creates visible shapeless conversions in both directions for every not-yet-tested copy with a unique standalone item: 39 block items and 33 other items (144 recipes). `potted_spruce_sapling` is block-only and is skipped. The cocoa block and cocoa beans share one `christmas_cocoa_beans` BlockItem, so no duplicate cocoa item or recipe is generated. The forward conversion adds a snowball for cocoa beans, sugar cane, slime blocks, peonies, lilacs, rose bushes, sunflowers and wildflowers because those vanilla items already have single-input crafting recipes. Reverse conversions remain 1:1.
- `set_flower_names.py` applies the Russian 26.3 flower names with the Christmas prefix.

Dedicated block-entity generators add the special resources that cannot be handled by the ordinary block/item path:
- `generate_shulker_assets.py` — shulker textures, special item models, blockstates, loot tables, tags, atlas sprites and translations.
- `generate_chest_assets.py` — chest textures, special item models, blockstates, loot tables, chest atlas sprites and translations.

The CI workflow runs the corresponding validators after generation:
- `validate_shulker_assets.py`
- `validate_chest_assets.py`

To run the special chest generator locally:

```bash
python3 tools/generate_chest_assets.py --pack /path/to/ChristmasPack_26.3_v3.3.zip --output src/generated/resources
python3 tools/validate_chest_assets.py --assets src/generated/resources/assets
```

The flower recipe and localization overrides run after the ordinary resource generator:

```bash
python3 tools/add_flower_recipes.py --data src/generated/resources/data
python3 tools/set_flower_names.py
```
