from muokkaa import *
import json
K=json.load(open('kertoimet.json')) if os.path.exists('kertoimet.json') else {}
t=open('ennen/liike.js').read()
if V=='C' and K:
    HIP=['^recfem','^(bflh|semi)','^bfsh','^glmax','^(iliacus|psoas)','^(sart|tfl)','^addmag','^(addl|addb|grac)','^(glmed|glmin|piri)','^vas']
    K={'^(vas|recfem)':1.01,'^(bflh|semi|bfsh|glmax|iliacus|psoas|sart|tfl|add|grac|glm|piri)':1.4,**{k:v for k,v in K.items() if k not in HIP}}
i=t.index("u.F *= 1.4; /* a trained adult");j=t.index("u.b = m.n.replace(/_[rl]$/, '');",i)
e('voima',t[i:j].rstrip(),"this.raw[m.n.replace(/_[rl]$/, '')] = m.F; u.F *= (STRENGTH.find(([re]) => re.test(m.n)) || [0, 1.6])[1];")
rows=",\n  ".join("[/%s/, %s]"%(k,v) for k,v in K.items())
e('voimataulu',"const STRONG = {hF:250","""// How strong each muscle group is, as a multiple of the source model. The source model's limb muscles give two to four times the torque measured in men at the ankle, the hip and the back of the thigh,
// so with one common factor those muscles looked idle. The factors are fitted (tyokalut/liike/voimat.py) so that the greatest isometric torque of each joint equals the one measured in young men, times 1.6 for men with years of strength training (Maden-Wilkinson 2020):
// lower limb Anderson 2007 (knee straightening 196, bending 104, hip bending 136, ankle lifting 40 Nm at 70 kg), ankle pushing 155 PMC3949211, hip straightening 324 for a trained man (3.59 Nm/kg at 70-85 %% of the greatest deadlift, Choe 2021; without the 1.6), hip to the sides PMC8179216, shoulder Holzbaur 2007 through Vidt 2012, Lategan 2011 and doi 10.3390/jfmk11010020, elbow Sale 1993 and PMC6467829.
// Trunk: trained men, extension 440 and flexion 297 Nm (PMC5833971), without the 1.6. Forearm, hand and rotator cuff keep the 1.6 alone, because no fitting measurement was found.%s
const STRENGTH = [%s];
const STRONG = {hF:250"""%('\n// Thigh and hip are an exception: they keep the strength of the source model (hip straightening about 800 Nm, knee bending 350, both far above measurements). Fitted to measured torque they ranked the hamstrings and the buttocks clearly higher in the squat and the deadlift than EMG does (tyokalut/liike/vert.mjs), so their percentages are too low rather than their order wrong.' if V=='C' else '',"\n  "+rows if rows else ''))
# measured lever arms of the shoulder
A={'DELT1':[(30.2,120,2.0,2.5),(39.3,120,2.1,2.5),(40.0,120,11.6,2.5)],'DELT2':[(29.1,86,8.3,2.5),(33.1,120,6.7,2.5),(12.2,120,0,2.5)],'DELT3':[(-15.9,5,2.0,120),(-14.9,34,3.0,120),(-33.0,30,-16.3,120)],
'SUPSP':[(25,6,8,120),(32.1,2.5,11.5,120),(42.6,2.5,1.6,120)],'PECM1':[(11.2,120,-3,2.5),(30.2,120,3.1,2.5),(53.7,71,9.6,2.5)],'PECM2':[(-32.9,41,-17.7,120),(-12.7,38,-2.9,120),(15.9,45,4.4,2.5)],'PECM3':[(-33.6,64,-16.2,120),(-22.2,68,-12.4,120),(-9.3,98,1.9,2.5)],
'LAT1':[(-29.9,71,-4.4,10),(-31.5,71,-7.8,10),(-22.1,45,-.1,120)],'LAT2':[(-38.6,64,-16.9,10),(-21,10,-6.4,120),(-7.8,30,-.7,98)],'LAT3':[(-38.1,71,-3.3,10),(-28.9,10,-9.9,120),(-10.8,53,-2.9,120)],'TMAJ':[(-46.1,83,-12.1,10),(-47.3,87,-18.6,15),(-54.4,56,-19.7,120)],
'SUBSC':[(-12.9,93,2.1,6.7),(-0.7,84,.7,16),(23.3,2.5,-3.1,116)],'INFSP':[(12.2,51,3.4,120),(17.2,2.5,4.5,120),(.2,28,3,120)],'TMIN':[(-3.3,18,5.1,120),(2,25,-.8,120),(-18.7,2.5,2.2,120)]}
tab=", ".join(k+":"+json.dumps(v).replace(' ','').replace('],[','], [') for k,v in A.items())
e('olkavarret',", ['aE', /^DELT[12]/, 1.6]];","""];
// Lever arms (mm) of the shoulder muscles for raising the arm, measured in eight shoulders (Ackland 2008, table 1): [greatest, at which angle, least, at which angle] when the arm goes up sideways, in the plane of the shoulder blade and forwards. Between the two angles the curve is taken as smooth, outside them as level.
// The source model loses them near the top: there the front of the deltoid had 2 mm in front of the body where 40 mm was measured. Angles are those of the shoulder joint itself, about two thirds of the whole movement; the share turns by the plane (GH, measured from this skeleton).
const ACKLAND = {"""+tab+"""};
const GH = [[.78, .775, .757, .741, .722], [.633, .639, .646, .65, .654], [.641, .668, .713, .749, .788]], GHX = [10, 45, 90, 120, 150];
"""+("""// Lever arms (mm) of the hip extensors, measured with CT in 20 patients and in 10 specimens (Nemeth & Ohlsen 1985): [length of the line, hip flexion where it is longest]. Upright: gluteus maximus 78, hamstrings 64, adductor magnus 16; at 90 degrees 32, 44 and 59; the hamstrings peak at 35 and the adductor magnus at 75 degrees. A straight muscle gives a cosine, and one cosine meets all these values. Not measured past 90 degrees: level there.
// The source model gave the hamstrings half too much at 90 degrees and the adductor magnus half too little, so the hamstrings did the adductor's work in a deep squat.
const HIP = [[/^glmax/, 78, 0, .73], [/^(bflh|semi)/, 78, 35, 1], [/^addmag(Isch|Dist)/, 61, 75, 1]];
export function hipArm(b, h) {const T = HIP.find(([re]) => re.test(b)); return T ? T[1]*1e-3*Math.cos((Math.max(-10, Math.min(90, h)) - T[2])*T[3]*D) : null;} // metres, + straightens the hip. h in degrees
""" if V=='A' else '')+"""export function shoulderArm(b, E, P) { // metres per radian of the whole movement, + lifts the arm. E, P in degrees
  const T = ACKLAND[b]; if (!T) return null; const sm = t => {t = Math.max(0, Math.min(1, t)); return t*t*(3-2*t);}, i = Math.max(0, Math.min(3, GHX.findIndex(x => x > E) < 0 ? 3 : GHX.findIndex(x => x > E) - 1)), w = Math.max(0, Math.min(1, (E - GHX[i])/(GHX[i+1] - GHX[i])));
  const v = T.map(([a, x, c, z], k) => {const s = GH[k][i]*(1-w) + GH[k][i+1]*w, t = E*s; return (c + (a - c)*sm((t - z)/(x - z)))*s*1e-3;}); P = Math.max(0, Math.min(90, P)); return P < 30 ? v[0] + (v[1]-v[0])*sm(P/30) : v[1] + (v[2]-v[1])*sm((P-30)/60);
}""")
e('olkavarsi2',"    for (const [k, re, f] of ARMS) if (re.test(u.b) && !(low && k === 'aE')) /* behind the body the deltoid swings the arm back and forth, its lifting arm does not apply */ {",
("    if (u.ch[0] === 'l') {const i = u.k.indexOf('hF'+u.s), r = i < 0 ? null : hipArm(u.b, q['hF'+u.s]/D); if (r !== null) dL[i] = r;}\n" if V=='A' else '')+"    if (!low && u.ch[0] === 'a') {const i = u.k.indexOf('aE'+u.s), r = i < 0 ? null : shoulderArm(u.b, q['aE'+u.s]/D, q['aP'+u.s]/D); if (r !== null) dL[i] = -r;}\n    for (const [k, re, f] of ARMS) if (re.test(u.b)) {")
e('rinta75',"*(k[1] === 'E' && ch === 'arm' && /^PEC/.test(u.b) ? .75 : 1);});",";});")
save()

if V=='A': e('lonkka14',"const ARMS = [['hF', /^glmax/, 1.4], ['hF', /^(bflh|semi)/, 1.4], ","const ARMS = [")
save()
