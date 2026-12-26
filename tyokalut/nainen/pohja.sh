# Takes the newest main site as the base and puts the female page changes back on it. Conflicts stay in uusi/*.rej. Usage: bash skriptit/pohja.sh
cd "$(dirname "$0")/.."; diff -U3 -ruN -x data -x '*.rej' -x '*.orig' uusi0 uusi > data/oma.patch; mkdir -p vanhat; t=$(date +%H%M%S); cp -r uusi vanhat/uusi_$t
rm -rf uusi0.uusi && cp -r ../../site uusi0.uusi && mv uusi0 vanhat/uusi0_$t && mv uusi0.uusi uusi0 && mv uusi uusi.vanha && cp -r uusi0 uusi && cp uusi.vanha/data/nainen.json uusi.vanha/data/nainen*.bin uusi/data/ && mv uusi.vanha vanhat/uusi_v_$t
patch -p1 -d uusi < data/oma.patch; python3 skriptit/sairaudet_nainen.py uusi/data/sairaudet.json
