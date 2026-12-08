"""
Setup proof: render one frame so we know Blender + the GPU work.

Run (Windows, always use the full path):
  "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup ^
      --python tools/test_render.py
  ...add  -- --engine cycles   to test the CPU/Cycles fallback instead.

Makes: 3_exports/test.png  (540x960, 9:16, 8 samples)
"""

import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
engine = "cycles" if "--engine" in argv and argv[argv.index("--engine") + 1] == "cycles" else "eevee"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath or __file__)))
if not os.path.isdir(os.path.join(ROOT, "3_exports")):
    ROOT = os.getcwd()
OUT = os.path.join(ROOT, "3_exports", "test.png")

# --- clean scene ----------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# --- cube -----------------------------------------------------------------
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
cube = bpy.context.active_object
bpy.ops.object.shade_smooth()
cube.rotation_euler = (0.0, 0.0, 0.6)

mat = bpy.data.materials.new("CubeMat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.95, 0.55, 0.12, 1.0)   # warm orange
bsdf.inputs["Roughness"].default_value = 0.35
cube.data.materials.append(mat)

# floor so the light has something to bounce off
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
floor_mat = bpy.data.materials.new("FloorMat")
floor_mat.use_nodes = True
floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
bpy.context.active_object.data.materials.append(floor_mat)

# --- camera ---------------------------------------------------------------
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam = bpy.data.objects.new("Cam", cam_data)
cam.location = (5.5, -6.5, 4.2)
cam.rotation_euler = (1.09, 0.0, 0.70)
scene.collection.objects.link(cam)
scene.camera = cam

# --- sun ------------------------------------------------------------------
sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 4.0
sun_data.angle = 0.12
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (0.9, 0.2, -0.6)
scene.collection.objects.link(sun)

# sky so the background is not black
world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.09, 0.14, 0.22, 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scene.world = world

# --- render settings ------------------------------------------------------
scene.render.resolution_x = 540          # 9:16, half of 1080x1920
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = OUT

if engine == "cycles":
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
else:
    scene.render.engine = "BLENDER_EEVEE_NEXT"   # Blender 4.2+ name
    scene.eevee.taa_render_samples = 8

# the proven look from the skill
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
scene.view_settings.exposure = 0.2

print(f"[test_render] engine={scene.render.engine}  out={OUT}")
bpy.ops.render.render(write_still=True)
print(f"[test_render] wrote {OUT}  exists={os.path.exists(OUT)}")
