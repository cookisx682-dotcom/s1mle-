# The Change – anime short (TikTok)
Vertical 3D video (1080×1920, 30 fps, 60 s) in Three.js, blocky anime characters.

Story: in this town everyone turns into an animal on their 18th birthday. The brother becomes a fire lion. The hero doesn't change at all, everyone laughs – except one old man, who is terrified. The hero locks himself in his room and cries, then trains every day just to use his hands. One day he points at a trash can and it turns into the football he was thinking of.

1. `npm i`
2. `node r.js cues && python3 audio.py` – music and sound effects → `mix.wav`
3. `node r.js seg 0 1800 fr` – frames (split into parts to run in parallel)
4. `python3 vo.py` – places the voice lines from `vo/` → `mix_vo.wav`
5. `ffmpeg -framerate 30 -i fr/%05d.jpg -i mix_vo.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest premena.mp4`

`node r.js at 12.5,50.4` renders test stills to `st/`. Shots, captions and effects are in `main.js`.

## Part 2

The night after, the hero visits the old man at his fire. He learns that a hundred years ago there was one like him, who could change anything, and that the town drove him into the forest. The next evening the town turns on the hero because he didn't change, and drives him out through the gate into the dark forest. Monsters wake, his hands start to glow: "Let's see what I can change."

Build: `EP=2 node r.js cues`, render `EP=2 node r.js seg A B fr2` in parts, then `python3 audio2.py && EP=2 python3 vo.py` and encode `fr2/%05d.jpg` with `mix2_vo.wav`.
