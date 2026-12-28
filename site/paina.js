// Every press of a button is answered on the screen first. The button lights up when it is touched, the choice is painted, and only after that picture does the work of the press begin.
// A new tab or a new item in a list replaces an earlier choice that has not started yet; switches are never dropped. If the work goes on for over 0.3 s, a soft glow pulses on the button (atlas.css); it runs beside the page and moves even while the page is busy.
const OWN = 'dialog *,#jaam *,#jaa,#hakun,#retry,[data-heti]'; // these need the press itself: sharing, copying and the keyboard of a phone are only allowed inside it
const CHOICE = '#modes button,.pick'; // one of these at a time

/* idle: tells whether the picture of the work is finished */
export function presses(idle, now = () => performance.now()) {
  let list = [], own = false, hold = 0, due = false, runs = 0; const lit = new Set();
  const button = e => {const b = e.target?.closest?.('button'); return b && !b.disabled ? b : null;};
  const painted = f => {let n = 0; const go = () => {if (!n++) f();}; requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(go))); setTimeout(go, document.hidden ? 0 : 400);}; // the picture is out when the next frame has begun
  const off = b => {lit.delete(b); b.classList.remove('valitaan'); for (const g of document.querySelectorAll('.vaihtuu')) if (![...lit].some(x => g.contains(x))) g.classList.remove('vaihtuu');};
  const wait = (b, me) => {const t = now(); let n = 0; const look = () => {if (me.off) return; if (++n > 2 && idle(me.n) || now() - t > 5000) off(b); else requestAnimationFrame(look);}; requestAnimationFrame(look);};
  const run = () => {due = false; hold = 0; const L = list; list = []; for (const o of L) {const me = {n:++runs}; const old = o.b.press; if (old) old.off = true; o.b.press = me; own = true; try {o.b.dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true, composed:true, view:window, detail:o.e.detail, clientX:o.e.clientX, clientY:o.e.clientY}));} finally {own = false; wait(o.b, me);}}};
  addEventListener('pointerdown', e => {const b = button(e); if (!b) return; b.classList.add('painuu'); hold = now(); const up = x => {hold = x.type === 'pointerup' || due ? now() : 0; b.classList.remove('painuu'); for (const n of ['pointerup', 'pointercancel']) removeEventListener(n, up, true);}; for (const n of ['pointerup', 'pointercancel']) addEventListener(n, up, true);}, true); // a finger that stays or slides off lets the pictures go on after a quarter of a second
  addEventListener('click', e => {
    const b = button(e); if (own || !e.isTrusted || !b || b.matches(OWN)) return; e.stopImmediatePropagation(); e.preventDefault();
    if (b.matches(CHOICE)) {for (const o of list) if (o.b.matches(CHOICE) && o.b !== b) off(o.b); list = list.filter(o => !o.b.matches(CHOICE)); b.parentElement.classList.add('vaihtuu');}
    list.push({b, e}); lit.add(b); b.classList.add('valitaan'); hold = now(); if (!due) {due = true; painted(run);}
  }, true);
  document.addEventListener('touchstart', () => {}, {passive:true}); // without a listener an iPhone never shows a button as pressed
  return {get first() {return hold > 0 && now() - hold < 250;}}; // the answer to a press is not on the screen yet: nothing else is drawn before it
}
