import sys,os,bpy,math
S=os.environ['PILOTO']+'/';ent,sai=[S+x for x in sys.argv[sys.argv.index('--')+1:]]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=ent);bpy.context.view_layer.update()
import mathutils
P=[o.matrix_world@mathutils.Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box];print('CAIXA',[round((max(p[i] for p in P)-min(p[i] for p in P))*100,1) for i in range(3)],'piso',round(min(p[2] for p in P),4))
bpy.context.scene.unit_settings.scale_length=1
bpy.ops.wm.usd_export(filepath=sai,export_materials=True,generate_preview_surface=True,export_textures_mode='NEW',overwrite_textures=True,convert_orientation=True,export_global_forward_selection='NEGATIVE_Z',export_global_up_selection='Y',export_animation=False,export_lights=False,export_cameras=False,convert_world_material=False,root_prim_path='/Mesa',usdz_downscale_size='KEEP')
print('USDZ',os.path.getsize(sai))
