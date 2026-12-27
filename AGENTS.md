# Ohjeet tekijöille ja agenteille

Suomenkielinen 3D-anatomian atlas miehen kehosta. Sivu: https://tonihoohoo.github.io/ihmiskehon-atlas/. Toiveet ja niiden tila ovat tiedostossa [TOIVEET.md](TOIVEET.md). Tekniikan kuvaus on [README.md:ssä](README.md).

## Säännöt

1. **Lähde ensin.** Muodot, mitat, ajat ja luvut otetaan mitatusta aineistosta tai julkaistusta tutkimuksesta. Jos osan muodolle tai kululle ei löydy lähdettä, sen saa muotoilla yleisen anatomisen tiedon mukaan niin, että se näyttää oikealta. Silloin osan kuvauksessa lukee, että muoto perustuu yleiseen anatomiseen tietoon eikä sitä ole mitattu. Sama koskee muitakin hankalia kohtia, kuten liikkeiden tekniikkaa, toimintojen kulkua ja kuvien ulkonäköä: vakiintunutta yleistietoa saa käyttää, kun se merkitään. Tarkkoja lukuja, tutkimustuloksia ja lähdeviitteitä ei koskaan keksitä.
2. **Mallinnettu merkitään.** Mitoista rakennetun osan nimeen tulee "(mallinnettu)" ja kaaviomaiseen "kaavamainen". Rakennettu liike kertoo sen kortissaan (`mitattu: false`, `huom`).
3. **Lähde avataan.** Kirjaa, avattiinko lähde vai nähtiinkö siitä vain hakutulos. Älä kierrä bottitarkistuksia, estoja tai kirjautumista.
4. **Lisenssi.** Aineiston pitää sopia lisenssiin CC BY-SA 4.0 (CC0, CC BY, CC BY-SA, MIT, Apache; ei NC eikä ND). Lisää lähde tiedostoon `LISENSSIT.md` ja sivulle Tietoa mallista (`site/data/tietoa.json`).
5. **Suomi on oikeaa ja selkeää.** Käytä vakiintuneita anatomian termejä. Jos suomenkielistä nimeä ei voi tarkistaa, käytä latinaa.
6. **Vain mies** on nyt näkyvissä. Naisen malli on tallessa, eikä siihen kosketa.
7. **Repo on julkinen.** Ei henkilötietoja, potilastietoja eikä kenenkään omia vaivoja. Potilaskuvat vain avoimista artikkeleista lisenssin mukaan.
8. **Kielletyt aineet:** vaikutukset ja haitat kerrotaan, annoksia, hankintaa tai testien kiertämistä ei.

## Muutoksen vaiheet

1. Tee muutos ja katso se itse kuvista: läheltä, kaukaa, puhelimen ja tietokoneen koossa.
2. Jos muutit muotoja, katso osa myös leikattuna kolmesta suunnasta ja liikkeessä (kyykky, kädet ylhäällä).
3. Jos muutit liikettä, tee **tiheä kuvasarja** peräkkäisistä hetkistä koko liikkeestä ja nopeista kohdista kuva kuvalta, ja mittaa nykäykset, jalkojen ja käsien liukuminen ja silmukan sauma. Yksi pysäytyskuva ei riitä.
4. Aja testit: `node testit/data.mjs` ja `node testit/sivu.mjs`.
5. **Kuvatarkistus on pakollinen ennen jokaista vientiä.** Vakiokuvat verrataan hyväksyttyihin. Muuttunut kuva hyväksytään vasta, kun joku on katsonut sen.
6. Päivitä `TOIVEET.md` ja tarvittaessa README, lisenssit ja puutelista (`site/data/tietoa.json`).

Mittaustulos ilman kuvaa ei riitä, eikä kuva ilman mittausta, kun kyse on liikkeestä tai nopeudesta. Kerro myös, mitä jäi tarkistamatta.

## Versiot

Versio on tiedoston `site/data/tietoa.json` kohdassa `versio`. Kun kokonaisuus valmistuu, nosta numero, kirjoita muutokset tiedostoon `MUUTOKSET.md` ja tee samanniminen Git-tagi (`v0.9.0`). Pikkukorjauksia ei tarvitse numeroida erikseen.

## CI

GitHub Actions ajaa testit jokaisesta viennistä, ja sivu päivittyy vasta, kun ne menevät läpi. Koko ajon tavoite on alle kolme minuuttia: nopeat tieto-, liike- ja rakennetestit ajetaan rinnakkain, ja selaintesti avaa sivun kerran. Hidas kuvavertailu ajetaan omalla koneella ennen vientiä, ei CI:ssä. Älä lisää CI:hin testiä, joka pidentää ajon tavoitteen yli.

## Tekniikka lyhyesti

- Staattinen sivu ilman käännösvaihetta: tavalliset JS-moduulit, three.js jsDelivristä, oma piirtoydin `site/ydin.js`.
- Muodot: millimetrejä, z ylös, +x kehon vasen, eteen −y. Näkymässä (x, z, −y) desimetreinä.
- `site/data/osat.json` luettelee osat. Järjestystä ei saa muuttaa, koska muu aineisto viittaa järjestysnumeroihin: uudet osat vain loppuun.
- Muototiedostot ovat muodossa `data/*.muoto.json` (gzip + base64). Niiden tunnisteet ovat `site/index.html`:n muuttujassa `LEIMAT`, jotta selain osaa hakea uuden version.
- Paikallisesti ja osoitteessa `?testi` sivu antaa testeille olion `window.atlas`.
- Tavoite: 60 kuvaa sekunnissa MacBook Air M1:llä ja iPhonella, muisti alle 500 Mt puhelimessa. Mittaa oikealla laitteella ennen kuin sanot jotain nopeaksi.
- Koodi, jossa kommentit ovat englanniksi ja käyttöliittymän teksti suomeksi, on tapa koko repossa.

## Milloin osa on riittävän tarkka

- Ihmisten rakenne vaihtelee luonnostaan. Koon, muodon ja sijainnin ei tarvitse olla millilleen, kunhan ne ovat normaalin vaihtelun rajoissa ja osa näyttää oikealta.
- Kun lähde ei ratkaise asiaa tai hiominen ei enää näy kuvassa, käytä yleistä anatomiatietoa ja siirry seuraavaan. Kaksi yritystä ilman näkyvää parannusta riittää.
- Tarkkana pidetään sitä, minkä katsoja näkee virheenä: osa tulee ihon läpi, on irti, menee toisen sisään, on väärällä puolella tai kiinnittyy väärään paikkaan.
- Muutaman millimetrin ylitys, jota ei näe kuvasta missään asennossa, ei estä vientiä.

## Mikä malli mihinkin työhön

Valitse kevyin malli, joka selviää työstä. Nosta tasoa vasta, kun kevyempi on epäonnistunut tai työ kuuluu selvästi raskaammalle.

| Malli | Milloin |
|---|---|
| Haiku | Luettelot, lähteiden ja linkkien tarkistus, nimien ja termien vertailu, tekstien läpikäynti |
| Sonnet | Testit, kuvien katselu, käyttöliittymä, välineet ja laitteet, rajatut korjaukset, toimintojen koeajo |
| Opus | Anatomian mallinnus, muodon ja liikkeen laskenta, varjostimet, vaikeat viat ja yhdistäminen |
| Fable | Vain kun Opus ei ole onnistunut tai omistaja pyytää |

- Kesken olevaa työtä jatkaa sama agentti samalla mallilla. Uusi agentti vain uuteen aiheeseen.
- Jos kevyempi malli epäonnistuu kahdesti samassa kohdassa, siirrä työ seuraavalle tasolle ja kerro sille, mitä on jo kokeiltu.
- Pyydä lyhyt raportti (enintään noin 120 sanaa) ja kuva tai mittaus todisteeksi.

## Usean agentin työ

- Yksi pieni kokonaisuus kerrallaan: yksi osa tai alue, testattuna, noin 30–45 minuutissa. Valmis pala luovutetaan heti, eikä se odota muita.
- Kukin työskentelee omalla kopiollaan ja toimittaa asennusskriptin, joka muuttaa vain omat osansa tunnuksen mukaan, pysähtyy ristiriitaan eikä tee toisella ajolla mitään.
- Muutokset yhdistetään yksi kerrallaan, ja jokaisen jälkeen ajetaan testit ja katsotaan kuvat.
- Enintään muutama selain yhtä aikaa. Pysäytä vain omat ohjelmasi, prosessin numerolla.

## Testit

- `testit/data.mjs`, `liike.mjs`, `rakenne.mjs` ja `lapi.mjs` ajetaan CI:ssä jokaisella viennillä. `sivu.mjs` avaa sivun selaimessa.
- `testit/kuvat.mjs --osa 1/4` … `4/4` vertaa kuvia hyväksyttyihin. Aja se ennen vientiä, kun malli tai piirto muuttuu, ja katso muuttuneet kuvat itse.
- Kun korjaat vian, joka voidaan mitata, lisää samalla testi, joka olisi löytänyt sen. Varmista, että testi epäonnistuu vanhalla versiolla. Älä testaa asioita, jotka vain toistavat koodin.
- Laskenta ja logiikka testataan yksikkötesteillä tiedostossa `testit/yksikko.mjs`. Niiden pitää valmistua muutamassa sekunnissa.
- Tunnetut viat ovat tiedostossa `testit/viat.json` ja mitat kansiossa `testit/taso/`. `--paivita` hyväksyy vain parannukset. `--pakota` hyväksyy myös huononnukset, joten käytä sitä vain, kun muutos on katsottu kuvista ja tarkoitettu.
