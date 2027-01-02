"""AI Studio speech page -> wav, without saving anything on the owner's computer.
1. In the page (javascript_tool) run tools/grab_voice.js once the audio has finished. It answers {dur,len} and puts the audio, as AAC in base64, in window.AA.
2. For i = 0,1,...: 'ACi#'+AA.slice(i*250000,(i+1)*250000)   (add +' '.repeat(110000) to the last one, so that it is saved to a file too).
   Each answer is saved under /tmp/claude-tool-results; the error about the size is expected.
3. grab_voice.py <out.wav>   (takes the newest saved file of every part)"""
import sys,re,base64,glob,os,subprocess
P={}
for f in sorted(glob.glob("/tmp/claude-tool-results/**/*.txt",recursive=True),key=os.path.getmtime):
    if not 90000<os.path.getsize(f)<400000: continue
    m=re.search(r"AC(\d+)#([A-Za-z0-9+/=]*)",open(f,errors="ignore").read())
    if m:
        i=int(m.group(1)); P={} if i==0 else P; P[i]=m.group(2)
open("/tmp/v.aac","wb").write(base64.b64decode("".join(P[i] for i in range(len(P)))))
subprocess.run(["ffmpeg","-y","-v","error","-i","/tmp/v.aac","-ac","1","-ar","24000",sys.argv[1]],check=True); print(len(P),"parts")
