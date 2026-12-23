# camera on the road at s, looking along it
import sys;sys.path.insert(0,'gen');import track,numpy as np
T=track.build()
def V(i,s,up=3.2,back=0,lat=0,pit=-.06,turn=0,fov=58):
    k=int(s)%T['n'];return [i,float(T['x'][k]-T['tz'][k]*lat),float(T['z'][k]+T['tx'][k]*lat),up,float(np.arctan2(-T['tx'][k],-T['tz'][k]))+turn,pit,fov]
print([V(*eval('('+a+')')) for a in sys.argv[1:]])
