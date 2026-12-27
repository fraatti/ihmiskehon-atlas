# before (site0) and after (site) pictures with the same cameras, two at a time; reruns skip what exists
cd "$(dirname "$0")"
S="kyykky@.5@l@0,5,22@pelvis kyykky@.5@i@0,5,22@pelvis
kyykky@.5@l@180,5,22@pelvis,2 kyykky@.5@i@180,5,22@pelvis,2
pystypunnerrus@.5@l@200,5,11@neck,-2 pystypunnerrus@.5@i@200,5,14@neck,-1
pystypunnerrus@.5@l@20,5,13@neck,-1 pystypunnerrus@.5@i@20,5,13@neck,-1
ojentajat@.5@l@30,5,13@neck ojentajat@.5@i@30,5,13@neck
vipunosto@.5@l@20,5,15@neck vipunosto@.5@i@20,5,15@neck
vapaaheitto@.6@l@200,5,13@neck,-2 vapaaheitto@.6@i@30,5,14@neck,-1
jooga@.3@l@120,10,26@pelvis jooga@.3@i@120,10,26@pelvis
juoksu@.25@l@90,5,26@pelvis juoksu@.25@i@90,5,26@pelvis
maastaveto@.1@l@30,10,24@pelvis maastaveto@.1@i@30,10,24@pelvis
kyykky@.5@l@200,0,8@shinL kyykky@.5@i@200,0,8@shinL
kyykky@.5@l@200,10,6@handR kyykky@.5@i@60,5,9@humL,-1
kyykky@.5@l@15,5,12@neck kyykky@.5@l@20,-15,9@pelvis,-1"
for r in 1 2 3; do echo "$S" | while read l; do for q in v:site0 k:site; do SITE=${q#*:} T=170000 D=1000 timeout 180 node kuva.cjs ${q%:*} $l </dev/null; done; done; done
echo ALL
