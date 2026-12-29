Korvan liittyminen päähän (issue 113). Skriptit pinta.py ja iho.py kuuluvat kansioon tyokalut/korvaliitos, korva.mjs kansioon testit (ja pages.yml:n testilistaan).
1. ATLAS_TYO=<työ> node tyokalut/sukuelimet/pura.mjs site <työ>/raw --kaikki
2. ATLAS_TYO=<työ> python3 tyokalut/korvaliitos/iho.py (noin 15 s)
3. ATLAS_NPM=<kansio, jossa meshoptimizer 1.x> node tyokalut/sukuelimet/asenna.mjs site <työ>/ulos
4. KIRJASTOT=<node_modules> bash tyokalut/laskenta/laske.sh site (10-15 min), testit, vakiokuvat, PR.

Korvat (korvat.py): iho.py siirsi ennen myös korvat, jokaisen pisteen erikseen lähimmän ihon alle. Vierekkäiset pisteet lähtivät eri suuntiin, ja pinta taittui itsensä läpi korvan yläosan takana. Nyt korvat tehdään erikseen:
1. Avaa vanha sivu (ennen ihon muutosta, 3c9c0f2~1) ja uusi sivu: node tyokalut/sukuelimet/pura.mjs <sivu> <kansio> --kaikki
2. python3 tyokalut/korvaliitos/korvat.py <vanha> <uusi> <ulos> (noin 15 s). Korvan ulkopinta jää ennalleen. Pään puoleinen pinta lähtee ihon muutosta edeltävästä ehjästä muodosta ja sovitetaan uuteen ihoon niin, että naapuripisteet liikkuvat yhdessä. Skripti pysähtyy, jos pinta leikkaa itseään.
3. node tyokalut/sukuelimet/asenna.mjs site <ulos>, sitten node tyokalut/osamuutos.mjs tee
`testit/korva.mjs` valvoo, että korvat eivät taitu itsensä läpi.
