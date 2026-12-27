#!/bin/sh
# look.sh <PlaceName> <file name>: my own check of a finished room and one picture of all its views
F="SCRATCHPAD/fleet"; cd $F/$1/walk-in-rooms; P="HOME/AppData/Local/Programs/Python/Python312/python.exe"
echo "time $(( ($(find out/$1 -type f -printf '%T@\n' | sort -n | tail -1 | cut -d. -f1) - $(cat ../start.txt)) / 60 )) min"
timeout 100 "$P" places/$2.py > ../check.txt 2>&1; grep -E "^explained|^note|passed|Error|no way|problem" ../check.txt | cut -c1-330 | tail -14
# both only read what the build above has written, so they run at the same time
timeout 40 "$P" kit/audit.py $2 > ../audit.txt 2>&1 & timeout 40 "$P" kit/swings.py $2 > ../swings.txt 2>&1 & wait
tail -3 ../audit.txt | cut -c1-200; tail -2 ../swings.txt | cut -c1-200
"$P" - $1 <<'X'
import sys,glob,os
from PIL import Image
n=sys.argv[1]; L=[f for k in ('front','above','inside_1','inside_2') for f in glob.glob('out/%s/%s.png'%(n,k))]
S=Image.new('RGB',(1600,1000))
for i,f in enumerate(L[:4]):
    im=Image.open(f).convert('RGB'); im.thumbnail((800,500)); S.paste(im,(800*(i%2),500*(i//2)))
S.save('../look.jpg',quality=88); print(len(L),'pictures')
X
