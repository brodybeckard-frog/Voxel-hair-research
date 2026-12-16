# Voxel Hair Research

Independent procedural studies for Roblox UGC. Keep each experiment in its own numbered directory with its question, method, source, editable scene, matched views, observations and unresolved issues. Record geometry counts for comparison without imposing a triangle budget.

| Study | Question | Evidence |
| --- | --- | --- |
| [001 · Swept bob](001/README.md) | Can two tiers of tapered locks carry a continuous strand pattern? | [Clay](001/clay.png) · [Chestnut](001/brown.png) · [Scene](001/hair.blend) |

## Research queue

1. Hold the camera and material constant and vary the crown offset. Compare root convergence from above.
2. Test head clearance with a dedicated fit reference. Record minimum distances and collision locations.
3. Compare baked color and normal maps with the procedural shader under matched lighting in Studio.

## Reproduce study 001

Run from this directory with Blender 4.3.2. Generation replaces the two PNGs and the scene in place. Verification alone leaves the files unchanged.

```sh
cd 001
sha256sum -c SHA256SUMS
blender -b -t 3 --python-exit-code 1 -P generate.py
blender -b hair.blend --python-exit-code 1 -P verify.py
```

Checksums identify the committed artifacts. Check them before regeneration since new Blender saves and renders can differ at the byte level.
