# Source assets

This directory contains the original inputs used to generate the mod's copied resources.

## Resource pack

- `packs/ChristmasPack_26.3_v3.3.zip` — committed source of truth for copied textures, models and other resource-pack assets. GitHub Actions validates this exact archive and passes it to the resource generators.

## Blockbench projects

- `blockbench/oeoqf.bbmodel` — main wall-mounted garland model and its embedded textures.
- `blockbench/garland_outer_corner.bbmodel` — outer-corner geometry for the same garland block.
- `blockbench/stypenka.bbmodel` and `blockbench/stypenka2.bbmodel` — stair-side and diagonal-pair geometry.
- `blockbench/garlandinair.bbmodel` — garland geometry used when its support position is air.
- No separate half-block garland project is kept: lower-height variants are generated from `oeoqf.bbmodel`.

Generated resources are written to `src/generated/resources` and are not committed.
