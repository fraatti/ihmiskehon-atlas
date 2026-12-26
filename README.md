# Ihmiskehon atlas

Suomenkielinen kolmiulotteinen anatomian atlas selaimeen. Yli 1 200 rakennetta, jotka voi räjäyttää, leikata ja eristää. Raajoja voi liikuttaa, ja lihasten kuormitus lasketaan liikkeen aikana. Mukana on mitattuja liikkeitä, elintoimintoja, urheiluvammoja, sairauksia, ihon rakenne, ikääntyminen, kipukartta ja visa.

Opetuskäyttöön, ei diagnoosiin.

## Käyttö

Sivu on kansiossa `site/`. Se tarvitsee vain tiedostopalvelimen:

```bash
npx serve site
```

## Rakenne

| Tiedosto | Tehtävä |
|---|---|
| `site/atlas.js` | näkymä, valinta, räjäytys, leikkaus, haku |
| `site/ydin.js` | piirto: varjostimet, luurangon taivutus, aineiston purku |
| `site/toiminnot.js` | liike, elintoiminnot, vammat, kipu, ikääntyminen, visa |
| `site/liike.js` | tuki- ja liikuntaelinmalli ja lihasvoimien ratkaisu |
| `site/laskuri.js` | ratkaisun ajo taustasäikeessä |
| `site/ihopala.js` | ihon leikkausmalli |
| `site/kuvaaja.js` | mittauskäyrät |
| `site/data/` | muodot, liikkeet ja tutkimustiedot lähteineen |
| `tyokalut/` | aineiston käsittelyn skriptit |

Muotojen käsittely kulkee järjestyksessä `add.py`, `parts.py`, `ihovaihto.py`, `bake2.py ao`, `bake2.py flow`, `contact2.py`, `bake2.py write`, `weights.py` ja `pack.mjs`. Alkuperäiset aineistot eivät ole repossa kokonsa vuoksi, joten ne pitää ladata alla olevista lähteistä. Pitkien suonten ja hermojen jako taipuviksi on tiedostossa `jako.py`. Skriptit ovat työversioita, ja polut pitää sovittaa omaan koneeseen.

## Mitattua ja mallinnettua

- Mitatuiksi merkityt liikkeet on tallennettu ihmisiltä ja sovitettu tähän kehoon.
- Lihasten kuormitus on laskettu arvio, ei mittaus.
- Ruoansulatuksen ajat ja virtsan määrät ovat julkaistuista mittauksista. Lukujen välissä liike on piirretty tasaisena.
- Rypyt, harmaantumisen eteneminen, ryhti ja vaivojen kuvat ovat havainnollistuksia.

Lähteet ovat datatiedostoissa ja näkyvät jokaisen osion tiedoissa.

## Lisenssit

Muodot ja niistä johdettu aineisto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Katso `LISENSSIT.md`.
