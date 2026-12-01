# Christmas Collection

Fabric mod for Minecraft Java Edition 26.3. It turns the block and item appearances changed by the supplied **ChristmasPack_26.3_v3.3** resource pack into separate registry entries.

## Main behavior

- Original vanilla blocks and items remain unchanged.
- Copies use IDs such as `christmas_leaves:christmas_spruce_leaves`.
- One vanilla item in any crafting slot converts to one Christmas copy; the reverse conversion is also available.
- The recipe copies the full ItemStack components, preserving custom names, enchantments, damage, bundle contents and other stack data.
- The custom creative tab uses Christmas Spruce Leaves as its icon.
- No new world generation is added.
- The block copies use the original block classes and copied vanilla block settings. Vanilla loot tables and tag membership are generated for the copied blocks.

## Resource generation

The source resource pack is not stored in the repository. The build downloads the exact CurseForge file `ChristmasPack_26.3_v3.3.zip` (file ID 9505866) and generates the mod's model, texture, state, tag and loot resources into `src/generated/resources`.

To build locally, download that ZIP and run:

```bash
python3 tools/generate_pack_resources.py --pack /path/to/ChristmasPack_26.3_v3.3.zip --output src/generated/resources
gradle build
```

## Target

- Minecraft Java Edition 26.3
- Fabric Loader 0.20.1+
- Fabric API 0.166.0+26.3
- Java 25+
