cd $W; sh asenna3.sh > as3.txt 2>&1; tail -1 as3.txt; export KIRJASTOT=$ATLAS_NPM/node_modules ATLAS_NPM=${ATLAS_NPM:?} NODE_PATH=$ATLAS_NPM/node_modules
cd $REPO; S=$W/site3; (node testit/muoto.mjs --sivusto $S --rivit 300 > $W/mu3.txt 2>&1 & node testit/naapurit.mjs --sivusto $S --rivit 300 > $W/na3.txt 2>&1 & (cd $REPO; node testit/kerros.mjs --sivusto $S --rivit 400 > $W/ke3.txt 2>&1) & wait)
cd $W; grep -v "koko" mu3.txt | cut -c1-190; grep HYL ke3.txt na3.txt
