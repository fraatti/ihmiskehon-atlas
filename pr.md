## Mitä muuttui

Selän ja niskan lihakset ovat nyt mitattujen miesten kokoisia molemmin puolin. Leveän selkälihaksen poimut ja repeämät (#230) sekä pään puoliokalihaksen piikikäs yläreuna ovat poissa.

![Selkä ennen ja nyt](https://raw.githubusercontent.com/fraatti/ihmiskehon-atlas/kuvat/selka/selka-ennen-nyt.png)

Liittyy issueen (jos sellainen on): #210, varaus #186

| Lihas | cm³ / puoli ennen | nyt |
|---|---|---|
| Lapaluun kohottaja | 12 | 37 |
| Iso suunnikaslihas | 21 | 60 |
| Pieni suunnikaslihas | 6 | 10 |
| Pitkä selkälihas, rintaosa | 131 | 215 |
| Suoliluu-kylkiluulihas, lanneosa | 66 | 125 |
| Suoliluu-kylkiluulihas, rintaosa | 28 | 42 |
| Okahaarakelihas, rintaosa | 8 | 16 |
| Puoliokalihas, rintaosa | 16 | 32 |
| Monihalkoinen selkälihas | 38 | 92 |
| Nelikulmainen lannelihas | 88 | 70 |
| Alempi takimmainen sahalihas | 65 | 20 |
| Epäkäslihas | 244 | 228 |
| Leveä selkälihas | 380 | 352 |

- **Uudet kolmiot 12 osalla.** Vanhat kolmiot venyivät koon mukana, joten leveä selkälihas, lapaluun kohottaja, iso ja pieni suunnikaslihas ja nelikulmainen lannelihas saivat uuden pinnan. Pään puoliokalihaksesta leikattiin piikikäs reuna. Luupainot tulevat vanhasta pinnasta.
- **Paikallaan pysyvät** luut, siteet, elimet ja ihon ulkopinta. Lihasten kiinnityskohdat on palautettu luuhun.
- **Mukana siirtyvät** ylempi takimmainen sahalihas (20 -> 18 cm³, ohenee suunnikaslihasten alla), selän lähisuonet ja -hermot sekä ihonalaisen rasvan sisäpinta. Vartalon rasva pienenee siitä 5611 -> 5427 cm³.
- **Varjostus** on laskettu 34 lihakselle uudelleen komennolla `savyt.py --lihakset`. Naapurilihaksia ei ole laskettu, koska niissä sävy muuttuisi selän takia selvästi enintään 7 %:ssa pisteistä.
- **`tyokalut/sukuelimet/asenna.mjs`:** muuttuneen osan kevyt ensimmäinen muoto harvennetaan suunnilleen yhtä moneen kolmioon kuin ennen. Ilman tätä `alku.muoto.json` kasvaisi noin viidenneksen, nyt noin 2 %.
- **`r`-kenttä** (alue) on lisätty kahdelle osalle, joiden kevyt ja tarkka muoto olisivat muuten eri alueella: FMA22779 (rinta) ja kasvot_n_accessorius_R (kaula).
- Skriptit ja tavoitekoot: `tyokalut/lihaskoot/selka/`.

Lähteet (vain mitat ja viittaukset, ei aineistoa eikä taulukoita): Riem ym. 2026 https://doi.org/10.1152/japplphysiol.00772.2025, Izumoto ym. 2019 https://doi.org/10.1371/journal.pone.0214752, Krkoška ym. 2024 https://doi.org/10.21037/qims-23-1796, Anderson ym. 2012 https://doi.org/10.1016/j.jbiomech.2011.10.004, Akgün ym. 2024 https://doi.org/10.1177/03635465241233706, Loukas ym. 2008 https://doi.org/10.1007/s00276-008-0305-x (alempi takimmainen sahalihas).

## Tarkistettu

- [x] Aihe on yksi, ja haara on ajan tasalla mainin kanssa (8314cc5)
- [x] Testit ajettu paikallisesti: kaikki 24 mallitestiä, sivu 1/2, virhetilat, tyopoyta ja osamuutos. Kevyt ensimmäinen muoto on mitattu erikseen, koska testit eivät katso sitä. Kokomuutokset on hyväksytty tiedostoon `testit/taso/koot.json` syineen.
- [x] Kuvat katsottu itse: kaikki 59 muuttunutta osaa yksinään ennen ja nyt sekä vakiokuvat. Kuusi muuttunutta vakiokuvaa on hyväksytty (kaula, selkä, vatsa, verenkierto, kaulan hermot, elintoiminnot työpöydällä).
- [x] 3D-muotoja muutettu: kyllä, 59 osaa kansiossa `muutokset/` (34 lihasta, 21 suonta ja hermoa, 4 rasvaosaa)
- [x] Versionumeroon ja MUUTOKSET.md:hen ei ole koskettu

## Mitä jäi tarkistamatta tai on epävarmaa

- Monihalkoisen selkälihaksen tavoite oli 115 cm³. Se jää 92:een, koska luiden ja muiden selän lihasten väliin ei mahdu enempää.
- `sivu` 2/2 ei mene omassa ympäristössäni läpi muuttamattomallakaan mainilla, joten jätän sen CI:lle.
- Vakiokuvista viisi muuttui omassa ympäristössäni kohdissa, joihin tämä ei koske (käsi, polven leikkaus, nilkan vamma, reidet etusivulla). En hyväksynyt niitä.
- Tarkistusluettelon merkintöjä en ole tehnyt.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Nzo43SKBYSnwPS548WNYcR
