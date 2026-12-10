# Assistant work rules

This is the short entry point for repository work. Read it at the start of each task, then open only the topic documents relevant to that task.

## Project baseline

- Target: Minecraft Java 26.3, Fabric Loader 0.20.1+, Fabric API 0.168.0+26.3, Java 25. The authoritative dependency versions are in `gradle.properties`.
- Canonical source pack: `assets-source/packs/ChristmasPack_26.3_v3.3.zip`. Inspect the actual source assets before changing copied textures, models, or UVs.
- Preserve existing registry IDs, namespaces, save compatibility, vanilla behavior, and unrelated features.
- The user tests with Sodium, Iris, EMF, ETF and Fresh Animations. Do not treat server tests as proof of client rendering.
- Read `docs/project-constraints.md` for shared constraints. Read `docs/garland-engineering.md` or `docs/christmas-mobs.md` only when the task touches those systems. The supplied client baseline is in `docs/client-test-profile.md`.

## Task workflow

1. Check the current `main` SHA, open PRs, branch names, and whether an existing branch already represents the task.
2. Create one task branch from the latest `main` and one PR. Do not create parallel review/verify branches for the same task.
3. Inspect the actual implementation, generators, validators, relevant assets, and documentation before editing. Keep the change bounded to the request.
4. Prepare all related changes together and create one atomic commit. When using the GitHub API, create blobs and one Git tree/commit; do not make a separate commit per file.
5. Review the complete diff and search for stale names, paths, versions, registry IDs, generated resources, README links, and Preflight expectations before CI.
6. Run narrow static checks first, then PR CI. Merge only after required checks pass; verify the production workflow after merge. Do not poll CI repeatedly in rapid loops.
7. Preserve concurrent commits. Never force-push over work or discard changes to make a build pass.
8. Report in Russian what changed and which checks actually passed. Never claim a build, publication, or in-game test succeeded unless its result was observed. Do not send email notifications; provide useful completion reports and links in chat.

## Build and release rules

- Keep the current production JAR in the root plus up to 10 newest previous JARs in `archive/`. Compare numeric version components, not plain text. The same retention script must run in both production and PR JAR-publication paths.
- Do not upload source archives already committed in `assets-source/` or final JARs already committed to the repository as Actions artifacts. Upload only genuinely temporary outputs, with short retention. Keep useful Gradle caches; artifact storage and cache storage are separate.
- Keep the Actions artifact cleanup utility and its `actions: write` permission synchronized. Do not remove useful caches as a substitute for artifact cleanup.
- JAR publication must stage only versioned root/archive JARs and skip an empty commit when the built JAR is unchanged.
- Increment `release_jar_version` exactly once for each distinct JAR handed to the user for an in-client test. Finish source changes and all available automated checks first; then bump the version, publish the candidate to GitHub, and provide that exact JAR. Internal edits and CI rebuilds before handoff do not consume a version. If the user finds a client-side defect, fix it first and increment once for the next client-test candidate.

## Branch safety

- Merged same-repository task branches may be deleted only after their PR is confirmed merged. Never delete `main`, fork branches, branches for open/unmerged PRs, or unclear work.
- Never delete or otherwise modify these protected user branches unless the user explicitly instructs it: `fix/shulker-body-vertex-scale` and `fix/shulker-sodium-cem-cubes`. The branch-cleanup workflow must exclude them in its job condition and have a defensive shell guard.
- Do not keep abandoned `review/` or `verify/` branches. Do not use hard-coded commit-message cleanup gates or historical deletion lists.

## Knowledge and documentation

- Keep this file limited to repository-wide workflow, safety, and release rules. Put implementation details and durable technical corrections in the relevant `docs/` reference, not in this file.
- Update this file only when a repository-wide working rule changes. Update topic documentation when a technical implementation rule changes.
- For release-version changes, check Gradle properties, the build workflow, Preflight, README download links, and implementation-status notes together.

## Session handoff

For longer tasks, work in roughly 20-minute sessions. Before stopping, record the Europe/Brussels start/end time, changed paths and commit SHA, actual workflow/build status, passed and unperformed tests, and the next concrete step.
