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
- The custom Christmas garland is freely placeable. Its support-height variants are generated from the single main Blockbench model: an 8-pixel-lowered model for bottom slabs and the low face of bottom stairs, and a 13-pixel-lowered model for closed bottom trapdoors (3-pixel-thick panels). Outer-corner detection uses the actual endpoint geometry of the selected model and the corresponding endpoint of a perpendicular neighbor, including models one block higher. Each physical join elects exactly one owning garland, so a corner is emitted once at the shared endpoint instead of being duplicated on both blocks. The corner overlay is shifted to that endpoint's exact height, including the 0.25-pixel stypenka2 lower endpoint. Neighbor matching recognizes both directions of the combined `mode=9` mount, and placement/removal refreshes garlands around both support blocks. Endpoint profiles are recomputed from live support/model inputs instead of trusting cached derived flags. The placed block also recomputes its own state in `setPlacedBy()` after it exists in the world, so joins do not depend on placement or refresh order. Empty-hand right-click cycles through every model variant on every support and returns to automatic selection. Diagonal `stypenka2` pairs select the normal or mirrored model through separate `pair_reversed` blockstate conditions. Placing the same garland item on a perpendicular side of an occupied garland cell adds the second run in that same cell and uses the combined `stikblockov.bbmodel` geometry; no extra block or item is registered.
- The wall-mounted Christmas garland is crafted in a shaped recipe from three iron ingots across the top and two glass blocks at the sides of the middle row, yielding 16. Breaking it by hand drops the garland item; explosions can destroy it.
- The main menu uses the resource pack's six Christmas panorama faces. Vanilla GUI widgets use the pack's button states, locked/unlocked button variants, tabs and sliders, retaining their original nine-slice metadata. The pack's complete HUD heart sprites and social-interaction buttons are also copied byte-for-byte to vanilla resource paths, so the existing Minecraft actions remain unchanged.
- Three new Christmas paintings (Graham, Skeleton and Wither) are registered as data-driven painting variants and appended to the vanilla placeable painting pool. They use the normal Painting item; no extra item is registered. Fifty-four holiday splash texts are appended to Minecraft's existing splash list, preserving vanilla splashes.
- Eight independent Christmas mob types are available through separate spawn eggs and commands: witch, iron golem, pig, enderman, slime, bee, creeper and shulker. Each uses its corresponding vanilla mob class, AI, attributes and vanilla loot table while keeping its own entity ID and resource namespace. Four source-pack mob CEM files and Bee/Shulker ETF random textures are packaged under the mod namespace. Their natural spawns are split 50/50 with vanilla counterparts in snowy/frozen biomes (witch, iron golem via villages, pig, enderman, bee, creeper and shulker); Christmas slimes replace half of natural swamp slimes. A hand-built Christmas iron golem uses the normal pumpkin-and-iron pattern plus at least one snow block beside the bottom iron block.
- The custom creative tab uses Christmas Spruce Leaves as its icon.
- No new biome generation is added; planted Christmas saplings grow their corresponding vanilla tree shapes with Christmas foliage.
- The Christmas chest minecart uses its own `MinecartChest` entity and item, preserves the vanilla 27-slot inventory and rail movement, and renders the Christmas chest model/texture. Boat and raft entity types have explicit English and Russian display names.
- The block copies use the original block classes and copied vanilla block settings. Vanilla loot tables and tag membership are generated for the copied blocks. Flammability for leaves, saplings, flowers, tall flowers, vines, bookshelves and lecterns is registered to match the corresponding vanilla ignite/burn values. The copied elytra has the chest-slot equipable and glider components and uses the ChristmasPack worn-wing equipment texture. The copied beacon uses the pack's own animated beam texture while retaining vanilla beam geometry and animation. All nine Christmas chest-boat types and the bamboo chest raft spawn dedicated mod entities, keep their Christmas item on pickup/drop, and reuse vanilla chest-boat geometry. Eight boat variants and the bamboo raft use their source-pack entity textures; Pale Oak uses the vanilla texture because the pack contains no Pale Oak entity PNG.

## Download

The current main build is [`christmas-collection-2.0.45.jar`](christmas-collection-2.0.45.jar). Only the newest JAR stays in the repository root; previous builds are stored in [`archive/`](archive/), including [`2.0.44`](archive/christmas-collection-2.0.44.jar), [`2.0.43`](archive/christmas-collection-2.0.43.jar), [`2.0.42`](archive/christmas-collection-2.0.42.jar), [`2.0.41`](archive/christmas-collection-2.0.41.jar), [`2.0.40`](archive/christmas-collection-2.0.40.jar), [`2.0.39`](archive/christmas-collection-2.0.39.jar), [`2.0.38`](archive/christmas-collection-2.0.38.jar), [`2.0.37`](archive/christmas-collection-2.0.37.jar), [`2.0.36`](archive/christmas-collection-2.0.36.jar), [`2.0.35`](archive/christmas-collection-2.0.35.jar), [`2.0.34`](archive/christmas-collection-2.0.34.jar), [`2.0.33`](archive/christmas-collection-2.0.33.jar), [`2.0.32`](archive/christmas-collection-2.0.32.jar), [`2.0.31`](archive/christmas-collection-2.0.31.jar), [`2.0.30`](archive/christmas-collection-2.0.30.jar), [`2.0.29`](archive/christmas-collection-2.0.29.jar), [`2.0.28`](archive/christmas-collection-2.0.28.jar), [`2.0.27`](archive/christmas-collection-2.0.27.jar), [`2.0.26`](archive/christmas-collection-2.0.26.jar), [`2.0.25`](archive/christmas-collection-2.0.25.jar), [`2.0.24`](archive/christmas-collection-2.0.24.jar), [`2.0.23`](archive/christmas-collection-2.0.23.jar), [`2.0.22`](archive/christmas-collection-2.0.22.jar), [`2.0.21`](archive/christmas-collection-2.0.21.jar), [`2.0.20`](archive/christmas-collection-2.0.20.jar), [`2.0.19`](archive/christmas-collection-2.0.19.jar), [`2.0.18`](archive/christmas-collection-2.0.18.jar), [`2.0.17`](archive/christmas-collection-2.0.17.jar), [`2.0.16`](archive/christmas-collection-2.0.16.jar), [`2.0.15`](archive/christmas-collection-2.0.15.jar), [`2.0.14`](archive/christmas-collection-2.0.14.jar), [`2.0.13`](archive/christmas-collection-2.0.13.jar), [`2.0.12`](archive/christmas-collection-2.0.12.jar), [`2.0.11`](archive/christmas-collection-2.0.11.jar), [`2.0.10`](archive/christmas-collection-2.0.10.jar), [`2.0.9`](archive/christmas-collection-2.0.9.jar), [`2.0.8`](archive/christmas-collection-2.0.8.jar), [`2.0.7`](archive/christmas-collection-2.0.7.jar), [`2.0.6`](archive/christmas-collection-2.0.6.jar), [`2.0.5`](archive/christmas-collection-2.0.5.jar), [`2.0.4`](archive/christmas-collection-2.0.4.jar), [`2.0.3`](archive/christmas-collection-2.0.3.jar), [`2.0.2`](archive/christmas-collection-2.0.2.jar), [`2.0.1`](archive/christmas-collection-2.0.1.jar) and [`2.0.0`](archive/christmas-collection-2.0.0.jar).

## Testing status

The complete block/item inventory and the per-object in-game testing checklist are maintained in [`docs/implementation-status.md`](docs/implementation-status.md).

## JAR versioning

Only the main remapped JAR filename receives a release version (`2.0.12`, `2.0.13`, `2.0.14`, ...). The version embedded in `fabric.mod.json` is intentionally independent and remains `2.0.0` unless explicitly changed for a separate reason.

## Resource generation

The source resource pack is committed in the repository as `assets-source/packs/ChristmasPack_26.3_v3.3.zip`. CI uses that exact file directly and does not replace it with a network download. The generators create the mod's model, texture, state, tag and loot resources in `src/generated/resources`. The GUI generator copies the six panorama faces, edition badge, screen backgrounds/dividers, widget sprites, all HUD hearts and social-interaction buttons, including their `.mcmeta` scaling metadata. It also registers the three new paintings into the vanilla placeable pool and adds the pack's holiday splash texts without replacing vanilla splashes.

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
