// Growth of one hair as a function of the slider: which phase, which day, and the shape of the follicle that ihopala.js draws. No browser here, so that the times can be tested.
// Times come from data/iho.json (kasvu.jaksot); the slider gives every phase room to be seen, so it does not run evenly in days.
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a)*t, ease = (a, b, x) => {const t = clamp((x - a)/(b - a)); return t*t*(3 - 2*t);};
export const CASES = {
  paa:{n:'Hiukset', vaiheet:[['kasvu', .4], ['siirtyma', .56], ['lepo', .68], ['vaihto', .88], ['uusi', 1]]},
  reisi:{n:'Reisi', vaiheet:[['kasvu', .3], ['siirtyma', .48], ['lepo', .68], ['vaihto', .88], ['uusi', 1]]},
  nypitty:{n:'Nypitty', vaiheet:[['ennen', .1], ['nyppy', .28], ['korjaus', .5], ['alku', .8], ['uusi', 1]]},
  kalju:{n:'Kaljuuntuminen', vaiheet:[['paksu', .25], ['ohenee', .5], ['ohut', .75], ['untuva', 1]]},
  harmaa:{n:'Harmaantuminen', vaiheet:[['vari', .33], ['vahenee', .66], ['valkoinen', 1]]},
  arpi:{n:'Arpi', vaiheet:[['ehja', .12], ['vaurio', .38], ['arpi', .68], ['jaljella', 1]]}
};
export function phase(kind, x) {const V = CASES[kind].vaiheet; let a = 0; for (const [id, b] of V) {if (x < b || b === 1) return {id, u:clamp((x - a)/(b - a))}; a = b;}}
/* The growing phase starts with two weeks in even time, so that the hair is seen to push out at its true length; after that every step is longer than the one before. */
const NEAR = 14, SPLIT = .45, grown = (u, D) => u < SPLIT ? NEAR*u/SPLIT : NEAR*(D/NEAR)**((u - SPLIT)/(1 - SPLIT));
export const LONG = 16; // mm: longer than this the tip is far outside the picture
/* days since the hair began to grow; null when no source gives a time */
export function day(kind, x, J) {
  const j = J[kind], {id, u} = phase(kind, x); if (!j) return null; const rest = j.siirtyma_d + j.lepo_d;
  return id === 'kasvu' ? grown(u, j.kasvu_d) : id === 'siirtyma' ? j.kasvu_d + j.siirtyma_d*u : id === 'lepo' ? j.kasvu_d + j.siirtyma_d + j.lepo_d*u : j.kasvu_d + rest;
}
/* Shape. size: 1 thick hair, 0 the smallest follicle; gone, scar, burn: the destroyed one. ext: lower follicle, 0 only the lasting upper part, 1 down in the fat; act: matrix cells at work; stem: stem cells of the bulge at work.
   Hairs are measured in mm of the picture along the follicle, 0 at the skin: tip above it; root 'pohja' rides on the bottom of the follicle, otherwise the root is lifted by 'up'. fall: 0..1 drops off. */
/* Balding and greying: one round of the cycle per phase, and every new hair is made by a changed follicle. m: size of the follicle, g: length, r: thickness, pig: pigment cells at work, tone: 0 dark, 1 white, 1..2 dark to pale vellus. */
export const ROUNDS = {
  kalju:[{m:1, g:9, r:.04, pig:1, tone:0}, {m:.72, g:3.2, r:.03, pig:1, tone:0}, {m:.42, g:1.1, r:.02, pig:.55, tone:1.35}, {m:.12, g:.14, r:.011, pig:.08, tone:1.95}],
  harmaa:[{m:1, g:9, r:.04, pig:1, tone:0}, {m:1, g:9, r:.04, pig:.4, tone:.3}, {m:1, g:9, r:.04, pig:0, tone:1}]
};
function round(L, i, u) {
  const c = L[i], p = L[i-1], last = i === L.length - 1; if (last) u *= .63; const t = p ? ease(0, .25, u) : 1, hair = z => ({r:z.r, tone:z.tone}), S = {size:mix(p?.m ?? c.m, c.m, t), pig:mix(p?.pig ?? c.pig, c.pig, t), stem:0, old:null, neu:null};
  S.ext = u < .64 ? (p ? ease(0, .3, u) : 1) : 1 - ease(.64, .92, u); S.act = u < .58 ? (p ? ease(.08, .32, u) : 1) : 1 - ease(.58, .78, u); if (p) S.stem = ease(0, .08, u)*(1 - ease(.2, .4, u));
  if (p && u < .31) S.old = {...hair(p), tip:p.g, up:1.8*ease(0, .22, u), club:1, fall:ease(.16, .31, u)};
  if (u < .64) {if (!p) S.neu = {...hair(c), tip:mix(.5*c.g, c.g, ease(0, .6, u))}; else if (u > .1) S.neu = {...hair(c), ...(u < .36 ? {grown:ease(.1, .36, u)} : {tip:c.g*ease(.34, .63, u)})};} else S.old = {...hair(c), tip:c.g, up:0, club:ease(.63, .97, u)};
  return S;
}
export function shape(kind, x, J) {
  if (ROUNDS[kind]) {const i = CASES[kind].vaiheet.findIndex(v => v[0] === phase(kind, x).id); return round(ROUNDS[kind], i, phase(kind, x).u);}
  const {id, u} = phase(kind, x), S = {ext:1, act:1, stem:0, old:null, neu:null}, B = .12, G = J?.[kind]?.mm_d ? Math.min(LONG, B + J[kind].kasvu_d*J[kind].mm_d) : 1.45, far = 1.8; // B: a hair that has just come out, G: full length in the picture, far: lift that brings the root of a club hair out of the skin
  if (kind === 'nypitty') {
    if (id === 'ennen') S.old = {tip:G, up:0, club:0};
    if (id === 'nyppy') {const p = ease(.1, .8, u); S.old = {tip:G, up:3.4*p, club:0, sleeve:.4*ease(.02, .2, u), fall:ease(.72, 1, u)}; S.act = 1 - .85*ease(0, .4, u); S.ext = 1 - .12*ease(.1, .9, u);}
    if (id === 'korjaus') {S.act = .15*(1 - ease(0, .4, u)); S.ext = .88*(1 - ease(0, .75, u)); S.stem = ease(.6, 1, u);}
    if (id === 'alku') {S.ext = ease(0, .7, u); S.act = ease(.25, .7, u); S.stem = 1 - ease(.55, 1, u); if (u > .35) S.neu = {grown:ease(.35, 1, u)};}
    if (id === 'uusi') S.neu = {tip:mix(0, .7, u)};
    return S;
  }
  if (kind === 'arpi') { // everything of the follicle goes, the bulge too, and scar tissue fills the place
    const v = id === 'ehja' ? 0 : id === 'vaurio' ? u : 1, a = id === 'arpi' ? u : id === 'jaljella' ? 1 : 0; S.burn = ease(.1, .6, v)*(1 - .4*a); S.act = 1 - ease(.1, .5, v); S.scar = ease(0, .7, a); S.ext = 1 - ease(.0, .55, a); S.gone = ease(.4, 1, a); if (v < .99) S.old = {tip:G, up:far*1.7*ease(.3, 1, v), club:0, fall:ease(.65, .99, v)};
    return S;
  }
  if (id === 'kasvu') S.old = {tip:J?.[kind]?.mm_d ? Math.min(G, B + day(kind, x, J)*J[kind].mm_d) : mix(B, G, u), up:0, club:0};
  if (id === 'siirtyma') {S.act = 1 - ease(0, .3, u); S.ext = 1 - ease(.15, 1, u); S.old = {tip:G, up:0, club:ease(.2, .8, u)};}
  if (id === 'lepo') {S.act = S.ext = 0; S.old = {tip:G, up:0, club:1};}
  if (id === 'vaihto') {S.stem = ease(0, .15, u)*(1 - ease(.5, .9, u)); S.ext = ease(.05, .6, u); S.act = ease(.2, .6, u); if (u < .97) S.old = {tip:G, up:far*ease(.4, .85, u), club:1, fall:ease(.78, .97, u)}; if (u > .3) S.neu = {grown:ease(.3, 1, u)};}
  if (id === 'uusi') S.neu = {tip:mix(0, B, u)};
  return S;
}
const fi = (v, d = 0) => v.toLocaleString('fi-FI', {maximumFractionDigits:d, minimumFractionDigits:0});
export const span = d => d < 60 ? `${fi(d)} ${fi(d) === '1' ? 'päivä' : 'päivää'}` : d < 700 ? `${fi(d/30.4)} kuukautta` : `${fi(d/365.25, 1)} vuotta`;
const len = v => v < 10 ? `${fi(v, 1)} mm` : `noin ${fi(v/10, v < 30 ? 1 : 0)} cm`;
export function status(kind, x, J) {
  const {id} = phase(kind, x), d = day(kind, x, J), j = J[kind];
  if (id === 'kasvu') return `Kasvuvaihe, ${span(Math.max(1, d))}${j.mm_d ? `, hius ${len(d*j.mm_d)}`.replace('hius', kind === 'paa' ? 'hius' : 'karva') : ''}`;
  if (id === 'siirtyma') return `Siirtymävaihe, ${fi(Math.max(1, d - j.kasvu_d))}. päivä`;
  if (id === 'lepo') return `Lepovaihe, ${fi(Math.max(1, d - j.kasvu_d - j.siirtyma_d))}. päivä`;
  return {vaihto:'Uusi karva kasvaa, vanha irtoaa', uusi:'Uusi karva tulee esiin', ennen:'Kasvava karva', nyppy:'Karva nypitään', korjaus:'Tuppi korjaantuu', alku:'Uusi karva alkaa kasvaa', paksu:'Paksu hius', ohenee:'Uusi hius on ohuempi ja lyhyempi', ohut:'Tuppi kutistuu kierto kierrolta', untuva:'Jäljellä on vain untuvakarva', vari:'Hius kasvaa värillisenä', vahenee:'Pigmenttisoluja on vähemmän', valkoinen:'Uusi hius on valkoinen', ehja:'Ehjä karvatuppi', vaurio:'Tuppi vaurioituu', arpi:'Arpikudos täyttää paikan', jaljella:'Karva ei kasva takaisin'}[id];
}
