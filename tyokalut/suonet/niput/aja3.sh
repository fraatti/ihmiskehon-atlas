set -e
python3 hienos.py rl rf 6 > hienos2.log 2>&1
python3 liitos.py rf rg > liitos2.log 2>&1
