set -e
python3 kiinteat.py d2 kx > kiinteat.log 2>&1
python3 reitti.py kx r1 > reitti.log 2>&1
python3 kaula.py r1 rk > kaula.log 2>&1
python3 hienos.py rk r2 8 > hienos.log 2>&1
