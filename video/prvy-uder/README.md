# Prvý úder

60-sekundové anime video (9:16, TikTok) o chalanovi, ktorého v škole volali „nikto“ – až kým nenašiel starý box klub.

## Zostavenie

```bash
npm i
node r.js cues                 # časy zvukov -> cues.json
python3 audio.py               # hudba + efekty -> mix.wav
python3 vo.py                  # hlasy z vo/ -> mix_vo.wav
for i in 0 1 2 3; do node r.js seg $((i*450)) $((i*450+450)) fr & done; wait
ffmpeg -framerate 30 -i fr/%05d.jpg -i mix_vo.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest prvy-uder.mp4
```

- `main.js` – scéna, postavy, zábery, titulky
- `audio.py` – hudba a zvukové efekty
- `vo.py` – umiestnenie hlasov na časy titulkov
- `r.js` – render snímok cez Chromium
