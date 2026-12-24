import subprocess,sys,os
V='/home/user/vid/';B='/home/user/vidb/'
GR=os.environ.get('GR','greetings_d')
S=[(B+'neon_c',0,192,12),(V+'F_frost',192,336,30),(V+'F_prism',336,480,6),(V+'F_reef',480,624,24),(V+'F_forge',624,768,30),(V+'F_lantern',768,912,6),(V+'F_garden',912,1056,24),(V+'F_lunar',1056,1201,0),(B+'carnival_b',1201,1346,27),(V+'F_nave',1346,1541,0),(B+GR,1541,1800,int(os.environ.get('GI','0')))]
a=['ffmpeg','-y','-v','error','-progress','prog.txt'];f=[];P='setpts=N/60/TB'
for n,*_ in S:a+=['-r','60','-f','h264','-i',n+'.h264']
for k in range(10):a+=['-loop','1','-r','60','-t','4','-i',V+'pk/c%d.png'%k]
a+=['-r','60','-start_number','0','-i','gf/g%03d.webp','-loop','1','-r','60','-t','5','-i','gf/g130.webp','-i','mix.flac']
for k,(n,o,e,i) in enumerate(S):
    d=e-o;b=f'[{k}:v]trim=start_frame={i}:end_frame={i+d},{P},setsar=1,format=yuv420p'
    if k<10:
        s=24 if k==0 else 14;q=d-18
        f+=[b+f'[b{k}]',f'[{11+k}:v]format=rgba,fade=in:s={s}:n=8:alpha=1,fade=out:s={q}:n=8:alpha=1,{P}[c{k}]',f'[b{k}][c{k}]overlay=x=56:y=916:shortest=1,{P}[s{k}]']
    else:
        f+=[b+'[g2]',f'[21:v]format=rgba,setsar=1[la];[22:v]format=rgba,setsar=1[lb];[la][lb]concat=n=2:v=1,{P}[lg]',f'[g2][lg]overlay=shortest=1,format=yuv420p,{P}[s10]']
f.append(''.join(f'[s{k}]' for k in range(11))+f'concat=n=11:v=1,{P},format=yuv420p[out]')
a+=['-filter_complex',';'.join(f),'-map','[out]','-map','23:a','-r','60','-frames:v','1800','-c:v','libx264','-profile:v','high','-level','4.2','-preset','slow','-crf','17','-maxrate','40M','-bufsize','60M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','320k','-t','30','-movflags','+faststart',sys.argv[1]]
raise SystemExit(subprocess.call(a))
