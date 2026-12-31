# Hartian ja olkavarren lihasten koot (issue #210)

Näillä skripteillä on laskettu hartian, kiertäjäkalvosimen ja olkavarren lihasten koko ja muoto molemmin puolin. Luut, rustot, nivelsiteet, nivelkapselit, sisäelimet ja iho pysyvät paikallaan. Suonet, hermot, imusolmukkeet ja ihonalaisen rasvan sisäpinta väistävät.

Lopputulos on mallissa. Skriptit eivät tuota sitä yhdellä komennolla: välissä on kohta kohdalta tehtyjä korjauksia, jotka valittiin testien ja kuvien perusteella. Osa niistä on luettelossa `viimeistely-olkavarsi.json`, ja luettelon kohdat sopivat vain siihen muotoon, josta ne tehtiin.

- `tavoite-olkavarsi.json`: tavoitekoot, cm³ yhdellä puolella, ja hauislihaksen ja kolmipäisen olkalihaksen pitkän pään paksuuden jakauma. Koot ovat samassa suhteessa kuin 49 miehellä (Riem ym. 2026, https://doi.org/10.1152/japplphysiol.00772.2025). Artikkelin taulukkoa ei ole mukana. Tarkistus: https://doi.org/10.1177/03635465241233706 ja https://doi.org/10.1016/j.jbiomech.2006.11.011. Jakauma on rajattu käsin Visible Human -miehen ja -naisen leikekuvista (https://doi.org/10.5281/zenodo.24544425).
- `pohja-olkavarsi.json`: paikallaan pysyvien osien tarkisteet. `vie.mjs site --tarkista` kertoo, ovatko ne muuttuneet.

Järjestys:

1. `vie.mjs`, `siirto.py`, `vaisto.py`: mallin osat työkansioon, lihakset tavoitekokoon, naapurit väistämään.
2. `silota.py`, `silota_rajaa.py`, `putket_pyoreiksi.py`, `viimeistele.py`: pinta sileäksi, suonet pyöreiksi ja korjaukset luettelosta.
3. `suorista.py`: poimut pois. Työkansiossa pitää olla `omat.json`, jossa ovat käsiteltävien lihasten nimet: `{"lihakset": ["Hauislihas, lyhyt pää"]}`. Myös `omat_painot.py` lukee sen. `kohti.py` palauttaa kohdat, joissa pinta siirtyi liikaa, ja `tayta.py` vajaaksi jääneen lihaksen koon. `sulje_rako.py` kasvattaa olkalihasta hauista vasten kohdassa, johon tuli niiden väliin rako.
4. `tasoita.py` tasoittaa muutoksen vanhaan malliin pintaa pitkin, niin että kuhmut katoavat ja koko säilyy. Se on ajettu olkalihakselle (`OSAT="Olkalihas"`), koska muut olivat jo sileitä. Sen jälkeen `silota_rajaa.py` ja `paikaksi.py`.
5. `omat_painot.py`: jokaiselle siirtyneelle pisteelle sen uuden paikan osuudet luista. Ilman tätä lihas tulee liikkeessä ihon läpi.
6. `uudelle.py`: tulos uudemman mainin päälle. `kirjoita.mjs` ja `../sukuelimet/asenna.mjs` vievät sen malliin.
7. `../varjostus/savyt.py --lihakset`: varjostus uudesta muodosta.

Poimut mittaa `mitta.py`.
