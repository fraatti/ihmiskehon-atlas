import bpy,sys,pickle,numpy as np,time
bpy.context.preferences.filepaths.use_scripts_auto_execute=False
t=time.time()
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],use_scripts=False,load_ui=False)
print('auki',time.time()-t,bpy.app.version_string,flush=True)
print('tekstit',[ (x.name,len(x.lines)) for x in bpy.data.texts][:60])
for x in bpy.data.texts:
    s=x.as_string()
    pass
import re
dg=bpy.context.evaluated_depsgraph_get()
out={}
MW={}
def mw(o):
    if o.name in MW: return MW[o.name]
    b=o.matrix_basis.copy()
    if o.parent and o.parent_type=='OBJECT': b=mw(o.parent)@o.matrix_parent_inverse@b
    elif o.parent: print('par',o.name,o.parent_type)
    if len(o.constraints): print('rajoite',o.name,[c.type for c in o.constraints])
    MW[o.name]=b; return b
from collections import Counter
print(Counter(o.type for o in bpy.data.objects)); mods=Counter()
for o in bpy.data.objects:
    r={'ty':o.type,'par':o.parent.name if o.parent else '','mat':np.array(mw(o)),'d':float(np.abs(np.array(mw(o))-np.array(o.matrix_world)).max()),'col':[c.name for c in o.users_collection],'mods':[(m.type,m.show_viewport) for m in o.modifiers],'data':o.data.name if o.data else ''}
    for m in o.modifiers: mods[m.type]+=1
    if o.type=='FONT': r['fdata']=o.data.name
    if o.type=='CURVE':
        from mathutils.geometry import interpolate_bezier as ib
        Q=[]
        for sp in o.data.splines:
            if sp.type=='BEZIER':
                b=sp.bezier_points
                if len(b)==1: Q.append(list(b[0].co))
                for i in range(len(b)-1): Q+=[list(x) for x in ib(b[i].co,b[i].handle_right,b[i+1].handle_left,b[i+1].co,6)]
            else: Q+=[list(x.co)[:3] for x in sp.points]
        M=r['mat']; Q=np.array(Q,float).reshape(-1,3); r['C']=(Q@M[:3,:3].T+M[:3,3]).astype(np.float32)
    if o.type=='MESH':
        me=o.data; n=len(me.vertices); v=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
        M=r['mat']; r['V']=(v@M[:3,:3].T+M[:3,3]).astype(np.float32)
        me.calc_loop_triangles(); f=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',f); r['F']=f.reshape(-1,3)
        e=np.zeros(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); r['E']=e.reshape(-1,2) if len(r['F'])==0 else None
        if o.data.materials: r['mt']=[m.name if m else '' for m in me.materials]
    out[o.name]=r
print(mods); pickle.dump(out,open(sys.argv[2],'wb'),4); print(len(out),time.time()-t); pickle.dump({x.name:x.as_string() for x in bpy.data.texts},open(sys.argv[2]+'.txt','wb'))
