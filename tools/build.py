import subprocess as sp, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
W,H,fps=1080,1920,30
def run(a): sp.run(["ffmpeg","-y","-loglevel","error"]+a,check=True)
O="/usr/share/fonts/truetype/noto-scripts/NotoSansOriya-Bold.ttf"
L=__import__("glob").glob("/usr/share/fonts/truetype/**/NotoSans-Bold.ttf",recursive=True)+["/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"]
LAT=L[0]
def runs(t):
    out=[]
    for ch in t:
        k="o" if "\u0b00"<=ch<="\u0b7f" or ch in "\u200c\u200d\u0964" else ("s" if ch==" " else "l")
        if k=="s" and out: out[-1][1]+=ch
        elif out and out[-1][0]==k: out[-1][1]+=ch
        else: out.append([k,ch])
    return out
def text(d,cx,y,t,size,fill,stroke=0,sf_=None):
    fo={"o":ImageFont.truetype(O,size),"l":ImageFont.truetype(LAT,int(size*.95)),}
    r=[(fo.get(k,fo["l"]),s) for k,s in runs(t)]; w=sum(f.getlength(s) for f,s in r); x=cx-w/2
    for f,s in r:
        d.text((x,y),s,font=f,fill=fill,anchor="ls",stroke_width=stroke,stroke_fill=sf_); x+=f.getlength(s)
    return w
def new(): 
    im=Image.new("RGBA",(W,H)); return im,ImageDraw.Draw(im)
logo=Image.open("/home/claude/yajman-reels/assets/yajman-logo.png").convert("RGBA")
def logo_at(im,d,x,y,s):
    d.ellipse((x-9,y-9,x+s+9,y+s+9),fill="white"); im.alpha_composite(logo.resize((s,s)),(x,y))
import sys
from spec import R
NAME=sys.argv[1]; S=R[NAME]; os.makedirs("w_"+NAME,exist_ok=True); MUS="/mnt/user-data/uploads/YajmanReels/Reference/Yajman reel music (35695).mp3"
full,fsr=sf.read("/home/claude/reel31/full.wav")
P=[];times=[];dur=[];raw=[]
for i,ln in enumerate(S["lines"]):
    lo=ln[0][0]-.08; y=full[int(lo*fsr):int((ln[-1][1]+.14)*fsr)].copy(); n=int(.03*fsr); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); raw.append((y,fsr))
    t=[[p[0]-lo+.05,p[1]-lo+.05] for p in ln]
    for j in range(len(t)-1): t[j][1]=min(t[j+1][0],t[j][1]+.35)
    t[-1][1]+=.2; times.append(t); P.append([p[2] for p in ln]); dur.append(len(y)/fsr+.25)
dur[-1]+=S.get("tail",1.2); st=np.cumsum([0]+dur); T=st[-1]; nl=len(P)
os.chdir("w_"+NAME)
segs=[]
def clip(src,a,b,out,vf=""):
    o=f"s{len(segs)}.mp4"
    run(["-ss",str(a),"-t",str(b-a),"-i",src,"-vf",f"setpts=(PTS-STARTPTS)*{out/(b-a)},fps=30,{vf}scale=-2:{H}:flags=lanczos,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration=1","-frames:v",str(round(out*fps)),*"-c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -r 30 -an".split(),o]); segs.append(o)
for i,cl in enumerate(S["clips"]):
    for (src,x0,x1,share) in cl: clip("../"+src,x0,x1,dur[i]*share)
open("l.txt","w").write("".join(f"file '{s}'\n" for s in segs)); run("-f concat -safe 0 -i l.txt -c copy v.mp4".split())
ov=[]  # (png,start,end)
im,d=new(); logo_at(im,d,48,150,120); im.save("o_logo.png"); ov.append(("o_logo.png",0,st[nl-1]))
n=0
for i,ph in enumerate(P):
    if times: tt=[(st[i]+a,st[i]+b) for a,b in times[i]]
    else:
        w=[len(x)+4 for x in ph]; c=np.cumsum([0]+w)/sum(w)*(dur[i]-.3); tt=[(st[i]+.1+c[j],st[i]+.1+c[j+1]) for j in range(len(ph))]
    for (a,b),x in zip(tt,ph):
        im,d=new(); size=84
        while text(ImageDraw.Draw(Image.new("RGBA",(9,9))),0,0,x,size,"white")>940: size-=4
        text(d,W/2,1390,x,size,(255,226,64),10,(35,12,5)); f=f"o_{n}.png"; im.save(f); n+=1; ov.append((f,a,b))
for (li,pi,txt,col,size) in S.get("pills",[]):
    im,d=new(); w=text(ImageDraw.Draw(Image.new("RGBA",(9,9))),0,0,txt,size,"white"); d.rounded_rectangle((W/2-w/2-55,1465,W/2+w/2+55,1465+size*1.75),int(size*.85),fill=col+(255,),outline="white",width=6); text(d,W/2,1465+size*1.22,txt,size,"white"); f=f"o_p{li}{pi}.png"; im.save(f); ov.append((f,st[li]+times[li][pi][0],st[li+1]))
im,d=new(); logo_at(im,d,430,170,220); text(d,W/2,490,"Yajman Pooja App",76,"white",8,(90,15,5))
d.rounded_rectangle((110,1480,970,1610),50,fill=(255,211,107,255)); text(d,W/2,1565,"Google Play Store ରୁ Download",52,(120,18,8))
if S.get("small"): text(d,W/2,1665,S["small"],28,"white",4,(30,10,5))
im.save("o_end.png"); ov.append(("o_end.png",st[nl-1],T))
inp=["-i","v.mp4"]; fc="";prev="0:v"
for k,(f,a,b) in enumerate(ov): inp+=["-i",f]; fc+=f"[{prev}][{k+1}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[x{k}];"; prev=f"x{k}"
sr=44100;N=int(T*sr)
m=np.frombuffer(sp.run(["ffmpeg","-loglevel","error","-i","/mnt/user-data/uploads/YajmanReels/Reference/Yajman reel music (35695).mp3","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32)[:N].copy(); m/=np.abs(m).max()
m[-sr:]*=np.linspace(1,0,sr); v=np.zeros(N)
if times:
    from scipy.signal import resample_poly
    pk=np.abs(full).max()
    for i,(a,r) in enumerate(raw): a=resample_poly(a,sr,r)/pk; k=int((st[i]+.05)*sr); a=a[:N-k]; v[k:k+len(a)]+=a*.85
out=v+m*(.16 if times else .6); sf.write("a.wav",out/max(1,np.abs(out).max()),sr)
run([*inp,"-i","a.wav","-filter_complex",fc[:-1],"-map",f"[{prev}]","-map",f"{len(ov)+1}:a",*"-c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -af loudnorm=I=-15:TP=-1.5 -ar 44100 -c:a aac -b:a 160k -movflags +faststart reel.mp4".split()])
print(round(T,2))
