# Resource generator

The source pack is downloaded by GitHub Actions from the exact CurseForge file:
- Project ID: 353232
- File ID: 9505866
- File: `ChristmasPack_26.3_v3.3.zip`

The generator is stored compressed as `generate_pack_resources.py.gz` to keep the repository diff compact. The build workflow expands it with gzip, then generates blockstates, models, item definitions, textures, tags, loot tables, language entries and the reversible crafting recipe into `src/generated/resources`.

To run the generator locally, download the exact ZIP from the CurseForge file page, expand the generator, then run:

```bash
gzip -dk tools/generate_pack_resources.py.gz
python3 tools/generate_pack_resources.py --pack /path/to/ChristmasPack_26.3_v3.3.zip --output src/generated/resources
gradle build
```
