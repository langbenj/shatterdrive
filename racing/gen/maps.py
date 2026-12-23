# outlines of every circuit, small enough to travel with the page, for the track picker
import json
O={}
for k in('canyon','abbey','bamboo'):
    s=open(f'../out/{k}.js').read();i,_=json.JSONDecoder().raw_decode(s[s.index('{'):]);R=[]
    for r in i['roads']:
        n=r['n'];R.append([[round(r['x'][j]/50) for j in range(0,n,8)],[round(r['z'][j]/50) for j in range(0,n,8)]])
    m=i.get('marks') or [[3625,'Canyon jump',0,-2.2],[4020,'Tunnel',-1,0],[5260,'Crystal cave',-1,0],[5790,'Ruins',0,-1],[6200,'Lake',1,0]]
    tint={'canyon':[[*i['ford'],'#38c8e8'],[3830,5100,'#d8562a'],[5140,5390,'#a873ff']],'abbey':[[1764,1905,'#c04cff']],'bamboo':[]}[k];O[k]=dict(n=i['roads'][0]['n'],laps=i.get('laps',2),marks=m,tint=tint,roads=R)
open('../src/maps.json','w').write(json.dumps(O,separators=(',',':')));print(len(json.dumps(O)))
