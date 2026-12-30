import sys,re
src=open('/home/claude/reel31/build.py').read(); exec(src[:src.index("# lines: subtitle phrases")])
V,OUT,GREET,HEAD,SUB,SUB2,SMALL=sys.argv[1:8]
im,d=new()
for y in range(1050,H): d.line((0,y,W,y),fill=(30,4,8,int(225*min(1,(y-1050)/220))))
logo_at(im,d,48,150,140); 
d.rounded_rectangle((20,312,216,358),23,fill="white"); text(d,118,345,"Yajman Pooja",26,(138,20,8))
def fit(y,t,s,c,st=0):
    while text(ImageDraw.Draw(Image.new("RGBA",(9,9))),0,0,t,s,"white")>980: s-=2
    text(d,W/2,y,t,s,c,st,(30,8,5))
fit(1255,GREET,60,(255,211,107),4); fit(1345,HEAD,56,"white",3); fit(1415,SUB,40,(255,233,176)); 
if SUB2: fit(1470,SUB2,40,(255,211,107))
d.rounded_rectangle((90,1505,990,1650),46,fill=(255,211,107,255)); text(d,W/2,1567,"Yajman Pooja App",42,(42,5,5)); text(d,W/2,1626,"Google Play Store ରୁ Download କରନ୍ତୁ",42,(138,20,8))
if SMALL: text(d,W/2,1690,SMALL,24,(232,201,160))
im.save("ov.png")
run(["-i",V,"-loop","1","-i","ov.png","-filter_complex",f"[0:v]fps=30,scale=-2:{H}:flags=lanczos,crop={W}:{H},setsar=1[v];[1:v]format=rgba,fade=t=in:st=0.6:d=0.8:alpha=1[o];[v][o]overlay=shortest=1[x]","-map","[x]","-map","0:a",*"-t 15 -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -af loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.6,afade=t=out:st=13.8:d=1.2 -ar 44100 -c:a aac -b:a 192k -movflags +faststart".split(),OUT])
