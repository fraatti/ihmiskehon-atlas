# Käden ja jalkaterän omien lihasten koot (issue #210)

Skriptit, joilla 25 lihasta molemmin puolin sovitettiin mitattuun kokoon ja oikeaan muotoon. Luut, rustot, nivelsiteet, nivelkapselit, jännekalvot, pitkien lihasten jänteet ja iho pysyvät paikallaan. Lihasten vieressä kulkevat suonet ja hermot siirtyvät.

**Ajoa ei voi toistaa yhdellä komennolla.** Viimeistely tehtiin kierroksina testien tulosten ja kuvien mukaan, joten uusi ajo ei anna täsmälleen samoja pintoja. Valmiin tuloksen siirtää uudemman mallin päälle `siirra_uuteen.py`.

Ympäristö: `W` on työkansio (`m0/` = malli vietynä komennolla `ALUE=kasijalka node ../vie.mjs <site> $W/m0` ja sen jälkeen `raw.mjs`, `site0/` = kopio mallista, `osat/` = tulos), `REPO` on tämän repon juuri ja `ATLAS_NPM` kansio, johon on asennettu `meshoptimizer`. Python: numpy, scipy, numba, scikit-image, scikit-fmm, fast-simplification, trimesh, rtree, pillow. Aja skriptit työkansiosta, johon ne on kopioitu.

## Vaiheet

1. `rajat.py` (jalkaterä) ja `rajath.py` (käsi): lihasten rajat, jotka on piirretty Visible Human -miehen leikekuviin (VHP-WholeBody-Volumes, CC BY 4.0, https://doi.org/10.5281/zenodo.24544425).
2. `prior.py` ja `priorh.py`: vievät rajat tämän mallin luihin.
3. `kasvu.py`: jakaa tilan vierekkäisille lihaksille rajojen mukaan niin, että koot osuvat tavoitteisiin (kirjattu skriptin alkuun). Luut, siteet, jänteet, jännekalvot ja iho ovat seiniä.
4. `verkot.py`: tekee pinnat, painot, varjostuksen ja säikeiden suunnat. Vasen puoli on oikean peilikuva.
5. `suoni.py` ja `suoni_n.py`: siirtävät suonet ja hermot lihasten väliin. `suoni_ulos.py` vie yhden suonen ulos lihaksesta, ja `py.sh` palauttaa putket pyöreiksi.
6. Viimeistely: `kohdille.py` (lihakset kiinnitysalueilleen), `siloita.py` (itsensä läpi menevä pinta uudeksi), `ohenna.py` (nelikulmaisen jalkapohjalihaksen kantapään päät), `kapselista.py` (päät ulos nivelkapselista), `tasoita.py` (ylimääräiset kielekkeet ja lihasvatsojen väliset sillat pois), `oikaise.py` (pieni taite auki), `siisti2.py` (korjaa testin `kerros.mjs` löytämät kohdat), `vika.py` (irronnut naapuri takaisin kiinni).
7. Pinta sileäksi: `yhdessa.py` tasoittaa peukalon ja pikkusormen tyven lihakset yhdessä, `sovita.py` vie vanhan pinnan hienon muodon uudelle koolle ja paikalle, ja `liita.py` tekee siitä yhden ehjän pinnan, joka ei mene luiden, siteiden eikä naapurilihasten sisään (`kaikki.txt` = lihakset kahdessa ryhmässä). `liita.py` lukee kansiot `varm/osat24` (ennen tasoitusta), `varm/osat25` (tasoituksen jälkeen) ja `varm/osat26` (`sovita.py`:n tulos). Sen jälkeen `siisti2.py` uudelleen, ja `veda.py` tuo jänteen pään takaisin luun viereen.
8. `sulje.sh`, `../../varjostus/savyt.py --lihakset --ilman` (kämmenen ja jalkapohjan jännekalvot), `putki_f1.py` ja `tekstit.py`: lopullinen malli, varjostus, suonten ja hermojen kevyt pinta ennalleen ja kuvaukset. `putki_f1.py` tarvitsee kansion `raw_b/`, johon vanha malli on purettu skriptillä `../../sukuelimet/pura.mjs --kaikki`. Ilman sitä ohuet hermot näkyvät kaukaa katkonaisina.

Tarkistus: `m.sh` (testit muoto, naapurit ja kerros), `kpl.py` (katkesiko ohut jänne), `raot_kj.py` (aukot lihasten välissä), `katso.py` (jokainen lihas yksinään ennen ja nyt).

## Mistä koot ovat

- Jalkaterä: isovarpaan loitontaja, lyhyt koukistaja ja lähentäjä, varpaiden lyhyt koukistaja, nelikulmainen jalkapohjalihas ja pikkuvarpaan loitontaja: 17 nuoren miehen magneettikuvien keskiarvo (Kusagawa ym. 2022, https://doi.org/10.1186/s13047-022-00532-9). Muut: arvio 11 vainajan jalan (Kura ym. 1997, https://pubmed.ncbi.nlm.nih.gov/9294659/) ja yhden naisen magneettikuvien (Franettovich Smith ym. 2021, https://doi.org/10.1186/s12891-020-03926-7) väliltä.
- Käsi: kaikki ovat arvioita vainajilta mitattujen kokojen väliltä (Jacobson ym. 1992, https://doi.org/10.1016/0363-5023(92)90446-v; Mirakhorlo ym. 2016, https://doi.org/10.1080/23335432.2016.1191373; Kerkhof ym. 2018, https://doi.org/10.1111/joa.12877). Elävien nuorten miesten kokoja lihas kerrallaan ei löytynyt.
- Leikekuvien miehestä on otettu vain muoto ja paikka, ei kokoa.

## Vajaaksi jäivät

Tila loppuu, kun luut, siteet, jännekalvot ja iho pysyvät paikallaan (cm³, nyt / tavoite): pikkuvarpaan loitontaja 5,8 / 12 (mitattu 16), kämmenenpuoleiset luuvälilihakset 2,0 / 4,2, peukalon lyhyt loitontaja 2,2 / 3,5, pikkusormen vasta-asettaja 2,0 / 3,8, peukalon vasta-asettaja 3,2 / 4,0. Pinnan tasoitus pienensi lihaksia muutaman prosentin, koska sileä muoto on tärkeämpi kuin viimeinen kuutiosentti.
