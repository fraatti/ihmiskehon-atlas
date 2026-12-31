# Selän ja niskan lihasten koot (issue #210)

Samaa menetelmää kuin reidessä ja pakarassa (`../README.md`), mutta selän omilla tavoitteilla ja omilla versioilla skripteistä. Aja skriptit muuttujalla `ALUE=selka`. Luut, siteet, elimet ja iho pysyvät paikallaan.

- `tavoite-selka.json`: tavoitekoot (cm³ yhdellä puolella, `sovittu`), poikkipinnan jakauma korkeuden mukaan (`jakauma_z`), paikallaan pysyvät osat ja osien alueet. `pohja-selka.json`: paikallaan pysyvien osien tarkisteet.
- `selka.sh <työkansio>`: laskenta `vie.mjs`:n jälkeen (siirto, erottaminen, tasoitus, suonet). `kiinni.py` palauttaa kiinnityskohdat luuhun.
- `korjaa.py` korjaa testien `kerros`, `suonet` ja `puolet` löytämät kohdat. Aja testit ja se vuorotellen, kunnes kohtia ei ole.
- Pinta: `poimut.mjs` etsii itsensä läpi menevät kohdat, `siloita_poimut.py`, `kasvata.py`, `paikkaa.py`, `peru_poimut.py`, `tasoita.py`, `veda.py` ja `tayta_kuopat.py` korjaavat niitä. `peilaa.py` ja `tasaa.py` tekevät puolet samanlaisiksi.
- Uudet kolmiot: `uusi_pinta.py` tekee venyneelle lihakselle uuden tasaisen pinnan, `tartu.py` vie sen reunat takaisin luuhun, `leikkaa_reuna.py` leikkaa piikikkään reunan ja `korvaa.mjs` kirjoittaa osan luupainoineen.
- `uudelle.py` siirtää valmiin tuloksen uudemman mallin päälle. `kirjoita.mjs` ja `../../sukuelimet/asenna.mjs` vievät tuloksen malliin.
- Lopuksi varjostus: `../../varjostus/savyt.py --lihakset` muuttuneille lihaksille.

Python tarvitsee paketit numpy, scipy, numba, scikit-image, manifold3d ja fast-simplification.

Tavoitteiden lähteet (vain mitat, ei aineistoa eikä taulukoita): koot Riem ym. 2026 (https://doi.org/10.1152/japplphysiol.00772.2025), Izumoto ym. 2019 (https://doi.org/10.1371/journal.pone.0214752), Krkoška ym. 2024 (https://doi.org/10.21037/qims-23-1796) ja Akgün ym. 2024 (https://doi.org/10.1177/03635465241233706). Selän ojentajien ja leveän selkälihaksen poikkipinnat nikamittain Anderson ym. 2012 (https://doi.org/10.1016/j.jbiomech.2011.10.004). Alempi takimmainen sahalihas on arvioitu mitoista Loukas ym. 2008 mukaan (mitat vainajista, pituus x leveys x paksuus, https://doi.org/10.1007/s00276-008-0305-x). `ryhmat` on laskennan välitavoite, joka on tahallaan suurempi, koska lihakset pienenevät erotettaessa. Varsinainen tavoite on `sovittu`.

## Pinta sileäksi (sileys/)

1. `tasoita.py W <vanha malli> 20` tasoittaa muutoksen vanhaan malliin pintaa pitkin (lihakset, joiden kolmiot ovat ennallaan, `tavoite.json`).
2. `VAIHE=lihakset vaisto.py`, jotta lihakset eivät mene toistensa sisään.
3. `sekoita.py W <taitteeton muoto> <silotettu muoto> x1 <muoto.mjs:n ja naapurit.mjs:n tuloste> [osat, jotka palaavat kokonaan]` palauttaa taitteettoman muodon taitteiden, terävien särmien ja irronneiden kiinnitysten kohdalle. Ilman tätä ohuisiin ja paljon kasvaneisiin lihaksiin jää satoja taitteita.
4. `korjaa.py` ja `peru_poimut.py` vuorotellen, kunnes `kerros.mjs`, `suonet.mjs` ja `puolet.mjs` menevät läpi, sitten `tyokalut/varjostus/savyt.py --lihakset`.
