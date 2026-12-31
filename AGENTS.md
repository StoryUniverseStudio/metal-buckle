# Metal buckle: notes for AI agents

An adjustable forged buckle with a tongue that lifts. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Metal buckle.blend` | The adjustable model. The node group is called `Metal buckle` |
| `asset.json` | The version, and what it's built from: [Metal bar](https://github.com/StoryUniverseStudio/metal-bar). [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Metal buckle.blend", link=False) as (src, dst):
    dst.node_groups = ["Metal buckle"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Metal buckle", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Strap width": 0.02, "Angle": 0.8, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** in the middle of the frame. It lies flat in X and Y.
- **The strap runs along X.** The tongue turns on the bar on the −X side, and rests on the +X one.
- **Up is +Z,** the side people see.
- **Two closed pieces,** the frame and the tongue, in one mesh.
- **Materials:** one slot, set through the **Metal** socket.
- **Attributes:** `wear` and `cavity`, on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.
- **The parts inside are linked, not copied.** `Metal buckle.blend` links to [Metal bar](https://github.com/StoryUniverseStudio/metal-bar), so keep its folder beside this one. A file that appends it gets the same links.

## Change it

The script is `metal-buckle/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
