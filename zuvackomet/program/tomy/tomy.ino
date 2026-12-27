// TOMY: Arduino Nano, motorček hodu MG996R, motorček krku SG90, 24 LED WS2812B
//
//   D2  = tlačidlo na hrudi (druhý drôt na GND)
//   D6  = LED pásik, vstup DIN, cez odpor 330 ohm
//   D9  = signál motorčeka hodu (oranžový alebo žltý drôt)
//   D10 = signál motorčeka krku
// Motorčeky a LED napájaj zo zdroja 5 V 4 A, nie z Arduina.
// Mínus zdroja musí byť spojený s GND na Arduine.
//
// Jedno stlačenie tlačidla = jeden hod. Bez stlačenia Tomy nehodí nikdy.
// Knižnice: Servo, Adafruit NeoPixel (Nástroje > Spravovať knižnice)

#include <Servo.h>
#include <Adafruit_NeoPixel.h>

const byte TLACIDLO = 2, PASIK = 6, HOD = 9, KRK = 10;
const byte OCI = 8, PAPULA = 16;            // najprv 2 oči po 4 LED, potom papuľa

const int NAPRAH = 43;                      // ramienko zastane o doraz po 13 stupňoch, zvyšok je na plnú silu
const unsigned long TLAK_MS = 140;          // dlhšie motorček do dorazu netlačí
const unsigned long NABITE_MAX = 30000;     // po 30 s sa sám odistí
const unsigned long SPOJENIE_MAX = 1000;    // bez počítača sa odistí po 1 s

// Otočenie hlavy v stupňoch (-15 až 15 po 5) a uhol motorčeka krku voči stredu.
const int KRK_TAB[7] = {50, 32, 16, 0, -17, -38, -69};

Servo hodServo, krkServo;
Adafruit_NeoPixel svetlo(OCI + PAPULA, PASIK, NEO_GRB + NEO_KHZ800);

int uholStart = 80;    // ramienko leží na opierke
int rychlost = 100;    // percentá
int krkStred = 90;     // hlava pozerá rovno
int krkCiel = 90, krkTeraz = 90;

bool nabite = false, spojene = false, tlacidloPred = HIGH;
unsigned long casNabitia = 0, casSpojenia = 0, casTlacidla = 0, casKrku = 0;

char riadok[24];
byte dlzka = 0;

// ---------- svetlo ----------
uint32_t farbaOci = 1, farbaPapule = 1;     // 1 = ešte nenastavené

// Pásik na 0,7 ms zastaví prerušenia. Preto počkáme na koniec impulzu druhého
// motorčeka, za ním je dlhá pauza. Inak by sa motorčeky trhali.
void pockajNaPauzu() {
  unsigned long t = millis();
  while (!digitalRead(KRK) && millis() - t < 25) {}
  while (digitalRead(KRK) && millis() - t < 30) {}
}

void svieti(uint32_t oci, uint32_t papula) {
  if (oci == farbaOci && papula == farbaPapule) return;
  farbaOci = oci;
  farbaPapule = papula;
  svetlo.fill(oci, 0, OCI);
  svetlo.fill(papula, OCI, PAPULA);
  pockajNaPauzu();
  svetlo.show();
}

void nalada() {
  const uint32_t ZELENA = 0x005A14, TYRKYS = 0x004646, ORANZ = 0x6E2800, TLMENA = 0x001206;
  unsigned long t = millis();
  bool zmurk = t % 4200 < 130;              // každé 4 sekundy žmurkne
  if (nabite) svieti(ORANZ, (t / 300) % 2 ? ORANZ : 0x1E0A00);
  else if (spojene) svieti(zmurk ? 0 : TYRKYS, ZELENA);
  else svieti(zmurk ? 0 : ZELENA, TLMENA);
}

// ---------- krk ----------
int krkUhol(int g) {                        // otočenie hlavy na uhol motorčeka
  g = constrain(g, -15, 15) + 15;
  byte i = min(g / 5, 5);
  return krkStred + KRK_TAB[i] + (KRK_TAB[i + 1] - KRK_TAB[i]) * (g - i * 5) / 5;
}

void krokKrku() {                           // plynulo, najviac 100 stupňov za sekundu
  if (millis() - casKrku < 20) return;
  casKrku = millis();
  if (krkTeraz == krkCiel) return;
  krkTeraz += constrain(krkCiel - krkTeraz, -2, 2);
  krkServo.write(krkTeraz);
}

// ---------- hod ----------
void odisti(const __FlashStringHelper *preco) {
  nabite = false;
  Serial.print(F("ODISTENE "));
  Serial.println(preco);
}

void pomaly(int ciel) {
  int teraz = hodServo.read();
  while (teraz != ciel) {
    teraz += (ciel > teraz) ? 1 : -1;
    hodServo.write(teraz);
    delay(20);
  }
}

void hod() {
  odisti(F("hod"));
  krkCiel = krkStred;                       // cez papuľu sa hádže iba s hlavou v strede
  bool hybalSa = krkTeraz != krkCiel;
  while (krkTeraz != krkCiel) krokKrku();
  if (hybalSa) delay(250);
  svieti(0x006E1E, 0x006E1E);

  if (rychlost >= 100) {
    hodServo.write(uholStart + NAPRAH);
    delay(TLAK_MS);
  } else {                                  // pomalší pohyb na skúšanie
    unsigned int krok = 305000UL / rychlost / 10;   // desiatky mikrosekúnd na stupeň
    for (int u = 1; u <= 18; u++) {
      hodServo.write(uholStart + u);
      for (byte i = 0; i < 10; i++) delayMicroseconds(krok);
    }
  }
  hodServo.write(uholStart + 13);           // prestane tlačiť do dorazu
  delay(300);
  pomaly(uholStart);
  Serial.println(F("HOTOVO"));
}

// ---------- príkazy zo stránky ----------
void prikaz(char *r) {
  casSpojenia = millis();
  spojene = true;
  if (r[0] == 'F') {
    if (nabite) hod();
  } else if (r[0] == 'X') {
    if (nabite) odisti(F("stop"));
  } else if (r[0] == 'G') {                 // G uhol = pozri sa na mňa
    if (!nabite) krkCiel = krkUhol(atoi(r + 1));
  } else if (r[0] == 'N') {                 // N start rychlost stredKrku
    int a, b, c;
    if (sscanf(r + 1, "%d %d %d", &a, &b, &c) == 3) {
      if (nabite) odisti(F("nastavenie"));
      uholStart = constrain(a, 55, 105);
      rychlost = constrain(b, 40, 100);
      krkStred = constrain(c, 75, 105);
      krkCiel = krkStred;
      pomaly(uholStart);
      Serial.println(F("NASTAVENE"));
    }
  }
  // 'H' iba potvrdzuje, že počítač je pripojený
}

void setup() {
  pinMode(TLACIDLO, INPUT_PULLUP);
  Serial.begin(19200);                     // pomaly, aby sa pri prekreslení LED nestratil znak
  hodServo.write(uholStart);
  krkServo.write(krkStred);
  hodServo.attach(HOD);                     // poradie nemeň, svetlo čaká na druhý impulz
  krkServo.attach(KRK);
  svetlo.begin();
  Serial.println(F("TOMY"));
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      riadok[dlzka] = 0;
      if (dlzka) prikaz(riadok);
      dlzka = 0;
    } else if (c != '\r' && dlzka < sizeof(riadok) - 1) {
      riadok[dlzka++] = c;
    }
  }

  unsigned long t = millis();
  bool tl = digitalRead(TLACIDLO);
  if (tl != tlacidloPred && t - casTlacidla > 50) {
    casTlacidla = t;
    tlacidloPred = tl;
    if (tl == LOW) {
      if (nabite) {
        odisti(F("tlacidlo"));
      } else if (spojene) {
        nabite = true;
        casNabitia = t;
        krkCiel = krkStred;
        Serial.println(F("NABITE"));
      }
    }
  }

  if (nabite && t - casNabitia > NABITE_MAX) odisti(F("cas"));
  if (spojene && t - casSpojenia > SPOJENIE_MAX) {
    spojene = false;
    krkCiel = krkStred;
    if (nabite) odisti(F("spojenie"));
  }
  krokKrku();
  nalada();
}
