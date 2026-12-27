// "Lisää ympäriltä": a slider that brings back what surrounds the chosen part, one layer at a time.
import * as T from 'three';
// around an organ the other organs and vessels come first, around the rest the bones
const ORDER = {luu:[['', 'Luut', 'Siteet ja rustot', 'Lihakset ja jänteet', 'Suonet, hermot ja muut', 'Ihon ääriviiva'], {bone:1, tooth:1, lig:2, cart:2, muscle:3}, 4], elin:[['', 'Elimet ja suonet', 'Luut', 'Siteet ja rustot', 'Lihakset ja jänteet', 'Ihon ääriviiva'], {bone:2, tooth:2, lig:3, cart:3, muscle:4}, 1]};
const ARM = new Set(['kasi', 'kasivarsi']), LEG = new Set(['jalka', 'jalkatera']);
export function around({parts:all, set, moved}) {
  const box = document.createElement('div'), t = document.createElement('span'), r = document.createElement('input'), o = document.createElement('output');
  box.id = 'ymp'; box.hidden = true; t.textContent = 'Lisää ympäriltä'; Object.assign(r, {type:'range', min:0, max:5, step:1, value:0}); r.setAttribute('aria-label', 'Lisää osia ympäriltä'); box.append(t, r, o); document.body.append(box);
  // on a phone the strip at the bottom is hidden during an injury: its explode and cut controls move in here, one at a time
  const pick = document.createElement('div'), tabs = [['osat', 'Lisää osia'], ['auki', 'Räjäytä'], ['halki', 'Leikkaa']].map(([k, n]) => {const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.dataset.k = k; b.onclick = () => choose(k); pick.append(b); return b;});
  const bar = document.getElementById('bar'), big = bar.querySelector('.big'), cut = bar.querySelector('.cut'), lab = document.getElementById('lab'); pick.className = 'tapa'; box.prepend(pick);
  const choose = k => {box.dataset.tapa = k; for (const b of tabs) b.setAttribute('aria-pressed', b.dataset.k === k);}; choose('osat');
  function place(inside) {if (inside === (big.parentNode === box)) return; if (inside) box.append(big, cut); else {bar.insertBefore(big, lab); bar.insertBefore(cut, lab);} box.classList.toggle('kaikki', inside);}
  let base = null, opt = {}, lists = [], was = 0, order = ORDER.luu;
  function near() { // the parts around the first ones, sorted by layer
    const L = (opt.core || base).filter(p => p.s !== 'skin'), b = new T.Box3(); for (const p of L) b.union(p.rbox);
    const size = b.getSize(new T.Vector3()).length(), side = b.min.x > .2 ? 1 : b.max.x < -.2 ? -1 : 0, arm = L.every(p => ARM.has(p.r)), hand = L.every(p => p.r === 'kasi'), leg = L.every(p => LEG.has(p.r)), shoulder = b.max.y > 12.6;
    const wide = b.clone().expandByScalar(Math.min(1.3, Math.max(.6, size*.35)));
    const fits = p => {
      if (!p.m || p.ham !== undefined || p.s === 'skin' || p.s === 'fatv') return false; const x = p.rc.x > .2 ? 1 : p.rc.x < -.2 ? -1 : 0; if (side && x && x !== side) return false;
      if (hand ? !ARM.has(p.r) : arm ? !ARM.has(p.r) && !(shoulder && p.rbox.max.y > 12 && !LEG.has(p.r)) : ARM.has(p.r) && !(b.max.y > 12.6 && p.rbox.max.y > 12.6)) return false;
      if (leg && !LEG.has(p.r) && !(b.max.y > 7.6)) return false; return wide.intersectsBox(p.rbox) || hand && p.r === 'kasi';
    };
    const out = [0, 1, 2, 3, 4, 5].map(() => []); for (const p of all()) if (fits(p)) out[order[1][p.s] || order[2]].push(p); return out;
  }
  const label = n => o.textContent = n || !opt.first ? order[0][n] || 'Vain tämä' : opt.first;
  function go(n) {
    if (!base) return; if (!lists.length) lists = near(); r.value = n; label(n);
    const S = new Set((n || !opt.core ? base : opt.core).map(p => p.k)); for (let i = 1; i <= Math.min(n, 4); i++) for (const p of lists[i]) S.add(p.k);
    const skin = n > 4 ? all().filter(p => p.en === 'skin' || p.id === 'FMA7163').map(p => p.k) : [];
    set(S, skin, n); if (!was !== !n) moved(n, n ? [...base, ...lists[1].filter(p => base.some(q => q.r === p.r))] : opt.core || base, opt); was = n;
  }
  r.oninput = () => go(+r.value);
  return {box, place, start(parts, options = {}) {base = parts; opt = options; order = ORDER[parts.some(p => /^(bone|tooth|lig|cart|muscle)$/.test(p.s)) ? 'luu' : 'elin']; lists = []; const n = was = opt.at || 0; r.value = n; label(n); tabs[0].hidden = !!opt.bare; box.classList.toggle('paljas', !!opt.bare); choose(opt.bare ? 'auki' : 'osat');}, clear() {base = null;}, get on() {return !!base;}, go};
}
