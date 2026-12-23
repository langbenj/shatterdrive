import sys,subprocess,os,time,shutil
from playwright.sync_api import sync_playwright
PT=str(8200+os.getpid()%700);R='/home/claude/race/';shutil.copy(R+'out/index.html',R+'site/index.html');shutil.copy(R+'out/canyon.js',R+'site/ground/canyon.js');[shutil.copy(R+'out/'+f+'.js',R+'site/ground/'+f+'.js') for f in ('racea','raceb','racec','raced','racee','cliffs','racef','raceg','folk','nave','lantern','abbey','bamboo') if os.path.exists(R+'out/'+f+'.js')];shutil.copy(R+'out/strata.js',R+'site/ground/strata.js')
sys.path.insert(0,'/home/claude/real')
src=open('/home/claude/real/pad.py').read();INIT=src[src.index('INIT="""')+8:src.index('"""\ndef go')]
def go(fn,w=960,h=540,q=''):
    srv=subprocess.Popen(['node',R+'site/server.cjs'],env={**os.environ,'PORT':PT},stdout=subprocess.DEVNULL);time.sleep(1.2)
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-proxy-server','--autoplay-policy=no-user-gesture-required','--ignore-gpu-blocklist']);p=b.new_page(viewport=dict(width=w,height=h));log=[];p.on('pageerror',lambda e:log.append('ERR '+(str(e)+(e.stack or ''))[:900]));p.on('console',lambda m:log.append(m.text[:1800]) if m.type in('error','warning') and not any(k in m.text for k in('deprec','GPU stall','GL Driver','X4000')) else None)
            p.add_init_script(INIT+";window.__fast=1");t=time.time();p.goto('http://localhost:'+PT+'/'+q,timeout=100000)
            try:fn(p)
            except Exception as e:print('FAIL',str(e)[:700])
            print('errors',len(log),[l[:900] for l in log[:4]]);b.close()
    finally:srv.kill()
