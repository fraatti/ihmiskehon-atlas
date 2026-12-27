import bpy,sys,pickle
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],load_ui=False,use_scripts=False)
vl=bpy.context.view_layer; sc=bpy.context.scene
n=0
for o in list(bpy.data.objects):
    if o.name.endswith('.j') and o.type=='MESH' and o.name not in vl.objects:
        sc.collection.objects.link(o); n+=1
print('linkitetty',n)
def un(l):
    l.exclude=False; l.hide_viewport=False
    for c in l.children: un(c)
un(vl.layer_collection)
for o in bpy.data.objects:
    if o.name.endswith('.j'): o.hide_viewport=False
vl.update(); dg=bpy.context.evaluated_depsgraph_get(); out={}
for o in bpy.data.objects:
    if o.name.endswith('.j') and o.type=='MESH':
        e=o.evaluated_get(dg); out[o.name]=[list(e.matrix_world@v.co) for v in e.data.vertices]
pickle.dump(out,open(sys.argv[2],'wb')); print(len(out),out['Mental foramen.j'],out['Ischial tuberosity.j'])
