from lista import op;import sys,os
for k in sys.argv[1:]:
    z=op(k);os.makedirs('m/'+k,exist_ok=True)
    for i in z.infolist():
        if '3D_Models/' in i.filename and i.filename.endswith('.ply') and not os.path.basename(i.filename).startswith('Bone'):open(f'm/{k}/'+os.path.basename(i.filename).replace(' ','_'),'wb').write(z.read(i))
    print(k,os.listdir('m/'+k),[i.filename for i in z.infolist() if 'DICOM' in i.filename and i.filename.endswith('/')][:3],flush=True)
