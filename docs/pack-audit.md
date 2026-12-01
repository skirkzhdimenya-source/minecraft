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

The eight explicit blockstate targets are:

- `grass_block`
- `short_grass`
- `bookshelf`
- `peony`
- `flower_pot`
- `spruce_leaves`
- `lily_pad`
- `cocoa`

The six explicit item-definition targets are:

- `grass_block`
- `tall_grass`
- `short_grass`
- `fern`
- `bush`
- `large_fern`

These files are not the whole pack: many more objects are represented by texture files and model dependencies.

## Current mod registration

The current Java registration lists contain:

- 71 block IDs in `ModBlocks`.
- 34 standalone item IDs in `ModItems`.

The latest successful GitHub Actions build reported the same generated totals: 71 block IDs and 34 standalone item IDs. This confirms resource generation and compilation, not in-game behavior.

## Important targets that still need investigation

These are not in the current 71-block / 34-item registration lists:

1. **Chest family.** The pack replaces seven textures under `textures/entity/chest/`: normal, trapped and ender chest textures, including left/right halves. The mod currently has no separate chest, trapped-chest or ender-chest copies. These are block-entity-rendered blocks, so a normal block-model copy is not enough; the renderer and its texture selection need to be handled.
2. **Shulker boxes.** The pack contains 17 shulker entity textures and overrides `models/item/shulker_box.json` using the built-in entity model. There are no shulker-box copies in the current registration lists. This needs dedicated block-entity/item-renderer investigation.
3. **Elytra while worn.** The standalone `elytra` item is registered, and the pack has both an item texture and `textures/entity/elytra.png`. The item icon and the worn wing layer are separate render paths; the worn appearance still needs verification.
4. **Chest boats while placed.** The standalone chest-boat items are registered and their item textures are present. The pack also has separate `textures/entity/chest_boat/*.png` files. Verify whether a copied item can create an entity that uses the copied texture, rather than the vanilla entity texture.
5. **Beacon beam.** The beacon block is registered and its block-entity type is made to accept the copied block. The pack also changes `textures/entity/beacon_beam.png`; verify whether the copied beacon can use a separate beam texture.

## Scope distinction

The archive also contains OptiFine CEM, Random and CTM resources. CEM/Random entries for ordinary mobs are entity changes, not separate vanilla block/item registry entries. CTM is a connected-texture feature and should be tracked separately from ordinary block/item model and texture copying. These resources must not be silently counted as completed merely because the JAR compiles.

## Next implementation step

Investigate the chest family first. It is a clear missing group of placeable blocks and its dedicated block-entity renderer requirement can establish a repeatable pattern for the other special-renderer cases. Keep ordinary block/item coverage unchanged while doing this.
