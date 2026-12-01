# Special-renderer investigation (Minecraft 26.3)

This note records the first design pass for pack targets that do not use ordinary block/item models.

## Verified from the 26.3 API reference

- `ChestBlock` extends `AbstractChestBlock<ChestBlockEntity>`; its constructor accepts a supplier of `BlockEntityType<? extends ChestBlockEntity>`, sounds, and block properties. A copied chest therefore needs a correct block-entity type/factory, not only a copied texture.
- `ShulkerBoxBlock` extends `BaseEntityBlock` and creates a `ShulkerBoxBlockEntity`. It also has custom interaction/ticker behavior. It cannot be treated as a static cube.
- Minecraft's block-entity renderer registry associates a `BlockEntityType` with a client renderer. Fabric's current documentation registers these renderers from a `ClientModInitializer`.
- Fabric's block-entity documentation shows that a custom block entity type is registered with a factory and the blocks it supports.

References:
- Fabric: [Block Entities](https://docs.fabricmc.net/develop/blocks/block-entities)
- Fabric: [Block Entity Renderers](https://docs.fabricmc.net/develop/blocks/block-entity-renderer)
- Minecraft 26.3 API reference: [ChestBlock](https://aldak0.ru/javadoc/26.3.x/net/minecraft/world/level/block/ChestBlock.html)
- Minecraft 26.3 API reference: [ShulkerBoxBlock](https://aldak0.ru/javadoc/26.3.x/net/minecraft/world/level/block/ShulkerBoxBlock.html)
- Minecraft 26.3 API reference: [ChestRenderer](https://aldak0.ru/javadoc/26.3.x/net/minecraft/client/renderer/blockentity/ChestRenderer.html)
- Minecraft 26.3 API reference: [ShulkerBoxRenderer](https://aldak0.ru/javadoc/26.3.x/net/minecraft/client/renderer/blockentity/ShulkerBoxRenderer.html)

## What the current mod does

`ModBlocks.registerBlockEntityCompatibility()` currently adds the copied beacon and lectern blocks (and one potted plant block) to existing vanilla block-entity types using Fabric's `addValidBlock` compatibility method.

That is a validity adjustment only. It does not create a mod-owned block-entity type, a mod-owned client renderer, or a texture-selection rule that points at `christmas_leaves:`. The beacon beam texture is a special render path, so its presence in the generated texture assets alone does not prove that the copied beacon will use it.

The mod currently has no client entrypoint in `fabric.mod.json`; adding a dedicated renderer will require one.

## Implementation constraints

1. Do not register chest or shulker copies by only adding IDs to `ModBlocks`. Their block entities, interactions, data persistence, and client rendering must be preserved.
2. Do not replace the renderer for a vanilla block-entity type globally: that would affect original vanilla blocks too.
3. A custom renderer must select the mod-namespace texture only for the copied block while vanilla blocks keep their original render path.
4. Renderer APIs and mixin targets must be checked against the exact Fabric/Minecraft 26.3 dependencies used by this project. The 26.3 reference pages above are useful for signatures, but NeoForge-only extension methods shown there must not be assumed to exist on Fabric.

## Next small implementation step

Start with a client-side rendering prototype for one special object and confirm it compiles against this project's exact Fabric 26.3 mappings. Only after the prototype proves that vanilla and copied objects select different textures should the same pattern be applied to the chest and shulker families.


## Shulker-specific findings (26.3)

The resource pack includes 17 shulker block-entity textures and explicitly renames all 17 vanilla block identifiers to "Present". The block family is therefore a confirmed missing group, not a speculative texture-name match.

The 26.3 API exposes these relevant pieces:

- ShulkerBoxBlock is constructed from a DyeColor and BlockBehaviour.Properties, and creates a ShulkerBoxBlockEntity.
- ShulkerBoxBlockEntity's public constructors accept either (BlockPos, BlockState) or (DyeColor, BlockPos, BlockState). They do not accept a BlockEntityType parameter, so a simple subclass cannot choose a separate registered type through those constructors.
- ShulkerBoxRenderer receives a ShulkerBoxRenderState with color, direction and animation progress. Its render submit method also accepts a SpriteId.
- ShulkerBoxSpecialRenderer is a distinct item-rendering path and stores its own SpriteId. Item appearance must be tested separately from the placed block.

References:
- 26.3 ShulkerBoxBlock: https://aldak0.ru/javadoc/26.3.x/net/minecraft/world/level/block/ShulkerBoxBlock.html
- 26.3 ShulkerBoxBlockEntity: https://aldak0.ru/javadoc/26.3.x/net/minecraft/world/level/block/entity/ShulkerBoxBlockEntity.html
- 26.3 ShulkerBoxRenderer: https://aldak0.ru/javadoc/26.3.x/net/minecraft/client/renderer/blockentity/ShulkerBoxRenderer.html
- 26.3 ShulkerBoxRenderState: https://aldak0.ru/javadoc/26.3.x/net/minecraft/client/renderer/blockentity/state/ShulkerBoxRenderState.html
- 26.3 ShulkerBoxSpecialRenderer: https://aldak0.ru/javadoc/26.3.x/net/minecraft/client/renderer/special/ShulkerBoxSpecialRenderer.html

Implementation direction:

1. Register the copied shulker blocks/items only after confirming the item constructor keeps the copied block reference and the block entity remains valid.
2. Keep the vanilla SHULKER_BOX block-entity renderer behavior for original vanilla blocks.
3. For copied blocks, select the Christmas namespace sprite only when the rendered block ID belongs to christmas_leaves. A renderer replacement or mixin must branch on the copied block; it must not globally recolor vanilla shulker boxes.
4. Verify the separate ShulkerBoxSpecialRenderer item path so the creative-tab icon, held item, dropped item and placed block all use the intended Christmas texture.
5. Test opening/closing animation, facing, inventory persistence, break/drop behavior and both directions of 1:1 conversion before calling this group complete.

No shulker Java registrations have been added yet. The above is an implementation investigation, not a claim of completed support.
