# Wearable accessories

## Christmas hat for cats and wolves

- The item ID is `christmas_leaves:christmas_hat`; its translated name is “Christmas Hat” / “Рождественская шапка”.
- It occupies the normal `HEAD` equipment slot. Its `Equippable` component allows only vanilla `minecraft:cat` and `minecraft:wolf`; adult animals and juveniles use the same respective entity type.
- Hold the hat and right-click a cat or wolf while not sneaking to equip one item from the stack. A common `Player.interactOn` mixin handles this before the entity's own interaction: tamed cats and wolves consume right-click in their vanilla handler before the held item is normally asked to interact, while untamed animals do not. The mixin only intercepts the Christmas Hat on cats and wolves; other items and entities retain vanilla order. Sneaking bypasses the mixin and item handler, leaving crouch-right-click available to Punchy! x Tiny Takeover.
- Use shears on the equipped animal while standing to remove the hat. Vanilla's `Equippable.can_be_sheared` path handles the drop and shears durability; vanilla only performs equipment shearing when the player is not crouching, so Shift+right-click remains available to Punchy even when shears are held.
- Equipping uses the standard equipment slot and `Equippable.equipOnTarget`, so entity equipment persistence, synchronization and guaranteed death drops are handled by Minecraft.
- Do not set an equipment asset ID for this item. Minecraft's humanoid armor renderer is not used for cats or wolves; separate custom render layers draw the 3D model.
- The item icon is the supplied 32×32 PNG. The entity texture is the 128×128 texture embedded in `ChristmasCat.bbmodel`; the generator validates that the adult cat, kitten, adult wolf and puppy Blockbench sources all embed the same texture.
- The cat renderer uses its dedicated `CatRenderState` flag populated from the actual HEAD item. The wolf renderer receives a dedicated flag populated from the entity's real HEAD equipment slot during `WolfRenderer.extractRenderState`; it does not inspect the renderer-only `ItemStackRenderState`. Both render layers draw only this specific hat item, not unrelated items another mod might allow in the same slot.
- Cat render transforms retain the existing vanilla/Fresh Animations handling. Wolf hat models are generated from the submitted adult and puppy sources with the adult hat group aligned to the source head pivot; the layer follows the live head part (including EMF head parts when present).
- Wolf ear handling is conditional on the HEAD item. Baby wolves have separately named `left_ear` and `right_ear` parts, which are hidden while the Christmas hat is equipped. In the vanilla adult wolf model, the two ears are cubes inside `head/real_head`, so the mixin temporarily keeps the skull and muzzle cubes while omitting the two ear cubes. The original visibility and original adult cube list are saved per model part and restored when the hat is removed. Other equipment does not trigger the change.
- The 3D model sources are `assets-source/accessories/cat_hat/ChristmasCat.bbmodel`, `cat_baby.bbmodel`, `wolf.bbmodel` and `wolf_baby.bbmodel`. The item icon and shared texture are stored beside them. The generator builds the Punchy first-person geometry from the adult cat hat group; the hand display transform is scale 0.85, Y +200° and Z +10° for both hands, with no physics or animations.

## Source and generation

- Authoritative Blockbench sources: `assets-source/accessories/cat_hat/`.
- `tools/generate_cat_hat_assets.py` extracts and validates the 7-cube hat hierarchy, exact UV rectangles, entity texture, item icon, item JSON and generated Java ModelPart data for both species and both age variants.
- Generated runtime resources and Java source are written to `src/generated/resources` and `src/generated/java`; do not edit those outputs by hand.

## Current scope and client checks

The item is only allowed on vanilla cats and wolves. It does not replace either animal model, register a second entity, add a crafting recipe or change AI. Other animals remain untouched.

Compilation, asset tests, Preflight and dedicated-server smoke tests do not establish client rendering. In-game checks must use the supplied `docs/client-test-profile.md` baseline, with Fresh Animations v1.11.2 enabled above the winter pack and EMF 3.3.12 / ETF 7.2.7 installed. Verify adult cats, kittens, adult wolves and puppies; wolf ears hidden/restored on equip/removal; head turns and walking/sitting poses; shears removal; save/reload; multiplayer synchronization; Punchy! x Tiny Takeover; Sodium and Iris.
