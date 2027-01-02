"""AI Studio speech page -> wav, without saving anything on the owner's computer.
1. Once per page load run tools/grab_voice.js in the page (javascript_tool).
2. For each voice: fill the text, press Run, wait about 15 s, then run  await grabO('2027-01-09')  (any tag without #). It waits for the new audio.
   The answer is saved under /tmp/claude-tool-results; the error about the size is expected. Under 35 s of speech fits in one answer.
3. grab_voice.py <tag> <out.wav>"""
import sys,re,base64,glob,os,struct,subprocess
tag,out=sys.argv[1:]; m=None
for f in sorted(glob.glob("/tmp/claude-tool-results/**/*.txt",recursive=True),key=os.path.getmtime):
    r=re.search(r"OP#"+re.escape(tag)+r"#([\d.]+)#([A-Za-z0-9+/=]+)#END",open(f,errors="ignore").read()); m=r or m
if not m: sys.exit("tag not found or answer cut off")
b=base64.b64decode(m.group(2)); P=[];i=0
while i<len(b): n=b[i]<<8|b[i+1]; P.append(b[i+2:i+2+n]); i+=2+n
T=[]
for i in range(256):
    c=i<<24
    for _ in range(8): c=(c<<1^0x04c11db7 if c&0x80000000 else c<<1)&0xffffffff
    T.append(c)
def page(body,flag,g,seq):
    L=len(body); lac=bytes([255]*(L//255)+[L%255]); h=b"OggS\0"+bytes([flag])+struct.pack("<qIII",g,1,seq,0)+bytes([len(lac)])+lac; d=h+body; c=0
    for x in d: c=(c<<8&0xffffffff)^T[(c>>24)^x]
    return d[:22]+struct.pack("<I",c)+d[26:]
o=page(b"OpusHead\1\1"+struct.pack("<HIhB",312,48000,0,0),2,0,0)+page(b"OpusTags"+struct.pack("<I",1)+b"c"+struct.pack("<I",0),0,0,1)
for k,p in enumerate(P): o+=page(p,4 if k==len(P)-1 else 0,(k+1)*960,k+2)
open("/tmp/v.ogg","wb").write(o); subprocess.run(["ffmpeg","-y","-v","error","-i","/tmp/v.ogg","-ac","1","-ar","24000",out],check=True); print(tag,m.group(1),"s")
