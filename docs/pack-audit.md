# ChristmasPack_26.3_v3.3 — coverage audit

Audit input: the ZIP supplied in the conversation on 2026-12-01:
`ChristmasPack_26.3_v3.3(2).zip`.

## Archive inventory

The archive has 955 entries. Under `assets/minecraft/` it contains 736 files, including:

| Resource group | Files |
|---|---:|
| `blockstates/*.json` | 8 |
| `models/block/**/*.json` | 95 |
| `models/item/*.json` | 8 |
| `items/*.json` | 6 |
| `textures/block/**` | 185 |
| `textures/item/*.png` | 54 |
| `textures/entity/chest/**` | 7 |
| `textures/entity/shulker/**` | 17 |
| `optifine/cem/**` | 7 |
| `optifine/random/**` | 108 |

The eight explicit blockstate targets are grass_block, short_grass, bookshelf, peony, flower_pot, spruce_leaves, lily_pad and cocoa.

The six explicit item-definition targets are grass_block, tall_grass, short_grass, fern, bush and large_fern.

## Current mod registration

The current Java registration arrays contain:

- **91 copied block IDs:** 71 ordinary copies, 17 shulker boxes and 3 chest variants.
- **34 standalone item IDs.**

The ordinary resource generator reports only its 71-block base group. Shulker and chest resources are produced by dedicated generators.

## Special-renderer implementation

1. **Chest family:** normal, trapped and ender chest copies are registered. A client renderer selects the seven custom chest textures while preserving vanilla rendering for original blocks. Special item models and chest atlas sources are generated.
2. **Shulker boxes:** all 17 colors/base copies are registered. A client renderer selects custom sprites while delegating original blocks to vanilla rendering. Special item models, atlas sources, blockstates and loot tables are generated.
3. **Chest boats:** item copies exist; the placed entity texture path still needs support.
4. **Elytra while worn:** the standalone item is copied; the worn wing layer still needs support.
5. **Beacon beam:** the beacon block is copied; the separate beam texture path still needs support.

## Scope distinction

The archive also contains OptiFine CEM, Random and CTM resources. CEM/Random entries for ordinary mobs are entity changes, not separate vanilla block/item registry entries. CTM is a connected-texture feature and should be tracked separately from ordinary block/item model and texture copying.

Source registration and JSON validation are not runtime verification. Chest and shulker item rendering, placed rendering, interactions, drops, persistence and conversions must be tested in Minecraft before these groups can be called complete.
