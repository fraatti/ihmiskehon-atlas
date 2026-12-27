// Growth of one hair as a function of the slider: which phase, which day, and the shape of the follicle that ihopala.js draws. No browser here, so that the times can be tested.
// Times come from data/iho.json (kasvu.jaksot); the slider gives every phase room to be seen, so it does not run evenly in days.
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a)*t, ease = (a, b, x) => {const t = clamp((x - a)/(b - a)); return t*t*(3 - 2*t);};
export const CASES = {
  paa:{n:'Hiukset', vaiheet:[['kasvu', .4], ['siirtyma', .56], ['lepo', .68], ['vaihto', .88], ['uusi', 1]]},
  reisi:{n:'Reiden karvat', vaiheet:[['kasvu', .3], ['siirtyma', .48], ['lepo', .68], ['vaihto', .88], ['uusi', 1]]},
  nypitty:{n:'Nypitty karva', vaiheet:[['ennen', .1], ['nyppy', .28], ['korjaus', .5], ['alku', .8], ['uusi', 1]]}
};
export function phase(kind, x) {const V = CASES[kind].vaiheet; let a = 0; for (const [id, b] of V) {if (x < b || b === 1) return {id, u:clamp((x - a)/(b - a))}; a = b;}}
/* days since the hair began to grow; null when no source gives a time */
export function day(kind, x, J) {
  const j = J[kind], {id, u} = phase(kind, x); if (!j) return null; const rest = j.siirtyma_d + j.lepo_d;
  return id === 'kasvu' ? j.kasvu_d*u : id === 'siirtyma' ? j.kasvu_d + j.siirtyma_d*u : id === 'lepo' ? j.kasvu_d + j.siirtyma_d + j.lepo_d*u : j.kasvu_d + rest;
}
/* Shape. ext: lower follicle, 0 only the lasting upper part, 1 down in the fat; act: matrix cells at work; stem: stem cells of the bulge at work.
   Hairs are measured in mm of the picture along the follicle, 0 at the skin: tip above it; root 'pohja' rides on the bottom of the follicle, otherwise the root is lifted by 'up'. fall: 0..1 drops off. */
export function shape(kind, x) {
  const {id, u} = phase(kind, x), S = {ext:1, act:1, stem:0, old:null, neu:null}, B = .12, G = 1.45, far = 1.8; // B: a hair that has just come out, G: full length in the picture, far: lift that brings the root of a club hair out of the skin
  if (kind === 'nypitty') {
    if (id === 'ennen') S.old = {tip:G, up:0, club:0};
    if (id === 'nyppy') {const p = ease(.1, .8, u); S.old = {tip:G, up:3.4*p, club:0, sleeve:ease(.02, .2, u), fall:ease(.72, 1, u)}; S.act = 1 - .85*ease(0, .4, u); S.ext = 1 - .12*ease(.1, .9, u);}
    if (id === 'korjaus') {S.act = .15*(1 - ease(0, .4, u)); S.ext = .88*(1 - ease(0, .75, u)); S.stem = ease(.6, 1, u);}
    if (id === 'alku') {S.ext = ease(0, .7, u); S.act = ease(.25, .7, u); S.stem = 1 - ease(.55, 1, u); if (u > .35) S.neu = {grown:ease(.35, 1, u)};}
    if (id === 'uusi') S.neu = {tip:mix(0, .7, u)};
    return S;
  }
  if (id === 'kasvu') S.old = {tip:mix(B, G, u), up:0, club:0};
  if (id === 'siirtyma') {S.act = 1 - ease(0, .3, u); S.ext = 1 - ease(.15, 1, u); S.old = {tip:G, up:0, club:ease(.2, .8, u)};}
  if (id === 'lepo') {S.act = S.ext = 0; S.old = {tip:G, up:0, club:1};}
  if (id === 'vaihto') {S.stem = ease(0, .15, u)*(1 - ease(.5, .9, u)); S.ext = ease(.05, .6, u); S.act = ease(.2, .6, u); if (u < .97) S.old = {tip:G, up:far*ease(.4, .85, u), club:1, fall:ease(.78, .97, u)}; if (u > .3) S.neu = {grown:ease(.3, 1, u)};}
  if (id === 'uusi') S.neu = {tip:mix(0, B, u)};
  return S;
}
const fi = (v, d = 0) => v.toLocaleString('fi-FI', {maximumFractionDigits:d, minimumFractionDigits:0});
export const span = d => d < 60 ? `${fi(d)} ${fi(d) === '1' ? 'päivä' : 'päivää'}` : d < 700 ? `${fi(d/30.4)} kuukautta` : `${fi(d/365.25, 1)} vuotta`;
export function status(kind, x, J) {
  const {id} = phase(kind, x), d = day(kind, x, J), j = J[kind];
  if (id === 'kasvu') return `Kasvuvaihe, ${span(Math.max(1, d))}${j.mm_d ? `, noin ${fi(d*j.mm_d/10, d*j.mm_d < 100 ? 1 : 0)} cm` : ''}`;
  if (id === 'siirtyma') return `Siirtymävaihe, ${fi(Math.max(1, d - j.kasvu_d))}. päivä`;
  if (id === 'lepo') return `Lepovaihe, ${fi(Math.max(1, d - j.kasvu_d - j.siirtyma_d))}. päivä`;
  return {vaihto:'Uusi karva kasvaa, vanha irtoaa', uusi:'Uusi karva tulee esiin', ennen:'Kasvava karva', nyppy:'Karva nypitään', korjaus:'Tuppi korjaantuu', alku:'Uusi karva alkaa kasvaa'}[id];
}
