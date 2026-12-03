# Special-renderer support (Minecraft 26.3)

This document tracks pack targets whose appearance or behavior is not covered by ordinary copied block/item models.

## Implemented code paths

### Wall-mounted Christmas garland

- `oeoqf.bbmodel` is the source of the 59-cube model, its embedded 128×128 base texture and 128×128 LabPBR `texture_s.png` map.
- Both PNG files are extracted byte-for-byte from the Blockbench project; the generator does not recolor, resample, or alter pixel/alpha data.
- The 35 cubes named `light` use per-element `light_emission: 15`; the remaining 24 cubes use `0`.
- Five shared 4×4 UV islands on the LabPBR map describe the lamp faces; the same authored map is packed as `christmas_garland_s.png` alongside `christmas_garland.png`.
- The model is anchored at the thin X edge (bounds `X=0..2`, `Z=0..16`). Four horizontal-facing blockstate variants rotate that edge so it stays on the side opposite the player's horizontal facing direction.
- The block is freely placeable in any normal block-placement position, without requiring a supporting block. Clicking a floor or ceiling still places an upright model; it does not pitch the model vertically. It emits world light level 15.
- Corner/junction-specific geometry is deferred for a future model variant.
- Client-side orientation, chain placement, LabPBR emission and lighting still require in-game confirmation.

### Shulker boxes

- All 17 vanilla shulker box blocks/items are copied and registered.
- The copies are added to the vanilla shulker block-entity type with Fabric's valid-block compatibility method.
- `ChristmasShulkerBoxRenderer` selects a mod-namespace sprite for copied blocks and delegates to the vanilla renderer for original blocks.
- The generated resources include special item definitions, all 17 original shulker sprites from the committed pack in the vanilla shulker atlas, blockstate/model resources, loot tables and block/item tags.
- The user previously confirmed the basic appearance of all 17 variants in-game. A later shader-only bug was reported: some placed copies turn fully black, and placing another box can cause a different one to turn black. All 17 source PNGs and atlas sprite entries pass exact validation. Sodium's `CubeMixin` replaces the base `ModelPart.Cube.compile()` implementation with a constructor-derived cuboid; `CemFaceCube` overrides `compile()` and emits its own stored polygons without calling `super.compile()`, so that specific Sodium fast path should be bypassed for these faces. This rules out one suspected UV-replacement path but does not explain the shader-only blackening; Iris shader-pass / vertex-consumer compatibility still needs investigation. Container interactions and persistence still have separate unchecked tests in `implementation-status.md`.

### Chests

- The normal chest, trapped chest and ender chest are copied and registered.
- Their copied blocks are added to the matching vanilla block-entity types.
- `ChristmasChestRenderer` reuses vanilla extraction for facing, single/left/right type, combined lighting and lid animation. It selects a Christmas sprite only for the copied block; original blocks fall back to the vanilla renderer.
- The renderer uses the same three vanilla chest model layers, preserving double-chest geometry.
- The generated item definitions use Minecraft's built-in `minecraft:chest` special model type. The chest atlas retains the vanilla entity/chest directory source and adds the seven mod textures.
- The ender-chest loot table is intended to preserve vanilla Silk Touch behavior: the copied chest drops with Silk Touch, otherwise eight obsidian.

Chest rendering is implemented at source level and still needs client testing. Shulker visual appearance has been checked by the user; remaining behaviour checks are listed in `implementation-status.md`.

### Worn elytra

- The copied elytra now carries the chest-slot `minecraft:equippable` component with a mod-specific equipment asset and the `minecraft:glider` component.
- `generate_special_equipment_assets.py` copies the pack's 64×32 `entity/elytra.png` byte-for-byte into the 26.3 equipment wing texture path and writes `assets/christmas_leaves/equipment/christmas_elytra.json`.
- The item still uses the pack's inventory/broken elytra icons. The worn wings and actual gliding behavior need confirmation in a client.

### Beacon beam

- `generate_special_entity_assets.py` copies `assets/minecraft/textures/entity/beacon_beam.png` byte-for-byte from the committed pack and validates its 16×16 PNG dimensions.
- `ChristmasBeaconRenderer` reuses vanilla beam extraction, geometry, animation and both render layers. It selects the pack texture only for the Christmas beacon and delegates original beacons to vanilla rendering.
- The code path is implemented; the beam still needs client testing, including shader compatibility.

### Chest boats and bamboo chest raft

- The committed pack contains eight custom chest-boat PNGs (`oak`, `spruce`, `birch`, `jungle`, `acacia`, `dark_oak`, `mangrove`, `cherry`) plus `bamboo` for the chest raft. All nine 128×128 files are copied byte-for-byte by `generate_special_entity_assets.py`.
- `ModBoatEntities` registers nine dedicated `ChestBoat` entity types and one dedicated `ChestRaft` entity type. Their entity drop/pick supplier returns the matching Christmas item.
- `ModItems` creates `BoatItem` copies that point to those dedicated entity types, instead of cloning the vanilla entity-type field. Placing a Christmas boat therefore creates a Christmas entity, not a vanilla one.
- `ChristmasBoatRenderers` registers the corresponding vanilla chest-boat/raft model layers, but points eight chest boats and the bamboo raft at the copied resource-pack textures. Pale Oak also has a dedicated entity and reuses the vanilla `minecraft:textures/entity/chest_boat/pale_oak.png`, because the committed pack contains no custom Pale Oak PNG.
- Original vanilla boat entity types/renderers remain untouched. Dedicated entities, item placement, riding, chest inventory, drop/pick, save/load and multiplayer synchronization still need client/server testing.

## Remaining special texture groups

No additional special entity-texture groups have been identified in the committed pack beyond chest boats/raft, the beacon beam and worn elytra.

## Runtime test checklist

- Original vanilla chest, trapped chest, ender chest and shulker boxes keep their normal appearance.
- Copied items look correct in the creative tab, inventory, hand and dropped-item view.
- Placed copies use the seven chest textures / seventeen shulker textures.
- Chest lids animate; normal and trapped double chests use the correct left/right half.
- Ender chest interaction, Silk Touch drops and eight-obsidian drops work.
- Shulker inventory, custom name, lock, loot table and contents survive opening, breaking and conversion.
- Both directions of the shapeless 1:1 conversion preserve item components.
- The Christmas elytra equips in the chest slot, glides, uses its custom worn-wing texture, and keeps normal durability/broken-item behavior.
