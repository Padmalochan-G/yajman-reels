# Daily production: how a reel is made here

Two channels, two repos:
- Yajman Pooja (Odia, voice Koda): `yajman-reels/queue/YYYY-MM-DD/`, one reel EVERY day, posted by itself at 7:31 IST.
- Koili Dadi Ki Katha (Hindi, voice Gacrux): `koili-dadi-katha/queue/YYYY-MM-DD/`, every second day (odd dates: 3, 5, 7 ... January), 5 pm IST.

Only one YouTube upload a day works for both channels together. On a Dadi day it belongs to Dadi; the Yajman reel then waits for the next free day.

## Goal
Keep at least 3 days ahead queued for both. Each reel must use what the last ones taught.

## 1. Learn first
Read the last 7 days: Instagram views, reach, skip rate, average watch, shares, saves; Facebook plays, average watch, shares; YouTube views and retention. Add one dated line per finding to LEARNINGS.md in this repo. Do more of what held people, drop what did not. Few views = weak evidence: say so and do not over-read it.

## 2. Story
- The problem or the joke is on screen and spoken in the first second. No greeting, no introduction, no logo scene.
- Yajman: 15-18 s. Comedy or a small real-life scene in Bhubaneswar (name a place: Patia, Jaydev Vihar, Old Town, Saheed Nagar, Khandagiri ...), app only in the last 4-5 s. About 5 of 7 reels speak to poojaris (register, stay active), the rest to families or an upcoming festival. End with a question people of the city can answer, or "send this to ...".
- Dadi: 25-35 s, one story, strongest moment first, tender ending, last line asks for one name or word in the comments. Check the story against two sources before writing and say "manyata hai" for belief.
- Never the same plot twice. Look at the last 20 captions.
- Say "platform fee", never "commission". No promise of income or bookings, no new offer, prize, price or date. Only true app facts: pincode search, choosing poojari, pooja, date and time; poojari registration with Gmail check, poojas and fees; 0% platform fee on a poojari's first 10 bookings. Respect for the gods and for poojaris.
- Voice lines: short phrases with " ... " between them, each phrase about 1 s, natural spoken Odia or Hindi.

## 3. Voice: use the stock first
Ready voices wait in the repos, each with captions already matched to the voice (`P`) and scene ideas per phrase number (`scene_ideas`). Turn the mp3 into full.wav with ffmpeg (24 kHz, mono), copy the json as spec.json, make footage for the scene ideas and fill `S`. Do not change the captions: they say what the voice says.
- Yajman: `voice/YYYY-MM-DD.mp3` + `.json` (the date is the day it is for; 13 and 14 January are Makar Sankranti and must stay on their day).
- Koili Dadi: `episodes/NNN-name/voice/gacrux.mp3` + `spec.json`. Episode 4 is for 7 January, 5 for 9, 6 for 11, 7 for 13 January.
Checked stories: 4 Bedi Hanuman, 5 Dasia and the coconut, 6 Salabega and the chariot, 7 Manika and the curd.

### Making new voices (only when the owner's computer and its Claude app are open)
https://aistudio.google.com/generate-speech in the built-in browser. Create new dialog, choose the voice with the Speaker button (search, click the result, close the panel, check the name on the button), fill "Speech block text" with form_input, press Run. Never press Download: nothing may be saved on his computer. Take the audio with `tools/grab_voice.js` + `tools/grab_voice.py` (notes inside): one call per voice. Make a week of voices in one go and store them with captions as above.
`tools/seg.py full.wav` prints start-end of every phrase.

## 4. Footage (Canva create-video)
Engine h3max, 9:16, 15 s, 768p, blueprint id "generic", visual_direction.style "3d-render", 4 shots of 3.5-4 s that match the voice, audio mode "none". Main character as a reference image of kind "generate". Always ask for: no lettering, numbers, signs or logos; phones are plain dark slabs. One clip for a Yajman reel, two for a Dadi episode. After one or two clips Canva pauses for about 5 minutes and names the time: wait and go on. Download with curl from download_url. Look at a contact sheet (one frame a second) before using it: no brand marks, no odd hands, no wrong story.

Gods: the picture must really show the right one (Saraswati has a veena and a swan; a clip for 8 January came with a Lakshmi-like figure and that scene was cut). If in doubt leave the god out.

## 5. Build
Work folder with `full.wav` (24 kHz mono), the clips and `spec.json`, then `python3 tools/reel.py <folder>`. Examples: `specs/`.
- `P`: [start, end, caption] per phrase from seg.py; `|` splits a long caption. Captions may mix English words.
- `S`: for the phrase number where a new scene starts: list of [clip, from s, to s, weight, crop filter or ""]. 0 must be there.
- `strip`: phrase number from which the Play Store strip shows (Yajman only).
Keep the printed speed factor between 0.7 and 1.5. Look at chk.png: captions readable and matching, nothing cut off. Logo and music come by themselves. Needs python packages numpy, scipy, soundfile, playwright and Chrome, Noto Sans Oriya and Devanagari fonts.

## 6. Queue
Yajman folder: video_voice.mp4, caption.txt (Instagram), caption_facebook.txt, caption_threads.txt (under 500 characters), yt_title.txt (English words people search plus the joke, ends with #Shorts), yt_description.txt, NO_YOUTUBE.txt (copy the last one). Copy the shape of the newest folder: links with utm_source per platform, at most 5 hashtags, Bhubaneswar among them.
Shortcut for the Yajman folder: `tools/make_queue.py` (see its first line).
Dadi folder: video.mp4, caption.txt, yt_title.txt, yt_description.txt. No line about AI in the description.
Under 95 MB per file. Commit, push, then check that the raw link answers 200.
