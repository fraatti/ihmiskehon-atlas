# ONE COMMAND rebuilds the whole female body from every folder osat_*/ that has an osat.json: bash skriptit/koosta.sh
# Result: uusi/data/nainen.json, nainen.bin (bones and skin, loaded first), nainen2.bin (the rest). Log: data/koosta.log, ends with "valmis"; warnings are listed after "varoituksia".
# Optional: the largest allowed error of the surfaces, 1.2 = 0.12 mm (made larger by itself if the files would pass 14 Mt).
cd "$(dirname "$0")/.."; K=${1:-1.2}
python3 skriptit/nainen_koosta.py > data/koosta.log 2>&1 || { echo "VIRHE: koonti keskeytyi, vanhat tiedostot jäivät voimaan"; tail -5 data/koosta.log; exit 1; }
for i in 1 2 3 4 5; do node skriptit/nainen_pakkaa.mjs $K >> data/koosta.log 2>&1 || { echo "VIRHE: pakkaus keskeytyi"; tail -5 data/koosta.log; exit 1; }
  B=$(cat uusi/data/nainen.bin uusi/data/nainen2.bin | wc -c); [ $B -le 14000000 ] && break; K=$(python3 -c "print(round($K*1.25,2))"); echo "liian suuri ($B), uusi yritys tarkkuudella $K" >> data/koosta.log; done
python3 skriptit/sairaudet_nainen.py uusi/data/sairaudet.json >> data/koosta.log 2>&1
[ -f ../kieli/aja.py ] && python3 -I ../kieli/aja.py uusi --kirjoita >> data/koosta.log 2>&1 # the language corrections made on the main site
grep -E "Mt |^Kirjoitettu|HUOM|liian suuri|nimeä ei|päivitetty" data/koosta.log | cut -c1-240; echo valmis >> data/koosta.log
