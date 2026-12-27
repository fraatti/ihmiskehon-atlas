import bpy,sys
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/za_in/Z-Anatomy/Startup.blend',load_ui=False,use_scripts=False)
for n in ['Mental foramen','Head of talus','Glabella','Lesser trochanter','Ischial tuberosity','Acromion']:
    for s in ('.t','.j'):
        o=bpy.data.objects.get(n+s)
        print('##',n+s,'par',o.parent and o.parent.name,o.parent_type,'loc',[round(x,4) for x in o.location],'rot',[round(x,2) for x in o.rotation_euler],o.rotation_mode,'sc',[round(x,3) for x in o.scale],'cons',[(c.type,getattr(c,'target',None)) for c in o.constraints],'mod',[(m.type,getattr(m,'object',None)and m.object.name) for m in o.modifiers],'dl',[round(x,3) for x in o.delta_location])
        print('  pinv',[[round(x,4) for x in r] for r in o.matrix_parent_inverse],'\n  world',[[round(x,4) for x in r] for r in o.matrix_world])
        if o.type=='MESH': print('  v',[[round(x,4) for x in v.co] for v in o.data.vertices], 'sk',o.data.shape_keys)
    p=bpy.data.objects[n+'.t'].parent; print('  bone',p.name,'par',p.parent and p.parent.name,[[round(x,4) for x in r] for r in p.matrix_world],p.rotation_mode)
