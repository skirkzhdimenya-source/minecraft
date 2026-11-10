# Christmas Leaves

A Fabric mod for Minecraft Java Edition 26.3. Adds a separate **Christmas Spruce Leaves** block using the seven randomized spruce-leaf textures and emissive overlays from the supplied `ChristmasPack_26.3_v3.3` resource pack.

## Features

- Adds `christmas_leaves:christmas_spruce_leaves` without changing vanilla spruce leaves.
- Uses the vanilla `LeavesBlock` implementation and copies the settings of `Blocks.SPRUCE_LEAVES`.
- Keeps the seven equally weighted visual variants and their emissive sparkle layers.
- Keeps vanilla spruce-leaf drops, Fortune behavior, shears/Silk Touch behavior, composting chance, and fire behavior.
- Adds a shapeless 1:1 recipe: one vanilla Spruce Leaves produces one Christmas Spruce Leaves. It works in the player 2x2 crafting grid and a crafting table.
- Does not add world generation, trees, biomes, or automatic replacement of vanilla leaves.

## Requirements

- Minecraft Java Edition 26.3
- Fabric Loader 0.20.1 or newer
- Fabric API for 26.3
- Java 25 or newer

## Build

Use Gradle 9.8.2 and JDK 25, then run:

```bash
gradle build
```

The mod jar is created in `build/libs/`.

## In-game ID

```text
christmas_leaves:christmas_spruce_leaves
```

Display name: **Christmas Spruce Leaves** (English) / **Christmas Хвоя** (Russian).
