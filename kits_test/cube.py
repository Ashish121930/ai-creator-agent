import bpy
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2); c=bpy.context.object
m=bpy.data.materials.new("gold"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(1,.7,.1,1); c.data.materials.append(m)
c.rotation_euler=(0.5,0.3,0.8)
bpy.ops.object.light_add(type='SUN',location=(4,-4,6))
bpy.ops.object.camera_add(location=(5,-5,4),rotation=(1.05,0,0.785)); bpy.context.scene.camera=bpy.context.object
s=bpy.context.scene; s.render.engine='BLENDER_EEVEE_NEXT'; s.render.resolution_x=640; s.render.resolution_y=360
s.render.filepath='/tmp/kits_out/cube.png'; bpy.ops.render.render(write_still=True)
