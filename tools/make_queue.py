"""make_queue.py <date> <reel.mp4> <text.json>   text.json: {"body": "...", "tags": "#Bhubaneswar ...", "yt_title": "..."}  Writes the whole Yajman queue folder."""
import sys,json,os,shutil
d,f,t=sys.argv[1:]; t=json.load(open(t)); R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); q=f"{R}/queue/{d}/"; os.makedirs(q,exist_ok=True); shutil.copy(f,q+"video_voice.mp4")
u="https://play.google.com/store/apps/details?id=in.yajmanpooja.app&referrer=utm_source%3D{}%26utm_medium%3Dorganic"; b=t["body"].strip()+"\n"; g="\n"+t["tags"]; w=lambda n,s:open(q+n,"w").write(s)
w("caption.txt",b+'📲 Download link: bio ରେ ଅଛି (Google Play Store ରେ "Yajman Pooja" search କରନ୍ତୁ)\n'+g); w("caption_facebook.txt",b+"📲 Download: "+u.format("facebook")+"\n"+g)
th=b+'📲 Google Play Store ରେ "Yajman Pooja" search କରନ୍ତୁ'; assert len(th)<500,len(th); w("caption_threads.txt",th)
w("yt_description.txt",b+"📲 Download: "+u.format("youtube")+"\n"+g+" #YajmanPooja #Shorts"); w("yt_title.txt",t["yt_title"]); assert len(t["yt_title"])<=100
w("NO_YOUTUBE.txt","YouTube upload is done by the separate 1:43 pm IST task (limit resets 1:30 pm IST), not by the 7:31 am post task.\n")
