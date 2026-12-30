# The Change – anime short (TikTok)
Vertical 3D video (1080×1920, 30 fps, 60 s) in Three.js, blocky anime characters.

Story: in this town everyone turns into an animal on their 18th birthday. The brother becomes a fire lion. The hero doesn't change at all, everyone laughs – except one old man, who is terrified. The hero locks himself in his room and cries, then trains every day just to use his hands. One day he points at a trash can and it turns into the football he was thinking of.

1. `npm i`
2. `node r.js cues && python3 audio.py` – music and sound effects → `mix.wav`
3. `node r.js seg 0 1800 fr` – frames (split into parts to run in parallel)
4. `python3 vo.py` – places the voice lines from `vo/` → `mix_vo.wav`
5. `ffmpeg -framerate 30 -i fr/%05d.jpg -i mix_vo.wav -vf tpad=stop_mode=clone:stop_duration=1 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest premena.mp4`

`node r.js at 12.5,50.4` renders test stills to `st/`. Shots, captions and effects are in `main.js`.
