import subprocess as sp,sys,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from playwright.sync_api import sync_playwright as PW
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
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':W,'height':H})
        def shot(h,name):
            open("w/t.html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:B;src:url(file:///home/claude/video/font/b.ttf)}}*{{margin:0;box-sizing:border-box}}body{{font-family:{cfg["font"]};font-weight:700;background:transparent}}.c{{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap;line-height:1.3;color:#ffe240;-webkit-text-stroke:20px #230c05;paint-order:stroke fill}}</style>'+h); g.goto("file://"+os.path.abspath("w/t.html")); g.wait_for_timeout(120)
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
    n=len(ms); run(sum([["-i",f"w/k{i}.png"] for i in range(n)],[])+["-filter_complex","".join(f"[{i}]" for i in range(n))+f"hstack={n}","chk.png"]); os.chdir("/home/claude/reels")
def ymusic(N,T,s):
    m=np.frombuffer(sp.run(["ffmpeg","-v","error","-i","/mnt/user-data/uploads/YajmanReels/Reference/Yajman reel music (35695).mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)[:N].copy(); m=np.pad(m,(0,N-len(m))); m/=np.abs(m).max(); m[-SR:]*=np.linspace(1,0,SR); return m*.24
def dmusic(N,T,s):
    tt=np.arange(N)/SR; d=sum(g*np.sin(2*np.pi*f*tt+p)*(1+.25*np.sin(2*np.pi*q*tt+p)) for f,g,p,q in[(110,.5,0,.11),(165,.32,1,.17),(220,.22,2,.13),(330,.1,.5,.23),(440.6,.05,1.5,.31)])*np.minimum(1,tt/1)*np.minimum(1,(T-tt)/1)*.12
    def bell(at,f,g):
        k=max(0,int(at*SR)); x=np.arange(min(N-k,int(3.5*SR)))/SR; d[k:k+len(x)]+=g*sum(np.exp(-x*q)*np.sin(2*np.pi*f*mm*x)*w for mm,w,q in[(1,1,1.4),(2.01,.5,2.2),(2.98,.3,3.2),(4.2,.15,5)])
    bell(.02,523,.14); bell(s[9]+1.6,660,.2); bell(s[12],784,.12); bell(s[15],523,.12); bell(s[18],587,.1); return d
LOGO='<img src="file:///home/claude/yajman-reels/assets/yajman-logo.png" style="position:absolute;left:48px;top:150px;width:130px;height:130px;border-radius:50%;border:9px solid #fff;background:#fff">'
STR='<div style="position:absolute;left:110px;top:1530px;width:860px;background:#ffd36b;color:#781208;border-radius:46px;text-align:center;font-size:46px;line-height:1.5;padding:14px 0">Yajman Pooja App<br>Google Play Store ରୁ Download</div>'
J=dict(dir="/home/claude/reels/jan5",font='"Noto Sans","Noto Sans Oriya",sans-serif',size=88,y=1370,gap=.25,gap2=.36,tail=.9,breaks=[3,6,10,12,13],music=ymusic,extra=[(LOGO,0),(STR,13)],
P=[(0.02,.46,"ବାପା!"),(.84,1.54,"ଏଇଟା phone"),(1.76,2.46,"ସାପ ନୁହେଁ! 🐍"),(3.04,3.76,"ବାପା ପୂଜାରୀ"),(4.24,5.32,"ସବୁ ମନ୍ତ୍ର ଜଣା"),(5.6,6.42,"ହେଲେ phone କୁ ଡର!"),(7.02,7.74,"ପୁଅ ହସିଲା"),(8.04,9.24,"Gmail verify କଲା"),(9.58,10.3,"ପୂଜା ବାଛିଲା"),(10.64,11.2,"fees ଲେଖିଦେଲା"),(11.84,12.22,"ବାସ୍!"),(12.56,14.28,"ବାପା ପୂଜାରୀ ଭାବେ|register ହୋଇଗଲେ"),(14.9,16.2,"ଆପଣଙ୍କ ବାପା ବି|ପୂଜାରୀ କି?"),(16.78,19.44,"Yajman Pooja App ରେ|ଆଜି ହିଁ|register କରିଦିଅନ୍ତୁ")],
S={0:[("Ac.mp4",.75,3.4,1,"crop=iw*.8:ih*.8:0:ih*.1,")],3:[("Ac.mp4",3.6,7.35,1,"")],6:[("Ac.mp4",7.5,11.3,1,"")],10:[("Ac.mp4",11.9,12.9,.45,""),("Ac.mp4",12.95,14.2,.55,"")],12:[("Ac.mp4",3.6,5.0,1,"crop=iw*.72:ih*.72:0:ih*.02,")],13:[("Ac.mp4",8.6,10.4,.48,"crop=iw*.7:ih*.7:iw*.15:ih*.12,"),("Ac.mp4",13.2,14.95,.52,"")]})
D=dict(dir="/home/claude/reels/ep2",font='B,"Noto Sans Devanagari",sans-serif',size=108,y=1340,gap=.28,gap2=.45,tail=1.0,breaks=[3,7,9,12,15,17,18],music=dmusic,extra=[],
P=[(.16,1.82,"भगवान को भी|बुखार आता है!"),(2.34,3.02,"हर साल"),(3.34,4.1,"पूरे पंद्रह दिन"),(4.78,5.44,"एक भक्त था"),(5.84,6.44,"माधव दास"),(6.94,7.58,"बहुत बीमार"),(7.88,8.52,"बिल्कुल अकेला"),(9.28,10.58,"तभी एक|अनजान लड़का आया"),(10.92,12.44,"और दिन-रात|उसकी सेवा करने लगा"),(13.14,14.94,"एक रात|माधव ने पहचान लिया"),(15.68,16.1,"प्रभु!"),(16.46,16.8,"आप?"),(17.48,18.16,"भगवान बोले"),(18.7,20.5,"तुम्हारे बचे हुए|पंद्रह दिन का कष्ट"),(20.78,21.2,"अब मेरा"),(21.92,22.6,"मान्यता है"),(22.92,25.12,"इसीलिए हर साल|जगन्नाथ जी|बीमार पड़ते हैं"),(25.44,26.92,"और उनके दर्शन|बंद हो जाते हैं"),(27.58,29.98,"तुम्हारी बीमारी में|तुम्हारे पास कौन बैठा था?"),(30.58,31.06,"उसका नाम"),(31.48,32.1,"comment में लिखो")],
S={0:[("A.mp4",.05,3.45,1,"")],3:[("A.mp4",3.6,7.5,1,"")],7:[("A.mp4",8.0,9.9,.42,""),("A.mp4",11.35,14.9,.58,"")],9:[("B.mp4",.5,3.95,1,"")],12:[("B.mp4",4.1,7.35,1,"")],15:[("/home/claude/video/jag.png",.5,.30,1,"")],17:[("B.mp4",8.6,11.0,1,"")],18:[("B.mp4",11.15,15.0,1,"")]})
J6={**J,"dir":"/home/claude/reels/jan6","breaks":[3,4,5,6],"extra":[(LOGO,0),(STR,5)],
"P":[(0.0,1.3,"Bhubaneswar traffic! 😫"),(1.6,2.62,"ପଣ୍ଡିତେ ଫସିଗଲେ"),(2.84,3.9,"ଜୟଦେବ ବିହାର ଛକରେ!"),(4.52,6.86,"ଏପଟେ ଯଜମାନ|ଘଣ୍ଟା ଦେଖି ଦେଖି|ଥକିଗଲେଣି!"),(7.56,9.66,"ପାଖରେ ପୂଜାରୀ ଥିଲେ|ଏମିତି ହୁଅନ୍ତା କି?"),(10.28,13.9,"ପଣ୍ଡିତେ|Yajman Pooja App ରେ|ନିଜ pincode ଦେଇ|register କରନ୍ତୁ"),(14.26,15.72,"ପାଖ ଲୋକେ|ଆପଣଙ୍କୁ ଖୋଜି ପାଇବେ")],
"S":{0:[("A.mp4",.9,3.95,1,"")],3:[("A.mp4",4.1,7.9,1,"")],4:[("A.mp4",8.05,11.4,1,"")],5:[("A.mp4",11.6,15.0,1,"")],6:[("A.mp4",9.4,11.3,1,"crop=iw*.8:ih*.8:iw*.1:ih*.15,")]}}
for c in sys.argv[1:]: make({'j':J,'d':D,'j6':J6}[c])
