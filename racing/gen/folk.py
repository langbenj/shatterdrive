# the people move out of the canyon's file into one that every circuit shares
import json,re,zlib,base64,pickle
from base import pack
b,m=pack({k:v for k,v in pickle.load(open('people.pkl','rb')).items() if k.startswith('man')});z=base64.b64encode(zlib.compress(b,9)).decode();open('../out/folk.js','w').write('raceFolk('+json.dumps(m,separators=(',',':'))+',"'+z+'")');print('folk',len(z)/1e6,list(m))
s=open('/tmp/canyon_v1.js').read();i=s.index('{');info,e=json.JSONDecoder().raw_decode(s[i:]);a,q,r=json.loads('['+s[i+e+1:-1]+']') if False else (None,None,None)
t=s[i+e:];p=t.split('"');maps,rk=p[1],p[3];B=zlib.decompress(base64.b64decode(rk));R=info['rocks'];o=[];n=0;ends=sorted([x['at'] for v in R.values() for x in v]+[len(B)])
for k in list(R):
    if re.fullmatch(r'man\d',k):del R[k];continue
    for x in R[k]:a=x['at'];b2=B[a:ends[ends.index(a)+1]];x['at']=n;o.append(b2);n+=len(b2)
z=base64.b64encode(zlib.compress(b''.join(o),9)).decode();open('../out/canyon.js','w').write('raceData('+json.dumps(info,separators=(',',':'))+',"'+maps+'","'+z+'")');print('canyon',len(maps)/1e6,len(rk)/1e6,'->',len(z)/1e6)
