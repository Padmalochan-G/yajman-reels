"""AI Studio speech page -> wav, without saving anything on the owner's computer.
In the page run, for i = 0,1,2...:  'VCi#'+document.querySelector('audio').src.slice(i*250000,(i+1)*250000)
(add +' '.repeat(110000) to the last one so that it is saved to a file too). Each result is saved under /tmp/claude-tool-results.
usage: grab_voice.py <out.wav>   (takes the newest saved file of every part)"""
import sys,re,base64,glob,os
P={}
for f in sorted(glob.glob("/tmp/claude-tool-results/**/*.txt",recursive=True),key=os.path.getmtime):
    if os.path.getsize(f)>400000 or os.path.getsize(f)<90000: continue
    m=re.search(r"VC(\d+)#([A-Za-z0-9+/=:;,]*)",open(f,errors="ignore").read())
    if m:
        i=int(m.group(1))
        if i==0: P={}
        P[i]=m.group(2)
s="".join(P[i] for i in range(len(P))).split("base64,")[1]; d=base64.b64decode(s); n=int.from_bytes(d[4:8],"little")+8
assert abs(n-len(d))<16,(n,len(d)); open(sys.argv[1],"wb").write(d); print(len(P),"parts",len(d),"bytes")
