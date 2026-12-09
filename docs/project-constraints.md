# Shared project constraints

## Repository organization

- Keep repository files organized in topic-specific folders. Put source models, textures and resource packs in `assets-source/`, generators and validators in `tools/`, build output only in its generated/build directories, and project notes in `docs/`.
- Keep the root limited to essential project entry points and configuration (`README.md`, `AGENTS.md`, Gradle files, `.github/`, `src/`, `tools/`, `docs/`, `assets-source/`, `archive/`) plus the newest production JAR. Do not leave loose models, ZIPs, images, logs, dumps or helper scripts in the root; move them into the appropriate existing folder.

## Target and canonical sources

- Target: Minecraft Java 26.3, Fabric Loader 0.20.1+, Fabric API 0.168.0+26.3. The user uses Sodium, Iris, and EMF.
- Treat the committed `assets-source/packs/ChristmasPack_26.3_v3.3.zip` as the source of truth for copied textures and models. Inspect the actual source assets before adjusting generated geometry or UVs. The GUI theme copies `assets/minecraft/textures/gui/title/**`, `assets/minecraft/textures/gui/sprites/widget/**`, all HUD and social-interaction sprites, and four selected top-level GUI background/divider PNGs; preserve `.mcmeta` metadata. The same generator adds the three selected paintings as separate data-driven variants and appends the pack's splash text to vanilla after loading.

## Compatibility and data invariants

- Preserve registry identities and backwards compatibility. Do not add a separate block/item/registry entry for a visual overlay unless explicitly requested.
- Keep vanilla and Christmas copies independent: custom renderers/mixins must fall back to vanilla behavior for original blocks/items. A mixin targeting a vanilla base class must return without cancellation for vanilla instances, and must delegate to the target method (for example through `@Invoker`) rather than duplicating logic that another mod may modify.
- Preserve existing recipe distinctions. In particular, keep the 144 explicit one-to-one transmutation recipes, the 24 flower recipes, and the snowball ingredient on forward conversions that would otherwise collide with vanilla single-item recipes.

## Verification boundary

- Successful compilation, resource validation, and dedicated-server smoke tests prove those checks only. They do not prove rendering or interactions in the Minecraft client. Keep client verification explicit in reports.
