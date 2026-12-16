# 001 · Swept bob

Can a single procedural shader follow individual locks through a curved crown and a wavy hem?

| Form | Strand direction |
| --- | --- |
| ![Gray clay](clay.png) | ![Chestnut](brown.png) |

## Construction

[generate.py](generate.py) samples a quarter-circle profile around an offset crown. Azimuth changes along each guide to create a sweep. A cosine weight shortens the front. Below the crown, a sine wave modulates radius and a fourth-power term turns the tips outward.

Each of the 20 inner and 16 outer guides carries 65 elliptical rings with 20 points each. The local tangent orients each section. A sixth-power taper narrows the tips. The scene keeps the closed locks individually editable. Change the equations in Python to regenerate the shape.

UV coordinates run around and along each lock. Scaling them by 48 and 2 before evaluating noise produces narrow longitudinal streaks. The same noise drives chestnut color and bump. Both views use the same orthographic camera and three area lights. The file opens with Chestnut assigned. Kaolin is retained in the material list.

## Execution notes

- Base commit `e2d275b`. New study derived independently from equations. No external assets or packages.
- System Python 3.12.14 lacked bpy. Blender 4.3.2 ran the scripts with embedded Python 3.13.5. A temporary writable HOME handled extension cache writes.
- The first Cycles attempt failed because OpenImageDenoise was unavailable. Disabling denoising allowed a 32-sample test. The test showed a ridge and folded fringe where the profile changed abruptly at a fixed fraction of each lock.
- The revision scales the transition distance with lock length, increases minimum fringe length and eases in the radial wave. Final CPU renders use 24 samples per pixel to reduce iteration time. Fine sampling noise remains possible.

## Results and limits

Blender reported 12.36 s for clay and 15.17 s for brown including saving. In the revised view, the horizontal ridge disappeared and distinct streaks follow the sweep into the fringe. A small pinch remains at the crown. The comparison is qualitative and covers one angle.

[verify.py](verify.py) reopened the saved scene in Blender and confirmed 36 meshes with manifold edges, positive signed volumes and UV layers. Total geometry measured 46,800 vertices and 93,456 triangles. Both PNGs decoded at 960 × 960. All five artifact hashes passed.

Locks overlap by design. The checks do not exclude self-intersections or test avatar clearance. The procedural shader uses overlapping UV space across locks and would need a baking workflow for transfer. No Roblox import, rigging, performance or marketplace validation has been attempted.
