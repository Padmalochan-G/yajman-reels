"""Reel builder. Usage: reel.py <work folder>   The folder holds full.wav (voice), the clips and spec.json. Result: reel.mp4, and chk.png to look at. See PRODUCTION.md."""
import json,subprocess as sp,sys,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from playwright.sync_api import sync_playwright as PW
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/assets/"
W,H,SR=1080,1920,44100
def run(a): sp.run(["ffmpeg","-y","-v","error"]+[str(x) for x in a],check=True)
def make(cfg):
    os.makedirs(cfg['dir']+"/w",exist_ok=True); os.chdir(cfg['dir'])
    a,sr=sf.read("full.wav"); a=a.mean(1) if a.ndim>1 else a
    P=cfg['P']; out=[];ev=[];t=.05;scene_start={};prev=None;out.append(np.zeros(int(.05*sr)))
    for k,(s,e,x) in enumerate(P):
        if prev is not None:
            g=min(s-prev,cfg['gap2'] if k in cfg['breaks'] else cfg['gap']); out.append(np.zeros(int(g*sr))); t+=g
        if k in cfg['breaks'] or k==0: scene_start[k]=t-.12 if k else 0
        lo=max(0,int((s-.03)*sr));hi=int((e+.07)*sr); y=a[lo:hi].copy(); n=int(.012*sr); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n)
        d=len(y)/sr; c=x.split("|"); tot=sum(map(len,c)); q=t
        for w in c: z=q+d*len(w)/tot; ev.append([q,z,w]); q=z
        out.append(y); t+=d; prev=e+.07
        ev[-1][1]+=.15
    T=t+cfg['tail']; v=np.concatenate(out); v=resample_poly(v,SR,sr); N=int(T*SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v/=np.abs(v).max()
    for i in range(len(ev)-1): ev[i][1]=min(ev[i][1],ev[i+1][0])
    st=sorted(scene_start.items()); ends=[x[1] for x in st[1:]]+[T]; n=0; seg=[]
    for (k,s),e in zip(st,ends):
        parts=cfg['S'][k]; LN=e-s; tot=sum(p[3] for p in parts)
        for src,x,y,wt,vf in parts:
            d=LN*wt/tot; fr=round((s+d)*30)-round(s*30); s+=d; o=f"w/s{n}.mp4"; n+=1; seg.append(o)
            enc="-an -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -r 30".split()
            if src.endswith("png"): run(["-loop",1,"-framerate",30,"-i",src,"-vf",f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1.34+.10*on/{fr}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s={W}x{H}:fps=30,setsar=1","-frames:v",fr,*enc,o])
            else: run(["-ss",x,"-t",y-x,"-i",src,"-vf",f"setpts=(PTS-STARTPTS)*{fr/30/(y-x)},{vf}{'minterpolate=fps=30:mi_mode=blend,' if fr/30/(y-x)>1.25 else 'fps=30,'}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration=1","-frames:v",fr,*enc,o]); print(o,round(fr/30/(y-x),2))
    open("w/l.txt","w").write("".join(f"file '{os.path.abspath(o)}'\n" for o in seg)); run(["-f","concat","-safe",0,"-i","w/l.txt","-c","copy","w/v.mp4"])
    ov=[(x,s,e) for s,e,x in ev]; L=[]
    with PW() as p:
        b=p.chromium.launch(**({'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {})); g=b.new_page(viewport={'width':W,'height':H})
        def shot(h,name):
            open("w/t.html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:B;src:url(file://{A}baloo2.ttf)}}*{{margin:0;box-sizing:border-box}}body{{font-family:{cfg["font"]};font-weight:700;background:transparent}}.c{{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap;line-height:1.3;color:#ffe240;-webkit-text-stroke:20px #230c05;paint-order:stroke fill}}</style>'+h); g.goto("file://"+os.path.abspath("w/t.html")); g.wait_for_timeout(120)
            g.evaluate("document.querySelectorAll('.c span').forEach(e=>{let z=parseFloat(getComputedStyle(e.parentNode).fontSize);while(e.getBoundingClientRect().width>960){z-=3;e.parentNode.style.fontSize=z+'px'}})"); g.screenshot(path=name,omit_background=True)
        for i,(x,s,e) in enumerate(ov): shot(f'<div class=c style="top:{cfg["y"]}px;font-size:{cfg["size"]}px"><span>{x}</span></div>',f"w/o{i}.png"); L.append((f"w/o{i}.png",s,e))
        for i,(h,k0) in enumerate(cfg['extra']): shot(h,f"w/x{i}.png"); L.append((f"w/x{i}.png",0 if k0==0 else scene_start.get(k0) or [z for z in ev if z[2]==P[k0][2].split('|')[0]][0][0],T))
        b.close()
    m=cfg['music'](N,T,scene_start); env=np.convolve(np.abs(v),np.ones(6000)/6000,"same"); m=m*(1-.5*np.clip(env/.08,0,1)); mix=v*.85+m; sf.write("w/a.wav",mix/max(1,np.abs(mix).max()),SR)
    inp=["-i","w/v.mp4"];fc="";pv="0:v"
    for k,(f,s,e) in enumerate(L): inp+=["-i",f]; fc+=f"[{pv}][{k+1}:v]overlay=enable='between(t,{s:.3f},{e-.001:.3f})'[x{k}];"; pv=f"x{k}"
    run([*inp,"-i","w/a.wav","-filter_complex",fc+f"[{len(L)+1}:a]loudnorm=I=-15:TP=-1.5[a]","-map",f"[{pv}]","-map","[a]",*"-c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -ar 44100 -c:a aac -b:a 160k -movflags +faststart".split(),"reel.mp4"])
    print("T",round(T,2)); ms=[(s+e)/2 for s,e,_ in ev]; ms=ms[::max(1,len(ms)//14+1)]+[T-.7]
    for i,x in enumerate(ms): run(["-ss",x,"-i","reel.mp4","-frames:v",1,"-vf","scale=270:-2",f"w/k{i}.png"])
    n=len(ms); run(sum([["-i",f"w/k{i}.png"] for i in range(n)],[])+["-filter_complex","".join(f"[{i}]" for i in range(n))+f"hstack={n}","chk.png"]); pass
def ymusic(N,T,s):
    m=np.frombuffer(sp.run(["ffmpeg","-v","error","-i",A+"yajman-music.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)[:N].copy(); m=np.pad(m,(0,N-len(m))); m/=np.abs(m).max(); m[-SR:]*=np.linspace(1,0,SR); return m*.24
def dmusic(N,T,s):
    tt=np.arange(N)/SR; d=sum(g*np.sin(2*np.pi*f*tt+p)*(1+.25*np.sin(2*np.pi*q*tt+p)) for f,g,p,q in[(110,.5,0,.11),(165,.32,1,.17),(220,.22,2,.13),(330,.1,.5,.23),(440.6,.05,1.5,.31)])*np.minimum(1,tt/1)*np.minimum(1,(T-tt)/1)*.12
    def bell(at,f,g):
        k=max(0,int(at*SR)); x=np.arange(min(N-k,int(3.5*SR)))/SR; d[k:k+len(x)]+=g*sum(np.exp(-x*q)*np.sin(2*np.pi*f*mm*x)*w for mm,w,q in[(1,1,1.4),(2.01,.5,2.2),(2.98,.3,3.2),(4.2,.15,5)])
    bell(.02,523,.14)
    for i,x in enumerate(sorted(s.values())[1:]): bell(x,[660,784,523,587][i%4],.11)
    return d
LOGO='<img src="file://'+A+'yajman-logo.png" style="position:absolute;left:48px;top:150px;width:130px;height:130px;border-radius:50%;border:9px solid #fff;background:#fff">'
STR='<div style="position:absolute;left:110px;top:1530px;width:860px;background:#ffd36b;color:#781208;border-radius:46px;text-align:center;font-size:46px;line-height:1.5;padding:14px 0">Yajman Pooja App<br>Google Play Store ରୁ Download</div>'
d=os.path.abspath(sys.argv[1]); c=json.load(open(d+"/spec.json")); y=c["channel"]=="yajman"
base=dict(font='"Noto Sans","Noto Sans Oriya",sans-serif',size=88,y=1370,gap=.25,gap2=.36,tail=.9,music=ymusic) if y else dict(font='B,"Noto Sans Devanagari",sans-serif',size=108,y=1340,gap=.28,gap2=.45,tail=1.0,music=dmusic)
c["S"]={int(k):v for k,v in c["S"].items()}; c["breaks"]=[k for k in c["S"] if k]; c["extra"]=[(LOGO,0),(STR,c["strip"])] if y else []
make({**base,**c,"dir":d})
