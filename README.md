# Christmas Collection

Fabric mod **Christmas Collection** for Minecraft Java Edition 26.3. It turns the block and item appearances from the committed **ChristmasPack_26.3_v3.3** resource pack into separate registry entries.

## Main behavior

- Original vanilla blocks and items remain unchanged.
- A separate wall-mounted Christmas garland block uses the original Blockbench model, stays upright and chooses its horizontal orientation from the player's facing direction. It does not require a sturdy support face and emits light level 15. Only the 35 model cubes named `light` have emissive model rendering; the other 24 cubes retain normal lighting.
- Copies use stable IDs such as `christmas_leaves:christmas_spruce_leaves`. The internal `christmas_leaves` namespace is retained so existing worlds and item IDs remain compatible.
- Most vanilla items convert 1:1 into their Christmas copy. When the original item already has a vanilla crafting recipe using that item alone, the Christmas conversion also requires a snowball; the reverse conversion stays 1:1.
- Each of the 12 Christmas flowers can be crafted shapelessly from one snowball and its matching vanilla flower, and converted back to the vanilla flower with a 1:1 recipe.
- Snowballs are also required when converting cocoa beans, sugar cane, slime blocks, pink petals, peonies, lilacs, rose bushes, sunflowers and wildflowers, because those vanilla items already have single-input crafting recipes.
- Every not-yet-tested Christmas copy with a standalone item has explicit shapeless conversions in both directions: 39 block items and 33 separate items (144 recipes). The cocoa block and cocoa beans share one canonical placeable item, `christmas_cocoa_beans`; there is no duplicate `christmas_cocoa` item. `potted_spruce_sapling` remains block-only and has no item form.
- Christmas grass and mycelium spread on both vanilla dirt and Christmas dirt; the Christmas copies revert to Christmas dirt when they lose the required light.
- The recipe copies the full ItemStack components, preserving custom names, enchantments, damage, bundle contents and other stack data.
- Christmas gifts and stockings are included in vanilla's `minecraft:shulker_boxes` and `minecraft:bundles` item tags, so the normal dyeing recipes accept them. Dyeing keeps the Christmas item type and all stack contents/components, changing to the matching Christmas-colored gift or stocking.
- The cocoa plant block uses the same `christmas_cocoa_beans` item as its placeable cocoa beans, so only one usable cocoa item appears in the creative tab.
- The custom Christmas garland is freely placeable and chooses one of four horizontal orientations from the player's facing direction. It does not require a supporting block and keeps its vertical orientation. At outer corners, the same block adds the small wire segment from `assets-source/blockbench/garland_outer_corner.bbmodel` through `multipart`; this works both with a real backing block and when the shared support position is air. Right-click with an empty hand cycles model variants: ordinary, air-supported, `stypenka` and its mirrored version, `stypenka2` and its mirrored version, and lowered variants at 8, 12 and 13 pixels. On a bottom slab or the downhill face of a straight bottom stair, the 8-pixel-lowered model is selected automatically; an upper slab keeps the original model. Empty-hand right-click cycles all variants from any support position. When a same-height neighboring garland is mounted on a half slab, the other segment automatically uses `stypenka` with its downhill direction pointing toward that slab. Diagonal pairs choose a slope model from both their vertical and horizontal direction, so the two ends retain one continuous diagonal. Snow can coexist with the garland in the same block: use the vanilla Snow item to add any of eight layers, and a shovel to remove layers one at a time. Snow geometry and collision are added to the garland state without registering a second block. Breaking uses separate wire-strip and bulb sprites with vanilla terrain-particle size, gravity, lifetime and collision behavior.
- The custom creative tab uses Christmas Spruce Leaves as its icon.
- No new biome generation is added; planted Christmas saplings grow their corresponding vanilla tree shapes with Christmas foliage.
- The Christmas chest minecart uses its own `MinecartChest` entity and item, preserves the vanilla 27-slot inventory and rail movement, and renders the Christmas chest model/texture. Boat and raft entity types have explicit English and Russian display names.
- The block copies use the original block classes and copied vanilla block settings. Vanilla loot tables and tag membership are generated for the copied blocks. Flammability for leaves, saplings, flowers, tall flowers, vines, bookshelves and lecterns is registered to match the corresponding vanilla ignite/burn values. The copied elytra has the chest-slot equipable and glider components and uses the ChristmasPack worn-wing equipment texture. The copied beacon uses the pack's own animated beam texture while retaining vanilla beam geometry and animation. All nine Christmas chest-boat types and the bamboo chest raft spawn dedicated mod entities, keep their Christmas item on pickup/drop, and reuse vanilla chest-boat geometry. Eight boat variants and the bamboo raft use their source-pack entity textures; Pale Oak uses the vanilla texture because the pack contains no Pale Oak entity PNG.

## Download

The current main build is [`christmas-collection-2.0.30.jar`](christmas-collection-2.0.30.jar). Only the newest JAR stays in the repository root; previous builds are stored in [`archive/`](archive/), including [`2.0.28`](archive/christmas-collection-2.0.28.jar), [`2.0.27`](archive/christmas-collection-2.0.27.jar), [`2.0.26`](archive/christmas-collection-2.0.26.jar), [`2.0.25`](archive/christmas-collection-2.0.25.jar), [`2.0.24`](archive/christmas-collection-2.0.24.jar), [`2.0.23`](archive/christmas-collection-2.0.23.jar), [`2.0.22`](archive/christmas-collection-2.0.22.jar), [`2.0.21`](archive/christmas-collection-2.0.21.jar), [`2.0.20`](archive/christmas-collection-2.0.20.jar), [`2.0.19`](archive/christmas-collection-2.0.19.jar), [`2.0.18`](archive/christmas-collection-2.0.18.jar), [`2.0.17`](archive/christmas-collection-2.0.17.jar), [`2.0.16`](archive/christmas-collection-2.0.16.jar), [`2.0.15`](archive/christmas-collection-2.0.15.jar), [`2.0.14`](archive/christmas-collection-2.0.14.jar), [`2.0.13`](archive/christmas-collection-2.0.13.jar), [`2.0.12`](archive/christmas-collection-2.0.12.jar), [`2.0.11`](archive/christmas-collection-2.0.11.jar), [`2.0.10`](archive/christmas-collection-2.0.10.jar), [`2.0.9`](archive/christmas-collection-2.0.9.jar), [`2.0.8`](archive/christmas-collection-2.0.8.jar), [`2.0.7`](archive/christmas-collection-2.0.7.jar), [`2.0.6`](archive/christmas-collection-2.0.6.jar), [`2.0.5`](archive/christmas-collection-2.0.5.jar), [`2.0.4`](archive/christmas-collection-2.0.4.jar), [`2.0.3`](archive/christmas-collection-2.0.3.jar), [`2.0.2`](archive/christmas-collection-2.0.2.jar), [`2.0.1`](archive/christmas-collection-2.0.1.jar) and [`2.0.0`](archive/christmas-collection-2.0.0.jar).

## Testing status

The complete block/item inventory and the per-object in-game testing checklist are maintained in [`docs/implementation-status.md`](docs/implementation-status.md).

## JAR versioning

Only the main remapped JAR filename receives a release version (`2.0.12`, `2.0.13`, `2.0.14`, ...). The version embedded in `fabric.mod.json` is intentionally independent and remains `2.0.0` unless explicitly changed for a separate reason.

## Resource generation

The source resource pack is committed in the repository as `assets-source/packs/ChristmasPack_26.3_v3.3.zip`. CI uses that exact file directly and does not replace it with a network download. The generators create the mod's model, texture, state, tag and loot resources in `src/generated/resources`.

To build locally, use the committed ZIP and run:

```bash
python3 tools/generate_pack_resources.py --pack assets-source/packs/ChristmasPack_26.3_v3.3.zip --output src/generated/resources
gradle build
```

The build also validates every generated JSON/PNG and resource reference, verifies that the transmutation recipe is packaged, and starts a dedicated server to smoke-test mod registration and datapack loading.

## Target

- Minecraft Java Edition 26.3
- Fabric Loader 0.20.1+
- Fabric API 0.166.0+26.3
- Java 25+
