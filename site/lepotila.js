// "Lepotila": a healthy man standing at rest, everything at once: heartbeat, pulse wave, breathing, quiet standing, blinking and the waves of the stomach.
// Rates and sizes are from measurements of healthy adults (the sources are in the card). What is modelled is told in the card.
const REST = {hr:75, rsa:2.5, rr:16, depth:1.06, rib:.31, belly:.48, pwv:7450, blink:17, gut:3};
// Slow sway of the body on the ankles: root mean square in mm at the height of the centre of mass, and the mean frequency that gives the measured speed (0,244 and 0,172 cm/s).
const SWAY = {ap:[2.58, .19], ml:[1.15, .30], com:8.8, parts:[[.37, .6, 0], [.83, .6, 1.9], [1.42, .55, 4.1]]};
const PIV = [0, .5073, .6194], TAU = Math.PI*2; // between the ankles, decimetres
const norm = (() => {let v = 0, a = 0; for (const [f, k] of SWAY.parts) {a += k*k/2; v += k*k*f*f/2;} return {a:1/Math.sqrt(a), f:1/Math.sqrt(v/a)};})();
const sway = ([rms, f], t, ph) => {let s = 0; for (const [q, k, p] of SWAY.parts) s += k*Math.sin(TAU*q*f*norm.f*t + p*ph + ph); return s*rms*norm.a*.01;};
const lid = s => s < 0 || s > .3 ? 0 : s < .042 ? s/.042 : s < .115 ? 1 : .5 + .5*Math.cos((s - .115)/.185*Math.PI); // closing 42 ms, closed 73 ms, 300 ms in all
const step = (a, b, x) => {const t = Math.max(0, Math.min(1, (x - a)/(b - a))); return t*t*(3 - 2*t);};
const fi = (v, d = 0) => v.toFixed(d).replace('.', ',');

export function lepotila({F, core, U, P, vital, sys, find, outer, view, el, chips}) {
  let t = 0, blink = 0, since = 9, painted = -9, layer = 'elimet'; const still = [], groups = core.bd.length/12, dir = [.2, .05, 1];
  const inLiver = p => /^(Maksavaltimo|Maksalaskimot|Porttilaskimo)/.test(p.n); // their thin branches would come through the surface of the liver
  const SEE = {
    iho:() => ({solid:P.filter(outer)}),
    lihas:() => ({solid:[...sys('muscle', 'tendon', 'bone', 'cart', 'lig'), ...P.filter(p => p.s !== 'skin' && outer(p))]}),
    elimet:() => ({solid:[...sys('heart', 'artery', 'vein', 'endo').filter(p => !inLiver(p)), ...sys('digest').filter(p => !/gingiva|labial/.test(p.en)), ...find(/kidney$|ureter$|urinary bladder|trachea|bronchus/)], ghost:[...find(/^skin$|lung$|diaphragm/)]}),
    luu:() => ({solid:sys('bone', 'cart', 'tooth'), ghost:find(/^skin$/)})
  };
  const show = (k, keep) => {layer = k; F.dressed = k === 'iho'; view(SEE[k](), dir, keep);};
  function stand() { // the whole body leans as one piece on the ankles, the feet stay
    const a = sway(SWAY.ap, t, 1)/SWAY.com, b = sway(SWAY.ml, t, 2.3)/SWAY.com, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), d = core.bd, [x, y, z] = PIV;
    const R = [cb, sb, 0, -sb*ca, cb*ca, -sa, -sb*sa, cb*sa, ca], q = i => PIV[i] - R[i*3]*x - R[i*3+1]*y - R[i*3+2]*z, m = [R[0], R[1], R[2], q(0), R[3], R[4], R[5], q(1), R[6], R[7], R[8], q(2)];
    for (let g = 0; g < groups; g++) if (!still[g]) d.set(m, g*12);
    core.tb.needsUpdate = true; core.posed = true;
  }
  function gut() { // an empty stomach and small bowel: only the waves of the wall, ten times a second
    if (Math.abs(t - painted) < .1) return; painted = t; const d = core.gd; for (let i = 0; i < 512; i++) {
      const u = i/511, o = i*4, f = (u - .1)/.12; d[o] = d[o+2] = d[o+3] = 0;
      d[o+1] = 255*(u >= .1 && u < .22 ? Math.pow(Math.max(0, Math.sin((f*2.1 - t*REST.gut/60)*TAU)), 6)*step(.35, .8, f) : u >= .22 && u < .64 ? Math.pow(Math.max(0, Math.sin((u*95 - t*.19)*TAU)), 5)*.7 : 0);
    }
    core.tg.needsUpdate = true; U.uFx.value.y = 1;
  }
  const draw = () => {stand(); gut(); U.uLev.value.z = lid(since);};
  const card = () => {
    const box = el('div'); box.append(chips([['elimet', 'Elimet ja suonet'], ['iho', 'Iho'], ['lihas', 'Lihakset'], ['luu', 'Luut']], layer, k => show(k, true)), el('p', '', 'Terve mies seisoo rauhassa. Sydän, hengitys, tasapaino, silmät ja vatsa toimivat yhtä aikaa. Ylhäältä voi valita, mitä näkyy.'));
    return {n:'Lepotila', rows:[['', box],
      ['Sydän ja verenkierto', ['Syke on noin 75/min. Terveillä nuorilla miehillä se oli seistessä 72–78/min ja makuulla 61–65/min.', 'Syke nousee hieman sisäänhengityksessä ja laskee uloshengityksessä, noin ±2,5/min. Vaihtelun suuruus on laskettu mittauksista, ajoitus on mallinnettu.', 'Paineaalto kulkee valtimoissa noin 7,5 metriä sekunnissa. Jalkaterään se ehtii noin 0,2 sekunnissa.']],
      ['Hengitys', ['Hengityksiä on 16/min, kuten seisovilta miehiltä mitattiin.', 'Pallea laskee sisäänhengityksessä noin 1,8 cm.', 'Rinta nousee eteenpäin noin 3 mm ja vatsa noin 5 mm. Ne on mitattu istuvilta miehiltä, joiden kertahengitys oli noin 0,56 litraa. Mallin rintakehä ja vatsa laajenevat yhteensä saman verran (laskettu mallista).']],
      ['Seisominen', ['Paikallaan seisovakin huojuu nilkkojen varassa. Huojunnan keskipoikkeama on noin 2,6 mm eteen ja taakse ja 1,2 mm sivuille. Se on näytetty oikean kokoisena, joten sitä tuskin huomaa.', 'Leveä kantalihas pitää kehoa pystyssä koko ajan, ja kaksoiskantalihas auttaa ajoittain.', 'Reisilihakset työskentelevät seistessä vain noin 2,5 prosentin teholla suurimmasta voimastaan. Näin pientä työtä ei ole väritetty malliin.', 'Kädet roikkuvat rentoina.']],
      ['Silmät', ['Silmät räpähtävät levossa keskimäärin 17 kertaa minuutissa. Yksi räpäys kestää noin 0,3 sekuntia. Räpäysten epätasainen väli on mallinnettu.']],
      ['Vatsa', ['Mahalaukussa kulkee noin 3 supistusaaltoa minuutissa ja ohutsuolessa noin 11. Aaltojen syvyys on mallinnettu.']]],
      src:[{t:'da Cruz ym. 2019, syke, sykevaihtelu ja hengitys makuulla ja seistessä, 37 tervettä miestä', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC6683304/'},
        {t:'Lu ym. 2023, valtimoiden pulssiaallon nopeus', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC10327869/'},
        {t:'Boussuges ym. 2009, pallean liike ultraäänessä (tiivistelmä)', u:'https://pubmed.ncbi.nlm.nih.gov/19017880/'},
        {t:'Takashima ym. 2017, rintakehän ja vatsan liike, 15 tervettä miestä', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC5300799/'},
        {t:'de Freitas ym. 2009, seisomisen huojunta, 10 tervettä aikuista', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC2753839/'},
        {t:'Fok ym. 2020, pohjelihasten työ seistessä (tiivistelmä)', u:'https://pubmed.ncbi.nlm.nih.gov/32401162/'},
        {t:'Tikkanen ym. 2013, reisilihasten työ arjessa', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC3548884/'},
        {t:'Bentivoglio ym. 1997, silmänräpäykset levossa, 150 aikuista (tiivistelmä)', u:'https://pubmed.ncbi.nlm.nih.gov/9399231/'},
        {t:'Talens-Estarellés ym. 2022, räpäyksen kesto', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC8913463/'},
        {t:'Marciani ym. 2001, mahalaukun supistukset magneettikuvauksessa (tiivistelmä)', u:'https://pubmed.ncbi.nlm.nih.gov/11696113/'},
        {t:'Ohutsuolen tahdistus, systemaattinen katsaus', u:'https://pmc.ncbi.nlm.nih.gov/articles/PMC10078404/'}],
      k:'Rytmit ja liikkeiden koot ovat mittausten keskiarvoja, ja ihmisten erot ovat suuria. Huojunta on koottu muutamasta hitaasta aallosta, joiden koko ja nopeus vastaavat mittausta (mallinnettu). Pään ja silmien pieniä liikkeitä, nielemistä ja paksusuolen liikettä ei näytetä. Myöskään maksan sisäisiä suonia ei näytetä tässä.'};
  };
  return {n:'Lepotila', dir, see:() => {F.dressed = false; return SEE[layer = 'elimet']();}, card,
    on() {Object.assign(vital, {blood:1, hr:REST.hr, rr:REST.rr, depth:REST.depth, pwv:REST.pwv}); U.uLev.value.set(REST.rib, REST.belly, 0, 0); for (const g of F.feet()) still[g] = 1; core.fasting = true; t = 0; painted = -9; since = 9; blink = 1.2; draw();},
    life(dt) {const up = U.uBr.value/REST.depth; vital.hr = REST.hr + REST.rsa*(2*up - 1); t += dt; since += dt; if (since > .3 && (blink -= dt) <= 0) {since = 0; blink = 1.2 + Math.random()*4.06;} draw();}, // 0,3 + 1,2 + 2,03 s: 17 blinks a minute on average
    at(s) {t = s; since = 9; painted = -9; draw();}, eyes(s) {since = s; draw();},
    off() {U.uLev.value.set(1, 1, 0, 0); core.fasting = false; F.dressed = false;},
    info:() => `Syke ${fi(vital.hr)}/min · Hengitys ${REST.rr}/min · Pulssiaalto ${fi(REST.pwv/1000, 1)} m/s`};
}
