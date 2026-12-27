# Video

Animované videá v HTML.

| Nástroj | Na čo je |
| --- | --- |
| HyperFrames | animácie a render do MP4 |
| FFmpeg | strih a spájanie |
| Whisper | titulky z reči |

## Inštalácia

Treba Node.js 22.19+ a FFmpeg (Mac: `brew install ffmpeg`, Windows: `winget install ffmpeg`).

```
cd video
npm install
```

## Použitie

```
npm run preview                 # náhľad v prehliadači
npm run check                   # kontrola chýb
npm run render                  # MP4 do ukazka/renders/
npm run titulky -- nahravka.mp4 --language sk
```

Whisper sa stiahne sám pri prvom spustení titulkov.

Nový projekt: `npx hyperframes init nazov --resolution portrait`
