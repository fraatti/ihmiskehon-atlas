from mitta import *;from kentta import *;import igl
z=np.load('mh/kasvu.npz');g=Grid(z['O'],z['h'],z['M'].shape[:3]);M=spread(z['M'],z['used']);V=spread(z['V'],z['used']);np.savez('mh/levitetty.npz',M=M,V=V,O=z['O'],h=z['h'])
