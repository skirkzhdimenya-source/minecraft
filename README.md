# Christmas Collection

Fabric mod for Minecraft Java Edition 26.3. Creates separate Christmas-themed copies of blocks and items changed by the supplied Christmas resource pack.

## Behavior

- Vanilla blocks and items remain unchanged.
- Each copy uses a separate registry ID with the `christmas_` prefix.
- One vanilla item in any crafting slot converts to one Christmas copy; the reverse recipe is also available.
- Crafting copies the full ItemStack components so names, damage, enchantments, bundle contents and other stack data are retained.
- No world generation is added.
- The custom creative tab uses Christmas Spruce Leaves as its icon.

## Target game

- Minecraft Java Edition 26.3
- Fabric Loader 0.20.1+
- Fabric API 0.166.0+26.3
- Java 25+

## Build

The resource generator consumes the exact resource pack ZIP and the Minecraft 26.3 vanilla asset definitions. See `tools/README.md`.
