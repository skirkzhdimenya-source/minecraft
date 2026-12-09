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
- With Fresh Animations v1.11.2, the cat CEM file leaves the top-level `head` part empty and places the actual animated head below its `body` part. EMF prepends `EMF_` to CEM part IDs and attaches the CEM body as `EMF_body` under the vanilla body; its head child is `EMF_head2`. The layer follows this exact public `ModelPart.getChild` chain and applies the vanilla root/body, CEM body and animated CEM head transforms in order. It falls back to the vanilla `head` path when that CEM hierarchy is absent. The FA hat pivot uses Z=8 to match the CEM head pivot at `[0, 9, -8]`; the vanilla fallback keeps Z=9. Do not apply a second adult-cat scale in the feature layer: `AdultCatModel.CAT_TRANSFORMER` already places the 0.8 scale on the baked model root, and `root.translateAndRotate` carries it into the accessory pose. An additional `poseStack.scale(0.8F, ...)` would scale the hat and its head-relative offset twice. The automated test reads the committed `cat.jem` and `cat_animations.jpm`, verifies the hierarchy and animation channels, and prevents reintroducing that duplicate scale.

## Source and generation

- Authoritative Blockbench source: `assets-source/accessories/cat_hat/ChristmasCat.bbmodel`.
- Separate entity texture: `assets-source/accessories/cat_hat/christmas_hat_texture.png`.
- Item inventory/hand icon: `assets-source/accessories/cat_hat/christmas_hat_icon.png`.
- `tools/generate_cat_hat_assets.py` extracts and validates the 7-cube hat hierarchy, exact UV rectangles, entity texture, item icon, item JSON and generated Java ModelPart data. The custom per-face cube path preserves the separate UV rectangles from the Blockbench model.
- Generated runtime resources and Java source are written to `src/generated/resources` and `src/generated/java`; do not edit those outputs by hand.

## Current scope and client checks

The first implementation supports vanilla cats only. It does not replace the cat model, register a second cat entity, add a crafting recipe, or modify other animals. Future accessories should extend the attachment/allowed-entity data without reusing the cat-specific geometry or render layer.

Compilation, the asset tests, and dedicated-server smoke tests do not establish client rendering. In-game checks must use the supplied `docs/client-test-profile.md` baseline, with Fresh Animations v1.11.2 enabled above the winter pack and EMF 3.3.12 / ETF 7.2.7 installed. Verify adult and tamed cats, kittens, all cat variants, walking, sitting, crouching, sleeping, head turns, shears removal, save/reload, multiplayer synchronization, Punchy! x Tiny Takeover, Sodium and Iris.
