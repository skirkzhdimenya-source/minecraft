# Assistant work rules

These rules apply to every future assistant work session in this repository. Read this file before inspecting, planning, editing, or running anything.

## 20-minute session limit and time tracking

1. At the start of each work session, obtain the current local date/time for Europe/Brussels and record it as the session start.
2. Immediately after **every tool/action step** (GitHub read/write, shell or build command, file inspection, workflow check, download, and so on), obtain the current local date/time again and record/check elapsed time. Do not rely on estimates or the machine's UTC timestamp.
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

## Repository file organization

- Keep repository files organized in topic-specific folders. Put source models, textures and resource packs in `assets-source/`, generators and validators in `tools/`, build output only in its generated/build directories, and project notes in `docs/`.
- Keep the root limited to essential project entry points and configuration (`README.md`, `AGENTS.md`, Gradle files, `.github/`, `src/`, `tools/`, `docs/`, `assets-source/`, `archive/`) plus the newest production JAR. Do not leave loose models, ZIPs, images, logs, dumps or helper scripts in the root; move them into the appropriate existing folder.
- For the wall-mounted garland, keep `oeoqf.bbmodel` as the sole main geometry source. Derive lower support-height variants with the generator's coordinate-offset helper; do not reintroduce a duplicate `polyblockinair.bbmodel` source asset.

## Project-specific constraints

- Target: Minecraft Java 26.3, Fabric Loader 0.20.1+, Fabric API 0.166.0+26.3. The user uses Sodium, Iris, and EMF.
- Treat the committed `assets-source/packs/ChristmasPack_26.3_v3.3.zip` as the source of truth for copied textures and models. Inspect the actual source assets before adjusting generated geometry or UVs.
- Do not change the main Christmas garland model, its original textures, LabPBR map, placed-world geometry, or lighting while working on unrelated blocks/items. The user explicitly asked to put the garland aside unless they reopen that task.
- Preserve registry identities and backwards compatibility. Do not add a separate block/item/registry entry for a visual overlay unless explicitly requested.
- Keep vanilla and Christmas copies independent: custom renderers/mixins must fall back to vanilla behavior for original blocks/items.
- Preserve existing recipe distinctions. In particular, keep the 144 explicit one-to-one transmutation recipes, the 24 flower recipes, and the snowball ingredient on forward conversions that would otherwise collide with vanilla single-item recipes.
- A successful compile, resource preflight, or dedicated-server smoke test does not prove client rendering. Clearly separate automated checks from in-game visual/interaction tests.

## Handoff format when ending a session

Record:
- session start and end timestamps (Europe/Brussels) and elapsed time;
- changes completed, with paths and commit SHA;
- build/workflow run and its actual status;
- tests that passed and tests not yet performed;
- exact next step.

Do not exceed the 20-minute session limit to finish documentation or to obtain one more status check.
