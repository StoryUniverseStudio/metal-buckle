# Metal buckle

An adjustable forged buckle for Blender, for belts, saddles, harness and bags.

![Five buckles made from the same model](images/shapes.jpg)

- **It works:** the tongue is curled round the frame, and lifts
- **Any size:** set the strap's width, and the frame fits it
- **Forged by hand:** uneven, dented and worn
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The adjustable file links to [Metal bar](https://github.com/StoryUniverseStudio/metal-bar). This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/metal-buckle
python3 asset-format/asset_tool.py fetch metal-buckle
```

1. **For an adjustable one,** open `Metal buckle.blend`, or append the **Metal buckle** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder material. The pictures here show [Forged iron](https://github.com/StoryUniverseStudio/forged-iron).

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Strap width | The widest strap that fits |
| Length | Along the strap, between the middles of the two bars |
| Bar width | Thickness of the frame |
| Squareness | From an oval to nearly a rectangle |
| Flatness | Flattens the frame |
| Tongue width | Its thickness |
| Overhang | How far the tongue reaches past the front bar |
| Angle | Lifts the tongue |
| Seed | A different one for each number |
| Unevenness, Hammer marks | How rough the forging is |
| Edge wear | Brighter, rubbed edges |
| Pitting | Small rust pits. Hero only |
| Metal | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "buckle-28:Hero"
```

| Piece | Size | For |
|---|---|---|
| Buckle 28 | For a 28 mm strap | Stirrup straps and harness |
| Small buckle 16 | For a 16 mm strap | Bags and bridles |
| Belt buckle 34 | For a 34 mm strap | Belts |
| Oval buckle 28 | For a 28 mm strap | A rounder look |
| Girth buckle 28 | For a 28 mm strap | Heavy straps |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Buckle 28 |
||---|---|
| Hero | 13,680 |
| Standard | 1,068 |
| Background | 78 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own metal

- Two point attributes, from 0 to 1, are there for your materials to use: `wear` on rubbed edges and `cavity` in the pits.
- The UV map is called `UVMap`. One unit is 1 metre.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Iron, in the pictures | Metal 021 | [ambientCG](https://ambientcg.com/a/Metal021) | [CC0 Textures](https://cc0-textures.com/t/cc0t-metal-021) | [8K JPG](https://ambientcg.com/get?file=Metal021_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.1.0:** the adjustable file links to its part instead of holding a copy, so it needs its folder beside it. The shapes and settings are the same
- **1.0.0:** first version
