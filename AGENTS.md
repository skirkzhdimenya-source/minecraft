# Assistant work rules

These rules apply to every future assistant work session in this repository. Read this file before inspecting, planning, editing, or running anything.

## 20-minute session limit and time tracking

1. At the start of each work session, obtain the current local date/time for Europe/Brussels and record it as the session start.
2. Obtain the current local date/time after each **top-level tool/action batch** and record/check elapsed time. Batch independent GitHub reads and inspections into one `functions.exec` call, then take one timestamp for that batch; do not add a separate clock/API round-trip for every file inside the batch. Check time separately after an edit/commit, CI transition, merge, or publication. Never rely on estimates or the machine's UTC timestamp.
3. A single work session must never exceed 20 minutes from its recorded start. Do not start an action that is likely to run past the limit.
4. At about 17–18 minutes, stop adding scope. Summarize completed work, exact repository commit/workflow state, outstanding checks, and the next concrete step. End the session before 20 minutes. Continue only as a new session with a new start timestamp and a fresh read of this file.
5. Never claim that a check, upload, build, publication, or in-game test succeeded unless its result was actually observed.

## Efficient repository workflow

1. Read this file first, then inspect the current branch/head and only the relevant source files, generators, validators, and documentation.
2. Prefer a small number of batched reads over many serial one-file reads. Avoid repeatedly fetching unchanged files or rechecking the same state without a reason.
3. Inspect the existing implementation and source assets before proposing or changing code. Do not guess Minecraft/Fabric APIs, paths, model behavior, or resource-pack structure.
4. Make the smallest coherent set of edits. Prefer one atomic Git commit for a related change set instead of a chain of tiny commits that starts redundant CI runs.
5. Run the narrowest relevant checks first, then the full CI/build once the changes are ready. Do not poll workflows in rapid loops; check only when a useful interval has passed or when a step transition matters.
6. If a release workflow races with documentation or source commits, reconcile against the current branch and preserve all commits. Never force-push over concurrent work or discard changes to make a build pass.
7. Update release versions, validators, workflow references, README, and implementation-status documentation together when they are affected. Verify the exact produced JAR path and checksum before sharing a download link.
8. Explain important technical decisions in plain Russian, but keep progress messages short and substantive. Do not make the user repeat repository, version, loader, or mod details already known.

## Required fast project workflow

These rules are mandatory for every repository task. The goal is one coherent change, one review, and no leftover branches.

### Start and scope
1. At the start, read `AGENTS.md`, then batch-fetch the current `main` SHA, open PRs, branch names and only the task-relevant files. Do not fetch the same unchanged files repeatedly.
2. Before creating a branch, check whether an open PR or existing branch already represents the same task. Continue that work instead of creating another branch.
3. Create **one task branch only**, from the latest `main`. Never create separate `feature/`, `review/`, `verify/` and `fix/` branches for successive attempts at the same task. Never open a validation-only PR alongside the real implementation PR.
4. Keep the task bounded. Do not add optional modes, model variants, features, version bumps or cleanup unrelated to the user's request.

### Edit and commit
1. Inspect the source of truth and all affected implementation, generator, validator, workflow and documentation files before editing.
2. Prepare the complete change set before committing. Update source, generators, Preflight, version references, README and `docs/implementation-status.md` together whenever they are affected.
3. Make **one atomic commit per coherent task**. Do not call GitHub `update_file` once per file, because each call creates another commit. When using the GitHub API for several files, use Git Trees API to create the changed blobs/tree, create one commit, then advance the task branch ref with an expected-SHA guard. When working locally, stage all related files and make one Git commit.
4. Before CI, review the complete diff and search for stale identifiers and references: old/new JAR names and versions, removed mode/property/model names, generated asset names, Preflight expectations, archive paths and README/docs text. Verify every expected version is consistent. Do not use CI as a substitute for this static review.
5. Keep project knowledge in the right place: durable assistant workflow, user instructions and repository-wide constraints go in this file; feature-specific implementation details, release history, checksums and test outcomes go in `docs/implementation-status.md`. Do not leave a new durable correction only in chat.

### Tests and CI
1. Run cheap local/static checks first (syntax checks, generator/preflight checks and targeted searches), then start the PR CI only after the whole change set is ready.
2. Aim for exactly one PR CI run and, after merge, the one production workflow that publishes the JAR. Do not launch separate PRs or builds just to check intermediate pieces.
3. If CI fails, inspect the failing job log and identify the exact failed assertion/step before editing. Fix the root cause in the same task branch and rerun only failed jobs when GitHub supports it; otherwise allow one fresh PR run. Do not make speculative changes.
4. Do not poll GitHub Actions in rapid loops. Batch run/job/step status reads; normally wait at least 45–60 seconds between status checks unless a known transition is expected. Check again at meaningful stage changes, not every few seconds.
5. Treat PR CI and production CI separately. Verify production run completion, root JAR path and checksum before reporting a release. Automated server success still does not prove client rendering.
6. Do not upload source archives already committed in `assets-source/` or JARs already committed to the repository root as GitHub Actions artifacts. Keep artifact uploads only for genuinely temporary outputs that are not otherwise preserved, with the shortest practical retention. The main build removes existing repository Actions artifacts before building; keep its `actions: write` permission and cleanup utility in sync. Do not confuse artifact storage with the separate GitHub Actions cache quota; preserve useful Gradle caches unless there is a specific reason to clear them.
7. In the pull-request JAR publication step, check `git diff --cached --quiet` before creating a commit. An unchanged JAR is a valid no-op; do not fail the build by attempting an empty commit, and do not stage generated untracked workspace files.

### Pull requests and branch hygiene
1. Keep one PR per task. Include implementation, tests, docs and workflow changes in that PR before merging; avoid follow-up documentation commits after publication.
2. Merge only after required PR checks pass. Use squash merge unless the repository/task explicitly requires another method.
3. Merged task branches must be deleted automatically. `.github/workflows/delete-merged-branch.yml` handles same-repository PRs only after they are merged; it must never delete `main`, fork branches or unmerged PR branches.
4. Never delete or otherwise touch the user's protected shulker work branches unless explicitly instructed: `fix/shulker-body-vertex-scale` and `fix/shulker-sodium-cem-cubes`. Preserve both even if their PRs are closed or unmerged.
4. Never keep abandoned `review/` or `verify/` branches. Do not delete a branch with an open PR or unmerged work without first checking its diff and asking when its purpose is unclear. For old merged branches, verify their PR merge state before deleting; do not use a hard-coded cleanup list tied to an exact commit message.
5. At task completion, check the branch list and open PR list once. Expected state: `main`, plus only genuinely active task branches.

### Record process improvements
When the user corrects a mistake, supplies a durable instruction, or a task reveals a repeatable workflow failure, update this file in the same task. Record the cause and the prevention rule, not a verbatim chat transcript. Do not remove earlier project constraints without confirming that they are obsolete.

### 2026-12-04 process postmortem
- The 2.0.32 correction used multiple one-file commits, had one stale `2.0.31.jar` expectation left in Preflight, and polled CI too frequently. Prevention: atomic multi-file commit, repository-wide stale-reference scan before CI, and batched 45–60 second status checks.
- The previous branch cleanup was gated on one exact commit message, so it was skipped after the actual merge commit had a different message. Prevention: event-driven cleanup on a merged PR, not a commit-message condition or static historical branch list.
- The user explicitly requires durable corrections and working rules to be captured in `AGENTS.md`; apply this throughout future tasks.
- When a feature changes a source-code branch that Preflight guards with exact source-text assertions, update those assertions in the same atomic commit to verify the new behavior. Do not retain obsolete one-line expectations; preserve the adjacent regression assertions and add a focused check for the new branch.
- In `tools/preflight.py`, keep `validate()` and `check_jar()` variable scopes separate. Before adding a packaged-JAR assertion, use the canonical source object already loaded in that function or explicitly load it before the first use; do not rely on a variable assigned later in the function.
- When bumping `release_jar_version`, add the currently published root JAR to the README archive list in the same change: the pull-request build moves that old root JAR into `archive/` when it commits the new production JAR.

## Repository file organization

- Keep repository files organized in topic-specific folders. Put source models, textures and resource packs in `assets-source/`, generators and validators in `tools/`, build output only in its generated/build directories, and project notes in `docs/`.
- Keep the root limited to essential project entry points and configuration (`README.md`, `AGENTS.md`, Gradle files, `.github/`, `src/`, `tools/`, `docs/`, `assets-source/`, `archive/`) plus the newest production JAR. Do not leave loose models, ZIPs, images, logs, dumps or helper scripts in the root; move them into the appropriate existing folder.
- For the wall-mounted garland, keep `oeoqf.bbmodel` as the canonical full main geometry source. Derive lower support-height variants with the generator's coordinate-offset helper; do not reintroduce a duplicate `polyblockinair.bbmodel` source asset. The separate lower extension uses `assets-source/blockbench/prodolzhenie.bbmodel`; its upper partner is `assets-source/blockbench/oeoqfforp.bbmodel`, an exact element-for-element copy of `oeoqf.bbmodel` with only these five lower `light` UUIDs removed: `cd4cd8e5-d7bf-0813-73f4-80fe578099e9`, `eea96ff3-831e-3fdb-36d4-3d5e9aef22d0`, `a992c591-511d-62ba-7c29-37926e6890d9`, `6c0b912d-495a-37d0-7598-e9f4404213c8`, `c1ba5330-4f6f-1931-3093-9734e45bf071`. The two textures must remain byte-identical to the canonical source. The lower block is registered separately as `christmas_garland_continuation`, placed strictly below a compatible normal garland, and inherits its facing/support offset. Reuse the existing `PAIR_UP` state flag as the continuation visual sentinel only when no diagonal pair exists; do not add another boolean property or widen `MODE`.
- Keep all Blockbench source models under `assets-source/blockbench/`; never leave a source model loose in the repository root. The dual-mount garland source is `assets-source/blockbench/stikblockov.bbmodel` and must remain the exact combined 115-cube model, including its 56 per-element quarter-turn rotations and original shared textures. A continuation model with an `inair` suffix keeps the original continuation geometry and adds rear-facing light cubes; select it only while the mounting position behind the continuation (`pos.relative(facing.getOpposite())`) is air, and switch back to the original model when that position is occupied. This uses the existing continuation block and item, not an additional registry entry.
- When converting Java Blockbench cube rotations, do not trust an invalid or stale `rotation_axis` field. For a three-value `rotation` vector, preserve all X/Y/Z components in the Minecraft 26.3 model JSON `x`/`y`/`z` fields; only use the legacy `axis`/`angle` form for a scalar rotation with an explicit valid `x`, `y`, or `z` axis. Blockbench derives a cube's principal axis from the first non-zero rotation-vector component.
- The garland dual-mount behavior uses the existing `christmas_garland` block/item only: a second placement of the same item on a perpendicular horizontal face of the occupied garland cell adds the second mount in that same cell. The generated `christmas_garland_dual` model is selected by structural `mode=9`; it must never be added to the manual empty-hand cycling sequence or introduce a new registry ID.
- Keep outer-corner connectors as independent multipart overlays rather than restricting them to a subset of main models. Automatic/manual `stypenka` and `stypenka2` variants must retain corners, and matching/refresh logic must recognize both facing directions and both support blocks of a `mode=9` dual mount.
- There must be exactly one corner overlay per physical garland joint, never one per participating block. Determine the joint from the two facing-side model endpoints (including their endpoint-specific vertical ranges), assign one canonical owner, and offset that owner's corner to its endpoint height. A neighbor one block above may connect through its lower model endpoint only when the endpoint profiles actually meet.
- When comparing a neighbor endpoint, never trust cached `DIAGONAL_PAIR`, `STAIR_SIDE`, `SLAB_SUPPORT`, or other derived blockstate flags. Recompute that neighbor's structural profile from its current mode/facing and support blocks before reading endpoint bounds; otherwise a one-pass refresh can depend on which block was updated first.
- Remember `getStateForPlacement()` runs before the new garland is written into the world. In `setPlacedBy()`, re-read the placed block from the level and recompute its own derived state after placement before refreshing neighboring garlands; otherwise its own corner can be calculated against neighbors that have not yet seen it.

## Project-specific constraints

- Target: Minecraft Java 26.3, Fabric Loader 0.20.1+, Fabric API 0.168.0+26.3. The user uses Sodium, Iris, and EMF.
- Treat the committed `assets-source/packs/ChristmasPack_26.3_v3.3.zip` as the source of truth for copied textures and models. Inspect the actual source assets before adjusting generated geometry or UVs. The GUI theme copies `assets/minecraft/textures/gui/title/**`, `assets/minecraft/textures/gui/sprites/widget/**`, all HUD and social-interaction sprites, and four selected top-level GUI background/divider PNGs; preserve `.mcmeta` metadata. The same generator adds the three selected paintings as separate data-driven variants and appends the pack's splash text to vanilla after loading.
- Do not change the main Christmas garland model, its original textures, LabPBR map, placed-world geometry, or lighting while working on unrelated blocks/items. The user explicitly asked to put the garland aside unless they reopen that task.
- Preserve registry identities and backwards compatibility. Do not add a separate block/item/registry entry for a visual overlay unless explicitly requested.
- Christmas mob copies use distinct `christmas_leaves:christmas_*` EntityType IDs, vanilla mob classes/AI/attributes and mod-namespaced textures. Register separate mod-namespaced model layers for CEM so overrides never leak onto vanilla entities. ETF random files mirror their texture paths under `assets/christmas_leaves/optifine/random/entity/**`. Reuse vanilla mob loot tables. Natural spawning is opt-in and must follow the exact biome/chance rules requested for that feature; when not requested, use spawn eggs and commands only.
- Only the four mob CEM files in ChristmasPack (bee, creeper, iron_golem, shulker) may be copied as mob models. Exclude `head_creeper.jem` and `shulker_box.jem`; keep deferred `emissive.properties` untouched.
- Keep vanilla and Christmas copies independent: custom renderers/mixins must fall back to vanilla behavior for original blocks/items. A mixin targeting a vanilla base class must return without cancellation for vanilla instances, and must delegate to the target method (for example through `@Invoker`) rather than duplicating logic that another mod may modify.
- Preserve existing recipe distinctions. In particular, keep the 144 explicit one-to-one transmutation recipes, the 24 flower recipes, and the snowball ingredient on forward conversions that would otherwise collide with vanilla single-item recipes.

### Pig model UV compatibility (2026-12-05)
- The committed ChristmasPack pig texture is 64x32. Minecraft 26.3 `PigModel.createBodyLayer()` declares a 64x64 atlas because `ColdPigModel` adds extra body geometry using the lower half. Keep the source pig PNG byte-identical and create a Christmas pig model layer from `PigModel.createBasePigModel(...)` with atlas size 64x32. Apply `PigModel.BABY_TRANSFORMER` for the baby layer, and map both `PigVariant.ModelType.NORMAL` and `COLD` to this model. Do not use `ColdPigModel` or `BabyPigModel` with this legacy texture.
- Fresh Animations is committed at `assets-source/packs/FreshAnimations_v1.11.2_26.1+.zip`. For Christmas pigs, generate `assets/christmas_leaves/optifine/cem/pig.jem`, `pig_animations.jpm`, and `pig.properties`; preserve the source CEM `part` IDs (`leg1..leg4`) and change only adult `pig.jem.textureSize` to `[64,32]`. The optional `ChristmasPigEmfModelMappingMixin` aliases only `christmas_leaves:pig` to EMF's built-in `pig` CEM part map; do not hand-remap the four pig legs in the JSON. Do not copy Fresh Animations' `pig_baby.jem`: it uses a 32x32 baby texture atlas and is incompatible with the Christmas 64x32 skin. The custom baby layer keeps vanilla `PigModel` animation. Keep all original Christmas pig texture pixels untouched.
- A successful compile, resource preflight, or dedicated-server smoke test does not prove client rendering. Clearly separate automated checks from in-game visual/interaction tests.

### Dual-mount garland note (2026-12-04)
- The user requested vine-like placement: first mount, then same item on a perpendicular horizontal face of the occupied cell; both runs stay in one block and use the exact combined model. Preserve the two protected shulker branches.

### Release version consistency lesson (2026-12-04)
- On every release version bump, search the entire repository for the previous exact version, especially `tools/preflight.py` JAR filename assertions, workflow artifact names, Gradle properties, README and implementation-status docs. The generated filename, Preflight expectation and workflow publication path must all agree before CI.

## Handoff format when ending a session

Record:
- session start and end timestamps (Europe/Brussels) and elapsed time;
- changes completed, with paths and commit SHA;
- build/workflow run and its actual status;
- tests that passed and tests not yet performed;
- exact next step.

Do not exceed the 20-minute session limit to finish documentation or to obtain one more status check.


### 2026-12-05 garland update-order correction
- The 2.0.35 endpoint comparison read the neighbor's persisted derived flags (`DIAGONAL_PAIR`, `STAIR_SIDE`, etc.) while another garland could still hold an older blockstate. Because neighbor refresh is a single pass, endpoint selection could vary with notification/placement order and leave one side stale.
- Prevention: derive a neighbor's structural state from its current support, facing and mode immediately before calculating its endpoint profile. Do not let endpoint matching depend on another block's cached derived flags. Also recalculate the newly placed block itself in `setPlacedBy()`, because `getStateForPlacement()` runs before it is present in the world. Keep the final one-corner canonical-owner rule unchanged.


### 2026-12-05 garland refresh propagation correction
- A one-ring neighbor refresh is insufficient when placing a third garland changes an existing neighbor's automatic endpoint model (`DIAGONAL_PAIR`/`STAIR_SIDE`). That neighbor can change its endpoint height and invalidate a farther join, while the farther garland retains a stale corner flag.
- Prevention: when a garland's derived state changes during neighbor refresh, enqueue the garlands around its own support positions and continue until no further derived states change. Recompute the newly placed block itself before starting this propagation. Preserve one canonical corner owner per physical joint.

- Any change to a garland's `MODE` through manual right-click cycling must also recompute that block's derived state and propagate the refresh to nearby dependent garlands; changing the selected model changes endpoint geometry even when support and facing remain the same.


### 2026-12-05 dual-mount secondary-arm corner correction
- In `MODE_DUAL`, `getMountFacings()` yields the primary facing and its clockwise perpendicular facing. Corner checks must be run independently for both mount facings, using each mount's own `getSupportPos()` and endpoint-start/end orientation.
- The secondary mount needs its own two corner flags and multipart overlays rotated by +90° relative to the primary facing. Reuse the existing `PAIR_UP` and `PAIR_REVERSED` state properties as the secondary corner flags only in `MODE_DUAL`; do not add more BooleanProperties, because that multiplies the eager blockstate combinations. For non-dual modes, preserve their original diagonal-pair meaning.
- Regression example: dual garland at `(-1360, 63, 1082)`, facing east, mode 9; ordinary neighbor at `(-1359, 63, 1081)`, facing east, mode 0. The secondary south-facing mount support and the ordinary neighbor's west-facing support are both `(-1360, 63, 1081)`. The secondary mount must own the single corner at this shared support when its endpoint profiles meet.


### 2026-12-05 automatic two-vodnoi garland model
- The `2vodnoi.bbmodel` source belongs at `assets-source/blockbench/2vodnoi.bbmodel`; do not leave it loose in repository root. It uses the stypenka2 base and LabPBR textures byte-for-byte. Its 64 `[180,0,180]` elements are single-axis 180° Y rotations in generated Java block models, with UVs preserved.
- Automatic 2vodnoi requires exactly four valid diagonal endpoint candidates: clockwise and counter-clockwise sides of the primary facing, each at vertical offsets -1 and +1. Support two geometries: (1) the original perpendicular-facing/shared-support case, where neighbor and target backing support X/Z match; and (2) the same-facing case, where the neighbor is at `pos.relative(side).above(verticalOffset)` around the target block and the backing support X/Z do not match. Only use this second path when the target or neighbor is `MODE_TWO_VODNOI_AUTO`/`MODE_TWO_VODNOI_MANUAL`; check actual facing-side endpoint profiles and symmetric world-height interval overlap, never occupied positions alone. A lower stypenka counts only if its upper end meets the target; reversed/upper stypenka2 counts only if its corresponding end profile meets.
- Keep automatic and manual 2vodnoi modes separate. Automatic mode may revert when any one of the four joints disappears. Manual 2vodnoi stays selected regardless of neighbor count and remains reachable/escapable through the right-click cycle. Preserve mode=9 dual-mount and its secondary corner flags.

- The 2vodnoi auto-detection must compare endpoint interval overlap symmetrically in both height directions because it only decides whether a geometric neighbor exists. The visible single-corner path must retain the existing asymmetric endpoint-top/canonical-owner rule so one physical join still gets exactly one overlay. Keep these two semantics separate through `enforceCanonicalOwner`.

- In `MODE_TWO_VODNOI_AUTO` and `MODE_TWO_VODNOI_MANUAL`, `PAIR_UP` and `PAIR_REVERSED` are independent lower-strand corner flags, not diagonal-pair flags and not secondary-mount flags. Generate their overlays with the `corner_offset_15_75` and reversed counterpart models on every facing; keep `MODE_DUAL` mode=9's pair flags and +90° overlays separate.


### 2026-12-05 same-facing diagonal 2vodnoi layout
- The four-diagonal auto-2vodnoi matcher must support both the original shared-support/perpendicular-facing topology and the additional same-facing topology around the target block. In the latter, read the neighbor at `pos.relative(side).above(verticalOffset)` with matching `mountFacing`; `verticalOffset` must be exactly `-1` or `+1` (reject `0`), and do not require equal backing-support X/Z, because the user's confirmed fixture places all four neighbors at `z=1081` with `facing north` around the center `(-1392, 64, 1081)`.
- Exact fixture: east-lower `(-1391,63,1081)` mode 5 or 7; west-lower `(-1393,63,1081)` mode 6 or 8; west-upper `(-1393,65,1081)` mode 7; east-upper `(-1391,65,1081)` mode 8. The center must select automatic 2vodnoi only after all four endpoint-profile overlaps are valid.
- Use the same parallel-diagonal endpoint test for the visible corner-profile path, with the existing asymmetric/canonical owner rule, so each physical join still receives one corner. Keep the shared-support path intact for the earlier NORTH stypenka + WEST stypenka2 example.


### 2026-12-05 one-upper-branch 2vodnoiforstairs model
- Keep the source at `assets-source/blockbench/2vodnoiforstairs.bbmodel`, never loose in repository root. The Blockbench source has 103 elements: 66 normal + 37 `[180,0,180]` mirrored elements; it reuses stypenka2 base and LabPBR textures byte-for-byte. Generate both normal and Z-reversed models, and when reversing an element with Y rotation also mirror the rotation origin's Z coordinate (`16 - originZ`).
- Modes 12/13 are automatic normal/reversed one-upper-strand 2vodnoiforstairs; modes 14/15 are their manual equivalents. Keep existing 2vodnoi modes 10/11 and dual mode 9 unchanged. Full 2vodnoi wins when all four diagonals connect; otherwise 2vodnoiforstairs requires both lower diagonal neighbors and only the high endpoint on one upper side. Normal has its high branch on counter-clockwise/start; reversed has it on clockwise/end. The other upper side has only a low profile and must not be accepted as a second high connection.
- The three visible joins are distinct: upper high-profile corner uses the full-height normal/reversed corner overlay; the two lower joins use `PAIR_UP`/`PAIR_REVERSED` and the `corner_offset_15_75` normal/reversed overlays. Preserve the single canonical owner rule. Manual modes 14/15 remain selectable through right-click and do not auto-revert when neighbors change.
- Preflight must validate model counts, endpoint profile asymmetry, both orientations, all four `facing` blockstate entries, lower-left + lower-right + one-upper endpoint interval overlaps, non-overlap on the opposite upper side, three independent corner overlays, and the same behavior inside the packaged JAR.


### 2026-12-05 Christmas mob spawn rules
- In the winter biome whitelist, selected vanilla Pig/Bee/Creeper/Enderman/Witch spawn candidates become their Christmas copies 70% of the time and remain vanilla 30% of the time. In all other biomes, every already-eligible vanilla Pig/Bee/Creeper/Enderman/Witch/Slime candidate uses a 50/50 substitution. Never add a mob to a biome where its vanilla counterpart is not an eligible spawn candidate. Do not double existing candidate weights or replace complete biome spawn lists. Preserve the existing small-weight addition for missing base candidates in the winter list/swamp; copy each vanilla SpawnPlacements data entry to its Christmas EntityType so position rules remain identical.
- The winter biome whitelist for the 70/30 rate is snowy_plains, ice_spikes, snowy_taiga, grove, snowy_slopes, frozen_peaks, jagged_peaks, frozen_river, snowy_beach, frozen_ocean and deep_frozen_ocean. Only add a missing base Slime candidate in minecraft:swamp; do not broaden other biome candidate lists.
- Villager-spawned iron golems use 70% Christmas / 30% vanilla in the winter whitelist and 50% / 50% in all other biomes. Do not change village spawn thresholds or the vanilla village-spawn algorithm.
- The hand-built Christmas iron golem requires the vanilla pumpkin + three middle iron blocks + bottom-center iron block, plus at least one SNOW_BLOCK at either bottom-side position. Standard 4-iron construction without side snow remains vanilla. The side snow blocks are consumed with the pattern.

### 2026-12-05 village golem Mixin target correction
- In Minecraft 26.3, `Villager.spawnGolemIfNeeded` delegates the spawn attempt to `SpawnUtil.trySpawnMob(EntityType, EntitySpawnReason, ServerLevel, BlockPos, int, int, int, SpawnUtil.Strategy, boolean)`. Replace only argument 0 (`EntityType`) with `@ModifyArg`; preserve all remaining vanilla arguments and the full vanilla spawning algorithm.
- Do not redirect `EntityType.create(Level, EntitySpawnReason)` inside `spawnGolemIfNeeded`; that invocation is not present in the 26.3 method and causes a critical Mixin failure during server startup. Require a dedicated-server smoke test after changing this target.


### 2026-12-05 duplicate creative-tab item correction
- The existing cloned `slime_spawn_egg` is registered by `ModItems` as `christmas_slime_spawn_egg`, with its spawn-egg type set to `ModChristmasMobs.SLIME`, and is already inserted into `ModItems.ITEMS`. Do not add that same Item object to `ITEMS` again under a `christmas_slime_spawn_egg` alias from `ChristmasMobSpawnEggs`: `ModCreativeTab` iterates map values and Minecraft throws when the same ItemStack is accepted twice. Keep one map entry per registered item and retain the specific Preflight regression assertion.


### 2026-12-05 namespaced CEM part mapping correction
- EMF resolves vanilla OptiFine part-name maps by model ID. A separate mod-namespaced model layer produces a namespaced map key (for example christmas_leaves:bee) rather than the vanilla key (bee), so copying a vanilla .jem unchanged can leave OptiFine part identifiers unmapped. For isolated custom model layers, normalize only the generated models[*].part identifiers to the actual vanilla ModelPart child names; never reuse the minecraft layer namespace, and validate that every non-part source field is identical.

### User's Minecraft 26.3 client reproduction profile
- The following is the exact client mod list supplied by the user on 2026-12-05 for reproducing the Christmas mob / spawn-egg rendering report. It describes the baseline with christmas-collection-2.0.46.jar; replace that one JAR with the candidate release when testing it, without silently dropping the other listed mods.

```text
appleskin-fabric-mc26.3-3.0.10.jar
audioplayer-fabric-2.5.2+26.3.jar
christmas-collection-2.0.46.jar
clientcommands-2.16.4.jar
cloth-config-fabric-26.3.159.jar
Configured-mc26.3-v1.9.8.jar
continuity-3.0.1+26.3.jar
CreativeCore_FABRIC_v2.14.24_mc26.3.jar
cristellib-fabric-26.3-3.1.13.jar
e4mc-fabric-6.2.3-modern.jar
e4mc-voice-bridge-1.2.0+26.3.jar
entity_model_features-3.3.12-26.3-fabric.jar
entity_texture_features-7.2.7-26.3-fabric.jar
fabric-api-0.168.0+26.3.jar
fabric-language-kotlin-1.14.2+kotlin.2.4.21.jar
ferritecore-9.0.0-fabric.jar
framework-fabric-26.3-0.13.27.jar
fwa+26.3-1.3.4.jar
fzzy_config-0.7.7+fix3+26.3.jar
geckolib-fabric-26.3-5.5.7.jar
ImmediatelyFast-Fabric-1.17.1+26.3.jar
iris-fabric-1.11.7+mc26.3.jar
ItemPhysic_FABRIC_v1.8.18_mc26.3.jar
Jade-mc26.3-Fabric-26.3.5.jar
jei-26.3-fabric-31.14.0.72.jar
journeymap-fabric-26.3-6.0.10.jar
Kiwi-mc26.3-Fabric-26.3.1.jar
lambdynamiclights-4.13.0+26.3.jar
libjf-26.3.1.jar
litematica-fabric-26.3-0.29.1.jar
lithium-fabric-0.26.3+mc26.3.jar
macos-input-fixes-1.16.jar
malilib-fabric-26.3-0.30.2.jar
mcw-holidays-1.1.3-mc26.3fabric.jar
mezz_config-26.3-fabric-0.7.1.jar
modmenu-21.0.0.jar
moreculling-fabric-26.3-1.9.1.jar
NaturesCompass-26.3-2.5.1-fabric.jar
notenoughanimations-fabric-1.12.7-mc26.3.jar
placeholder-api-3.2.0+26.3.jar
punchy_puppies-2.0.5-fabric-26.3.jar
punchy-3.2a-fabric-26.3.jar
reeses-sodium-options-fabric-2.2.5+mc26.3.jar
respackopts-26.3.0.jar
shulkerboxtooltip-fabric-5.4.3+26.3.jar
SnowRealMagic-mc26.3-Fabric-26.3.1.jar
sodium-extra-fabric-0.9.5+mc26.3.jar
sodium-fabric-0.9.2+mc26.3.jar
SubtleEffects-fabric-26.3-1.15.1-hotfix.1.jar
voicechat-fabric-2.6.27+26.3.jar
wadvanced-xray-fabric-26.3.0.4.jar
wfreecam-fabric-1.5.1+mc26.3.jar
WI-Zoom-1.7-MC26.3.jar
worldedit-mod-7.4.6.jar
```
- Enabled resource packs: Fresh Animations and the user's winter/Christmas resource pack (exact ZIP/version not specified). Keep Sodium, Iris, EMF, ETF, Fresh Animations and the winter/Christmas pack enabled for the primary client reproduction; run controlled isolation only as a diagnostic after the code/resource checks, not as the default workaround.

### 2026-12-06 user communication preference
- The user wants normal, useful completion reports in this chat, as before: summarize what changed, what was checked, the outcome of each relevant check, and provide links to commits/builds/files when available. Do not replace these reports with only "Готово".
- The user's complaint about receiving a "письмо" referred to an actual email notification sent to their email inbox, not to the in-chat completion report. Do not send email notifications or email messages; communicate in this chat.
- Do not claim completion until the work is actually finished and verified.

### 2026-12-06 Christmas mob CEM head-decoration anchoring
- The source Christmas iron-golem and creeper heads and Fresh Animations `head2` use different local box Y ranges. Do not preserve a decoration's absolute root-space Y when moving it from the source head to Fresh Animations `head2`; that can embed the hat/bone into the replacement head geometry.
- For each attached decoration, preserve its vertical offset from the source head's maximum box Y edge: `newDecorationY = oldDecorationY + freshHeadMaxBoxY - christmasHeadMaxBoxY`. Compute each maximum from the root part's own `boxes[*].coordinates[1] + coordinates[4]`; do not include child decoration geometry in the head edge.
- With the committed source assets this yields golem hat Y=6 (source head edge 43, Fresh head2 edge 10), creeper hat Y=5 and bone Y=-0.75 (source head edge 26, Fresh head2 edge 8). Apply the same anchoring to `creeper_charge.jem`. Keep the existing X/Z body/head pivot adjustment, CEM part IDs, decoration submodels, and Fresh Animations animation files unchanged.
- Preflight must verify that each decoration retains the same offset from the upper head-geometry edge in source and generated CEM, and repeat the check against the packaged JAR. Client rendering with EMF/ETF and Fresh Animations still requires an in-game visual check.


### 2026-12-06 natural-spawn candidate validation correction
- Never replace a selected `SpawnerData` in the RETURN hook of `NaturalSpawner.getRandomSpawnMobAt`. Minecraft 26.3 validates that the selected record is still present in the `NaturalSpawner.mobsAt` candidate list for that exact position; a post-selection Christmas record is not in that list and is rejected. Add vanilla and Christmas records to the returned `WeightedList` before selection, then split each eligible entry's original weight: 3:7 in the cold whitelist and 5:5 elsewhere. Scale every list entry by the same factor of 10 so non-target mob probabilities remain unchanged; preserve each original count provider.
- Never add Bee with `addIfMissing` to winter biome natural-spawn candidates. Bees are associated with bee nests rather than being a standalone winter-biome spawn candidate. Keep the Christmas Bee available through its spawn egg; only split a Bee entry if a vanilla Bee candidate is already present in the list from an explicit data/mod source.
- Preflight must protect against both regressions: no post-selection species substitution and no artificial winter Bee candidate.


### 2026-12-06 stypenka continuation model and selection outline
- Keep both new Blockbench sources in `assets-source/blockbench/`: replace `stypenka.bbmodel` with the newly supplied version and store `stypenkaprodolzhenie.bbmodel` beside it. Do not leave either in the repository root.
- Keep `stypenka.bbmodel`, `stypenkaforp.bbmodel`, and `stypenkaprodolzhenie.bbmodel` under `assets-source/blockbench/`; never leave a `.bbmodel` loose in the repository root. `stypenkaforp.bbmodel` is an exact element-for-element copy of `stypenka.bbmodel` with only these four lower light UUIDs removed: `770b9a83-0f81-b006-ad15-07159ebbef61`, `c22f2999-2050-293c-7052-68574ba896d6`, `df7d6da3-01ea-b253-17ca-7626cf71b0a3`, `2eb7f0be-8b5e-8b6b-2917-821e717c6fc9`. All remaining 59 elements and both embedded texture maps must remain identical.
- When the existing `PAIR_UP` continuation sentinel is true for an automatic or manual stypenka stair in either downhill direction, select the shortened upper parent model generated from `stypenkaforp.bbmodel`; do not suppress the upper parent entirely. With no continuation, use the full `stypenka` model. Keep corner overlays independent.
- `stypenkaprodolzhenie.bbmodel` supplies the model for the already-existing `christmas_garland_continuation` block only when its upper `christmas_garland` parent resolves to stypenka, whether automatic or manual and in either direction. Use existing continuation `offset` values 3/4 for normal/reversed models. It is not a new block/item/registry object.
- The continuation block selection outline must call the exact same facing-aligned 2px garland shape helper as the parent. Select the full-height stair shape only for the stypenka continuation offsets. Do not replace it with a full-cube outline or introduce another state property / expand `MODE`.
- Nudge only the continuation item's GUI translation by `[1,-1,0]` (right and down); keep the GUI rotation and scale, and keep the normal garland item transform untouched.


### 2026-12-06 stypenka continuation with diagonal neighbor
- Manual MODE_STAIR / MODE_STAIR_REVERSED (5/6) remain valid parents for the existing continuation block even when DIAGONAL_PAIR is true. In supportsContinuation, recognize those explicit manual stypenka modes before applying the general diagonal-pair rejection; keep that rejection for other modes.
- Once the continuation exists below a manual stypenka, the existing PAIR_UP flag selects the shortened stypenkaforp parent model. Do not add a BooleanProperty, registry entry or MODE value. Preflight must assert the condition order so a broad diagonal-pair guard cannot regress ahead of the manual stair-mode allowance.
- The replacement stypenka.bbmodel and stypenkaforp.bbmodel are the new user-supplied pair: the same light element (79571218-ff86-a7a9-5b22-2e453bf69a92) has its X bounds shifted by 0.25 in both files; after removing the four approved lower lights from the full model, the remaining elements and both texture maps must still exactly equal the shortened source.


### 2026-12-06 stypenka2 continuation
- Keep the user-supplied `stypenka2forp.bbmodel` and `stypenka2prodolzhenie.bbmodel` under `assets-source/blockbench/`; never leave either loose in the repository root.
- `stypenka2forp.bbmodel` must be an exact copy of `stypenka2.bbmodel` with only these four lower light elements removed: `28ddd719-1f74-aaff-bef2-5791288068d7`, `e6874160-31a4-21aa-4c61-57df032e28ba`, `5e3d55be-4d75-78c7-4a8f-c2ad0f33230d`, `ca88c936-011a-2380-cdf7-936e0c67c1d6`. Preserve the other 81 elements and both embedded texture maps exactly.
- Use the existing `christmas_garland_continuation` block only. Use `offset=5` for normal stypenka2 continuation and `offset=6` for reversed; preserve the existing stypenka offsets 3/4. Do not add a registry object, block, item, boolean property or `MODE` value.
- Manual modes 7/8 and the automatic diagonal-pair stypenka2 state (`MODE_AUTO` with `DIAGONAL_PAIR`, no slab/trapdoor support) may accept the continuation. Check these explicit parent cases before the generic diagonal-pair rejection.
- When these parent cases are present, `PAIR_UP` is a continuation sentinel, not a diagonal-neighbor direction flag: set it true only if the existing continuation block is directly below. Keep `PAIR_REVERSED`, `OUTER_CORNER` and `OUTER_CORNER_REVERSED` for their independent orientation/corner roles. Select the corresponding shortened `stypenka2forp` parent only when that sentinel is true.
- The continuation outline must continue to call the shared facing-aligned 2px garland shape helper. Treat offsets 3–6 as full-height stair shapes without replacing the shape with a full cube.
