# Resource-pack coverage audit

Source archive: ChristmasPack_26.3_v3.3(2).zip, supplied on 2026-12-01.

The repeatable audit script is tools/audit_pack.py. It compares explicit pack declarations with the current registration arrays in ModBlocks.java and ModItems.java, and lists special-renderer texture groups separately.

## Current registration totals

- Registered block IDs: 71
- Registered standalone item IDs: 34

## Missing translated block IDs

The pack's assets/minecraft/lang/en_us.json contains these 17 shulker-box names, all suffixed with "Present". None is present in the current ModBlocks registration arrays:

- black_shulker_box
- blue_shulker_box
- brown_shulker_box
- cyan_shulker_box
- gray_shulker_box
- green_shulker_box
- light_blue_shulker_box
- light_gray_shulker_box
- lime_shulker_box
- magenta_shulker_box
- orange_shulker_box
- pink_shulker_box
- purple_shulker_box
- red_shulker_box
- shulker_box
- white_shulker_box
- yellow_shulker_box

This is a high-confidence coverage gap: the pack explicitly changes the names, supplies 17 shulker entity textures, and overrides models/item/shulker_box.json plus its template. These targets require special-renderer support before they can be considered complete.

## Special-renderer texture groups

| Group | Files | Status |
|---|---:|---|
| Chest block-entity textures | 7 | Not implemented |
| Shulker block-entity textures | 17 | Not implemented |
| Chest-boat entity textures | 9 | Item copies exist; placed entity texture path needs support |
| Beacon beam texture | 1 | Block copy exists; beam texture path needs support |
| Worn elytra texture | 1 | Item copy exists; worn wing texture path needs support |

Chest textures include normal, trapped and ender variants, plus separate left/right halves for double chests.

## Other explicit resources

- 8 blockstate definitions: bookshelf, cocoa, flower_pot, grass_block, lily_pad, peony, short_grass and spruce_leaves.
- 6 item-definition files: bush, fern, grass_block, large_fern, short_grass and tall_grass.
- 8 item-model files: grass, grass_block, iron_bars, peony, short_grass, shulker_box, spruce_leaves and template_shulker_box. The grass model is an alias-style model and is not counted as a standalone registry item.

## Next implementation decision

Do not add all shulker IDs to the normal reflective cloner and declare them complete. Their block entities and renderer need a texture-selection solution that leaves vanilla shulker boxes unchanged. Investigate this as its own implementation step, then verify the item-in-hand, placed block, opening animation, inventory persistence and reverse 1:1 conversion.
