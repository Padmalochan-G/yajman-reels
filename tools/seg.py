import soundfile as sf,numpy as np,sys
a,sr=sf.read(sys.argv[1]); 
if a.ndim>1:a=a.mean(1)
h=int(.02*sr); e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); on=e>e.max()*.035
out=[];s=None;gap=0
for i,v in enumerate(on):
    if v:
        if s is None:s=i
        last=i
    elif s is not None and i-last>9: out.append((s*.02,(last+1)*.02)); s=None
if s is not None: out.append((s*.02,(last+1)*.02))
print(len(a)/sr,sr); print(" ".join(f"{x:.2f}-{y:.2f}" for x,y in out))
