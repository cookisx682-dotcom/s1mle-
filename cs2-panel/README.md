# CS2 Panel

Živý panel ku CS2 zápasu: všetkých 10 hráčov, HP, peniaze, inventár, K/D/A, HS %.
Klikneš na hráča → kamera v CS2 sa prepne na neho. Funguje na PC aj na mobile (rovnaká Wi-Fi).

Funguje, keď zápas **pozeráš v CS2 ako divák** (Watch → živé zápasy / turnaje, alebo GOTV demo).
Keď sám hráš, CS2 údaje o ostatných hráčoch neposiela.

## Inštalácia (raz)

1. Node.js: `sudo apt install nodejs` (Arch: `sudo pacman -S nodejs`, Fedora: `sudo dnf install nodejs`)
2. `./install.sh` – skopíruje konfigurák do CS2
3. Steam → CS2 → Vlastnosti → Možnosti spustenia: `-netconport 2121`
   (cez toto panel prepína kameru)
4. Reštartuj CS2

## Používanie

1. `./start.sh`
2. Otvor `http://localhost:3000` (adresu pre mobil vypíše terminál)
3. V CS2: Watch → vyber zápas → panel sa sám naplní

- Klik na hráča = kamera na neho
- Vypínač „Prepínať kameru klikom“ vypnutý = len si pozrieš hráča, kamera ostane
- Zelený štítok KAMERA = koho práve sleduješ v hre

Vyskúšať bez CS2: `./start.sh --demo`

## Keď niečo nejde

- **Panel je prázdny** – reštartuj CS2 po `install.sh`, a musíš byť divák, nie hráč.
- **Kamera sa neprepína** – chýba `-netconport 2121` v možnostiach spustenia.
  Náhradné riešenie na X11: `sudo apt install xdotool` (stlačí klávesu 1–0 za teba).
- **Mobil sa nepripojí** – povoľ port 3000 vo firewalle: `sudo ufw allow 3000`.

`-netconport` otvára konzolu CS2 na porte 2121 – používaj to doma, nie na verejnej Wi-Fi.
