cd /home/claude/work; cp /home/claude/real/p2?.py /home/claude/real/p30.py /home/claude/real/p31.py /home/claude/real/p33.py /home/claude/race/src/p40.py .
python3 build.py /home/claude/race/out/index.html p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 p20 p21 p22 p23 p24 p25 p26 p27 p28 p29 p30 p31 p33 p40 || exit 1
python3 - <<'P'
s=open('/home/claude/race/out/index.html').read();open('/tmp/rx.js','w').write(s[s.rindex('<script>')+8:s.rindex('</script>')])
P
node --check /tmp/rx.js && echo syntax ok
