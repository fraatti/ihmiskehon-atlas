set -e
python3 liitos.py rp rl > liitos.log 2>&1
python3 hienos.py rl rf 4 > hienos2.log 2>&1
