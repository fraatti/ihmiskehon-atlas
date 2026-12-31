<!-- claude-projects-attribution: {"github_login":"fraatti"} -->
_Requested by **Tero** · [project thread](https://claude.ai/code/project/chan_01Ts2mtgeKHxXkGhhjmdeGKj?thread=cmsg_01Ts2mtgeKHxXkGhhjmdeGKj8PKiSBWz3qJUNa8fBeiueJ)_

## Mitä muuttui

Reiden ja pakaran lihakset ovat nyt oikean kokoisia, oikeilla paikoillaan ja oikean muotoisia. Liittyy issueen #210. Tämä on kerroksen 3 (#186) ensimmäinen vaihe: loput päällekkäisyydet kannattaa korjata vasta tämän päälle.

- **Koko:** samat suhteet kuin 49 mitatulla miehellä (Riem ym. 2026). Lihakset ovat 0–5 % tavoitteen yläpuolella ja molemmin puolin noin prosentin sisällä samat. Ulompi ja keskimmäinen reisilihas ovat laskettuina yhteen 7 % yli, koska ne menevät osittain päällekkäin (katso epävarmat kohdat).
- **Paikka ja muoto:** reisi oikeiden ihmisten poikkileikkauksista (Visible Human -mies ja -nainen, Andreassen ym. 2023). Vanhassa mallissa esimerkiksi takareiden lihasten järjestys ja jakauma ylhäältä alas poikkesivat kummastakin.
- **Pakara:** viiden miehen tietokonekuvista (CT COLONOGRAPHY). Sama mies on kuvattu sekä selällään että vatsallaan. Selällään pakara litistyy, joten muoto on näiden keskiarvo.
- **Paikallaan pysyvät** luut, rustot, nivelsiteet, nivelkapselit, sisäelimet, iho ja muut lihakset (ihon pinta ei muutu lainkaan). Lihasten päät ovat entisissä kiinnityskohdissaan. Suoliluu-sääriside ja nelipäisen reisilihaksen jänne laskeutuvat uusien lihasten päälle. Suonet, hermot ja imusolmukkeet väistävät lihaksia, ja jalan ihonalaisen rasvan sisäpinta antaa niille tilaa (rasvaa on jalassa 10 % ja vartalossa 0,5 % vähemmän).

| cm³ yhdellä puolella | Ennen | Nyt |
|---|---|---|
| Iso pakaralihas | 530–532 | 734–738 |
| Keskimmäinen pakaralihas | 256–257 | 276–277 |
| Pieni pakaralihas | 129 | 86–87 |
| Leveän peitinkalvon jännittäjä | 59 | 61–62 |
| Suora reisilihas | 354 | 218 |
| Ulompi reisilihas | 537–541 | 720–721 |
| Keskimmäinen reisilihas | 261–263 | 311–313 |
| Sisempi reisilihas | 271 | 391 |
| Räätälinlihas | 66 | 128 |
| Kaksipäinen reisilihas, pitkä pää | 457–458 | 181–182 |
| Kaksipäinen reisilihas, lyhyt pää | 66 | 93 |
| Puolijänteinen lihas | 134–138 | 171 |
| Puolikalvoinen lihas | 316–318 | 211 |
| Iso lähentäjälihas | 429–431 | 484 |
| Pitkä lähentäjälihas | 108 | 137 |
| Lyhyt lähentäjälihas | 46 | 79 |
| Harjannelihas | 45 | 53 |
| Hoikkalihas | 91 | 83 |
| Pienin lähentäjälihas (mitattu yhdessä ison kanssa) | 13 | 5 |

Muutos on ajettavissa uudelleen: `sh tyokalut/lihaskoot/aja.sh` (noin puolitoista tuntia, ohje kansion README:ssä). Valmis tulos syntyi usean ajon aikana, joten uusi ajo ei anna pisteittäin samaa mallia. Yhdistämiseen riittävät osat kansiossa `muutokset/`. Kun main muuttuu muualta, `uudelle.py` siirtää valmiin tuloksen uuden mallin päälle parissa minuutissa.

`tyokalut/sukuelimet/asenna.mjs` sai yhden korjauksen: kosketuskohdat luetaan nyt siirtyneen osan uudesta paikasta. `site/data/sairaudet.json`: laskimotukoksen merkit seuraavat laskimoaan. `site/data/vammat.json`: takareiden, etureiden ja lähentäjän revähdyksen merkit ovat taas lihastensa sisällä. `site/data/tietoa.json`: puutelistassa ei enää mainita reittä ja pakaraa.

Lähteet on lisätty tiedostoihin `LISENSSIT.md` ja `site/data/tietoa.json`: Andreassen (CC BY 4.0) ja CT COLONOGRAPHY (CC BY 3.0). Riemin artikkeliin on vain viittaus, taulukkoa ei ole mukana.

![Reisi ja pakara edestä ja takaa sekä koko keho takaa, ylhäällä ennen ja alhaalla nyt](https://raw.githubusercontent.com/fraatti/ihmiskehon-atlas/kuvat/lihasten-koot/pr1.jpg)

Reiden poikkileikkaukset kolmelta korkeudelta ja kyykky, ylhäällä ennen ja alhaalla nyt:

![Poikkileikkaukset ja kyykky, ennen ja nyt](https://raw.githubusercontent.com/fraatti/ihmiskehon-atlas/kuvat/lihasten-koot/pr2.jpg)

## Tarkistettu

- [x] Aihe on yksi, ja haara on ajan tasalla mainin kanssa
- [x] Testit ajettu paikallisesti: kaikki CI:n mallitestit menevät läpi, myös uudet `muoto`, `naapurit` ja `osaluettelo`. Selaintesteistä `sivu.mjs` 2/2 hylkää täällä kohdan "ohjaus läheltä" myös muuttamattomalla mallilla.
- [x] Kuvat katsottu itse: kaikki muuttuneet osat yksitellen (`osakuvat.mjs`), jalka edestä, takaa ja sivulta sekä kyykky, maastaveto, askelkyykky ja tanssi. 52 vakiokuvaa muuttui. Ne on katsottu, ja uudet ovat kansiossa `testit/hyvaksytyt`.
- [x] 3D-muotoja muutettu: kyllä, 107 osaa kansiossa `muutokset/` (luettelo alla)
- [x] Versionumeroon ja MUUTOKSET.md:hen ei ole koskettu

Mittaukset (`kerros.mjs`), ennen ja nyt:

| Kerros | Tarkistettavia | Yli 3 mm |
|---|---|---|
| 1 luut, 2 rustot ja nivelsiteet | 0 ja 0 | 0 ja 0 |
| 3 lihakset ja jänteet | 810 ja 828 | 272 ja 262 |
| 5 sisäelimet | 35 ja 33 | 5 ja 3 |
| 6 valtimot ja laskimot | 889 ja 911 | 60 ja 59 |
| 7 hermot ja imukudos | 480 ja 500 | 15 ja 13 |

Pieniä kohtia tuli siis hieman lisää, mutta syviä on vähemmän. Irti olevia suonten ja hermojen päitä on vähemmän kuin ennen (35 ja 34 sekä 170 ja 157). Uudet tasot (`testit/taso/`) on hyväksytty lihas kerrallaan, ja syyt ovat tiedostoissa.

<details><summary>Muuttuneet osat</summary>

| Osa | Muutos | Kolmioita | Muuttuneet tiedot |
|---|---|---|---|
| Iso pakaralihas R (FMA22328) | muoto | 3850 |  |
| Iso pakaralihas L (FMA22329) | muoto | 3854 |  |
| Keskimmäinen pakaralihas R (FMA22330) | muoto | 3542 |  |
| Keskimmäinen pakaralihas L (FMA22331) | muoto | 3488 |  |
| Pieni pakaralihas R (FMA22332) | muoto | 3228 |  |
| Pieni pakaralihas L (FMA22333) | muoto | 3186 |  |
| Räätälinlihas R (FMA22354) | muoto | 4292 |  |
| Räätälinlihas L (FMA22355) | muoto | 4158 |  |
| Puolijänteinen lihas R (FMA22358) | muoto | 3750 |  |
| Puolijänteinen lihas L (FMA22359) | muoto | 3784 |  |
| Leveän peitinkalvon jännittäjä R (FMA22425) | muoto | 1874 |  |
| Leveän peitinkalvon jännittäjä L (FMA22426) | muoto | 1860 |  |
| Puolikalvoinen lihas R (FMA22448) | muoto | 5366 |  |
| Puolikalvoinen lihas L (FMA22449) | muoto | 5354 |  |
| Harjannelihas R (FMA22450) | muoto | 2024 |  |
| Harjannelihas L (FMA22451) | muoto | 1976 |  |
| Lyhyt lähentäjälihas R (FMA22452) | muoto | 2096 |  |
| Lyhyt lähentäjälihas L (FMA22454) | muoto | 2094 |  |
| Pitkä lähentäjälihas R (FMA22456) | muoto | 3204 |  |
| Pitkä lähentäjälihas L (FMA22457) | muoto | 3240 |  |
| Iso lähentäjälihas R (FMA22459) | muoto | 5574 |  |
| Iso lähentäjälihas L (FMA22460) | muoto | 5494 |  |
| Suora reisilihas R (FMA38928) | muoto | 5758 |  |
| Suora reisilihas L (FMA38929) | muoto | 5618 |  |
| Ulompi reisilihas R (FMA38930) | muoto | 6024 |  |
| Ulompi reisilihas L (FMA38931) | muoto | 5974 |  |
| Sisempi reisilihas R (FMA38932) | muoto | 4250 |  |
| Sisempi reisilihas L (FMA38933) | muoto | 4246 |  |
| Keskimmäinen reisilihas R (FMA38934) | muoto | 4452 |  |
| Keskimmäinen reisilihas L (FMA38935) | muoto | 4430 |  |
| Hoikkalihas R (FMA43883) | muoto | 4400 |  |
| Hoikkalihas L (FMA43884) | muoto | 4256 |  |
| Pienin lähentäjälihas R (FMA43886) | muoto | 1278 |  |
| Pienin lähentäjälihas L (FMA43887) | muoto | 1282 |  |
| Kaksipäinen reisilihas, pitkä pää R (FMA45888) | muoto | 5920 |  |
| Kaksipäinen reisilihas, pitkä pää L (FMA45889) | muoto | 5826 |  |
| Kaksipäinen reisilihas, lyhyt pää R (FMA45891) | muoto | 2356 |  |
| Kaksipäinen reisilihas, lyhyt pää L (FMA45892) | muoto | 2276 |  |
| Suoliluu-sääriside R (FMA58776) | muoto | 7084 |  |
| Suoliluu-sääriside L (FMA58777) | muoto | 6892 |  |
| Sisempi lonkkalaskimo haaroineen R (Z0bb48) | muoto | 2671 |  |
| Ulompi lonkkalaskimo R (Z17d19) | muoto | 588 |  |
| Safeenushermo R (Z1ccb4) | muoto | 7240 |  |
| Reisihermo L (Z1e033) | muoto | 6104 |  |
| Vatsanseinämävaltimot R (Z1f9be) | muoto | 2644 |  |
| Reiden ulompi ihohermo L (Z21bd1) | muoto | 3480 |  |
| Polvitaivevaltimo R (Z22337) | muoto | 784 |  |
| Reisilaskimo R (Z22f6f) | muoto | 924 |  |
| Jalkavarren iso iholaskimo L (Z2b31a) | muoto | 2160 |  |
| Yhteinen pohjehermo R (Z2e294) | muoto | 860 |  |
| Pakarahermot R (Z33801) | muoto | 12544 |  |
| Pohjeihohermo R (Z45684) | muoto | 6244 |  |
| Vartalon seinämän laskimot R (Z48e6d) | muoto | 3292 |  |
| Reisivaltimo R (Z4d3cd) | muoto | 1076 |  |
| Ulompi lonkkavaltimo R (Z4f646) | muoto | 504 |  |
| Lanne-ristipunos R (Z502b0) | muoto | 6932 |  |
| Syvä reisilaskimo R (Z51ecd) | muoto | 2544 |  |
| Peittyneen aukon hermo R (Z58274) | muoto | 6588 |  |
| Polvitaivelaskimo R (Z6483e) | muoto | 2324 |  |
| Nivusseudun hermot L (Z6d2a9) | muoto | 9208 |  |
| Etummaiset säärilaskimot L (Z70449) | muoto | 1704 |  |
| Jalkavarren pieni iholaskimo L (Z70b13) | muoto | 1100 |  |
| Syvä reisivaltimo haaroineen R (Z75b20) | muoto | 3580 |  |
| Säärihermo R (Z7aac8) | muoto | 5792 |  |
| Iskiashermo R (Z7bc02) | muoto | 5688 |  |
| Polvinivelen valtimoverkko R (Z7ee8c) | muoto | 5172 |  |
| Jalkavarren pieni iholaskimo R (Z83670) | muoto | 1140 |  |
| Etummaiset säärilaskimot R (Z8392a) | muoto | 1664 |  |
| Syvä reisivaltimo haaroineen L (Z86643) | muoto | 3864 |  |
| Iskiashermo L (Z88161) | muoto | 5788 |  |
| Säärihermo L (Z897ab) | muoto | 5984 |  |
| Polvinivelen valtimoverkko L (Z8d3ef) | muoto | 4470 |  |
| Polvitaivelaskimo L (Z9755d) | muoto | 2368 |  |
| Nivusseudun hermot R (Z9efca) | muoto | 9368 |  |
| Syvä reisilaskimo L (Za23ae) | muoto | 3060 |  |
| Lanne-ristipunos L (Za3fd3) | muoto | 6344 |  |
| Peittyneen aukon hermo L (Zabf17) | muoto | 6116 |  |
| Pohjeihohermo L (Zb6be7) | muoto | 6200 |  |
| Vartalon seinämän laskimot L (Zbb30e) | muoto | 3516 |  |
| Ulompi lonkkavaltimo L (Zbcb25) | muoto | 532 |  |
| Reisivaltimo L (Zbeeae) | muoto | 1028 |  |
| Pakarahermot L (Zc0562) | muoto | 12616 |  |
| Reisilaskimo L (Zd120c) | muoto | 980 |  |
| Polvitaivevaltimo L (Zd1e54) | muoto | 784 |  |
| Reiden ulompi ihohermo R (Zd26b2) | muoto | 3492 |  |
| Jalkavarren iso iholaskimo R (Zd8e79) | muoto | 2120 |  |
| Yhteinen pohjehermo L (Zddff7) | muoto | 1028 |  |
| Vatsanseinämävaltimot L (Zec4dd) | muoto | 2684 |  |
| Reisihermo R (Zedd50) | muoto | 5760 |  |
| Safeenushermo L (Zef1d7) | muoto | 7092 |  |
| Sisempi lonkkalaskimo haaroineen L (Zf862b) | muoto | 3748 |  |
| Alempi pakaravaltimo L (iga_L) | muoto | 1148 |  |
| Alempi pakaravaltimo R (iga_R) | muoto | 1148 |  |
| Ihonalainen rasva, alaraaja L (ihorasva_jalka_L) | muoto | 17152 |  |
| Ihonalainen rasva, alaraaja R (ihorasva_jalka_R) | muoto | 17252 |  |
| Ihonalainen rasva, vartalo (ihorasva_vartalo) | muoto | 11266 |  |
| Ulommat lonkkaimusolmukkeet ja peittyneen aukon solmukkeet L (imu_lantio_ulko_L) | muoto | 2496 |  |
| Ulommat lonkkaimusolmukkeet ja peittyneen aukon solmukkeet R (imu_lantio_ulko_R) | muoto | 2496 |  |
| Nivusimusolmukkeet L (imu_nivus_L) | muoto | 1728 |  |
| Nivusimusolmukkeet R (imu_nivus_R) | muoto | 1728 |  |
| Polvitaipeen imusolmukkeet L (imu_polvitaive_L) | muoto | 768 |  |
| Polvitaipeen imusolmukkeet R (imu_polvitaive_R) | muoto | 768 |  |
| Sisempi häpyvaltimo R (ipa_R) | muoto | 1180 |  |
| Nelipäisen reisilihaksen jänne L (nelipaisen_janne_L) | muoto | 3156 |  |
| Nelipäisen reisilihaksen jänne R (nelipaisen_janne_R) | muoto | 3130 |  |
| Ylempi pakaravaltimo L (sga_L) | muoto | 1164 |  |
| Ylempi pakaravaltimo R (sga_R) | muoto | 1164 |  |

</details>

## Mitä jäi tarkistamatta tai on epävarmaa

- **Vertailuihmisiä on vähän:** reiden muoto tulee yhdestä miehestä ja yhdestä naisesta, pakaran viidestä miehestä. Koot tulevat 49 miehestä.
- **Lihasten välissä on enemmän tyhjää.** Takaa näkyy ura kaksipäisen reisilihaksen ja puolijänteisen lihaksen välissä, ja sen pohjalla näkyy iso lähentäjälihas. Myös ison pakaralihaksen alareunan alla on rako. Ihmisellä näissä kohdissa on rasvaa, mutta mallissa sitä ei ole lihasten välissä.
- **Päällekkäin menee yhä:** ulompi ja keskimmäinen reisilihas syvimmillään 9 mm (ennen alle 1 mm), sisempi reisilihas ja lyhyt lähentäjälihas 5 mm (ennen 1 mm) sekä sisempi reisilihas ja iso lähentäjälihas 4 mm (ennen 1 mm). Kokeilin erottaa ne, mutta silloin lihakset painuivat reisiluuhun ja irtosivat kiinnityskohdistaan, joten jätin kohdat kerroksen 3 päällekkäisyyksien korjaukseen. Ne eivät näy pinnalle. Vasemman polvilumpion uusi sisempi tukikalvo (#253) on 0,35 mm syvemmällä sisemmässä reisilihaksessa kuin ennen (4,85 mm).
- **Suonet ja hermot** väistävät vasta karkeasti. Yli 1,5 mm syviä kohtia on `suonet.mjs`:n mukaan 286 (ennen 255). Uusia tai syventyneitä kohtia on myös päärungoissa: reisivaltimo on sisemmässä reisilihaksessa 4–5 mm, reiden syvä laskimo räätälinlihaksessa 5 mm ja oikea iskiashermo takareiden lihaksissa 5–6 mm (ennen 3 mm). Reisihermon ja peittyneen hermon haaroja on 5–12 mm lihaksen sisällä. Iskiashermon tilavuus on 12–13 % pienempi, koska se on litistynyt. Nämä kuuluvat kerroksiin 6 ja 7.
- **Ääriasennot:** vasen pitkä lähentäjälihas työntyy tanssin yhdessä kuvassa 38 mm (ennen 6 mm) ja vasen hoikkalihas maastavedon alussa 15 mm (ennen 7 mm) ihon nivuspoimun läpi. Katsotuissa kuvissa kumpikaan ei näy. Lisäksi oikea puolijänteinen lihas ja oikea reisivaltimo ylittävät rajan niukasti (2,5 ja 2,2 mm). Kaikki on kirjattu tasoon `testit/taso/lapi.json`.
- **Pinta menee itsensä läpi useammassa kohdassa:** iso lähentäjälihas 155 oikealla ja 112 vasemmalla (ennen 4 ja 0, jänteessä polven lähellä), oikea räätälinlihas 99 (ennen 27, yläpäässä), oikea sisempi reisilihas 56 (ennen 35) ja oikea keskimmäinen reisilihas 43 (ennen 25).
- Siemennuoran vieressä olevat 11 kohtaa odottavat yhä (#186).
- Kaksi asiaa ei kuulu tähän: jalan ihonalaisen rasvan jakautuminen ja muiden alueiden lihakset.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Nzo43SSQ7h5N2iUm4fRKfc
