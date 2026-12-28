# Herný počítač v 8 krokoch
Zvislé 3D video (1080×1920, 30 fps, 60 s) v Three.js.

1. `npm i`
2. `python3 timing.py` – titulky a strihy podľa hlasu
3. `node r.js cues && python3 audio.py` – hudba a zvuky
4. `node r.js seg 0 1815 fr` – snímky, potom spojiť cez ffmpeg

`parts.js` sú modely dielov, `main.js` zábery, kamera a titulky.
