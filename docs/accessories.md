# Wearable accessories

## First accessory: Christmas hat for cats

- The item ID is `christmas_leaves:christmas_hat`; its translated name is “Christmas Hat” / “Рождественская шапка”.
- It occupies the normal `HEAD` equipment slot and its `Equippable` component allows only vanilla cats. Adult cats and kittens are the same `minecraft:cat` entity type.
- Hold the hat and right-click a cat while not sneaking to equip one item from the stack. A common `Player.interactOn` mixin handles this before the cat's own interaction: tamed cats consume right-click in their vanilla handler before the held item is normally asked to interact, while untamed cats do not. The mixin only intercepts the Christmas Hat on cats; other items and entities retain vanilla order. Sneaking bypasses the mixin and the item handler, leaving crouch-right-click available to Punchy! x Tiny Takeover.
- Use shears on the cat while standing to remove the hat. Vanilla's `Equippable.can_be_sheared` path handles the drop and shears durability; vanilla only performs equipment shearing when the player is not crouching, so Shift+right-click remains available to Punchy even when shears are held.
- Equipping uses the standard equipment slot and `Equippable.equipOnTarget`, so entity equipment persistence, synchronization and guaranteed death drops are handled by Minecraft.
- Do not set an equipment asset ID for this item. Minecraft's humanoid armor renderer is not used for cats; a custom cat render layer draws the 3D model.
- The item icon is the supplied 32×32 PNG. The entity texture is the 128×128 texture embedded in `ChristmasCat.bbmodel`; its logical Blockbench UV canvas is 32×32. The generator verifies the separate source PNG is byte-identical to the embedded image.
- The renderer reads a dedicated flag in `CatRenderState`, populated from the actual HEAD item in `CatRenderer.extractRenderState`. This avoids drawing the Christmas hat for unrelated items that another mod may allow in a cat's head slot.
- The render layer applies the active model root transform and then the current adult/baby head transform before drawing the separate Blockbench model. This preserves the vanilla head pitch/yaw and pose offsets; final visual alignment still requires in-game confirmation.

## Source and generation

- Authoritative Blockbench source: `assets-source/accessories/cat_hat/ChristmasCat.bbmodel`.
- Separate entity texture: `assets-source/accessories/cat_hat/christmas_hat_texture.png`.
- Item inventory/hand icon: `assets-source/accessories/cat_hat/christmas_hat_icon.png`.
- `tools/generate_cat_hat_assets.py` extracts and validates the 7-cube hat hierarchy, exact UV rectangles, entity texture, item icon, item JSON and generated Java ModelPart data. The custom per-face cube path preserves the separate UV rectangles from the Blockbench model.
- Generated runtime resources and Java source are written to `src/generated/resources` and `src/generated/java`; do not edit those outputs by hand.

## Current scope and client checks

The first implementation supports vanilla cats only. It does not replace the cat model, register a second cat entity, add a crafting recipe, or modify other animals. Future accessories should extend the attachment/allowed-entity data without reusing the cat-specific geometry or render layer.

Compilation, generated-resource validation and dedicated-server smoke tests do not establish client rendering. In-game checks are still required for adult cats, kittens, every vanilla cat texture/variant, sitting/crouching/sleeping/head movement, shears removal, save/reload, multiplayer synchronization, and coexistence with Punchy, EMF/ETF, Sodium and Iris.
