// Žuvačkomet: Arduino Nano + servo MG996R
// D2 = tlačidlo na GND, D3 = LED cez odpor 220 ohm, D9 = signál serva
// Servo napájaj zo zdroja 5 V 3 A, nie z Arduina. GND zdroja a Arduina musia byť spojené.
//
// Jedno stlačenie tlačidla = jeden hod. Bez stlačenia krabička nehodí nikdy.

#include <Servo.h>

const byte TLACIDLO = 2, LED = 3, SERVO = 9;

// Medze serva. Program zo stránky ich nevie prekročiť.
const int UHOL_MIN = 20, UHOL_MAX = 160;

const unsigned long NABITE_MAX = 30000;  // po 30 s sa sama odistí
const unsigned long SPOJENIE_MAX = 1000; // bez počítača sa odistí po 1 s

Servo servo;
int uholStart = 60;    // ramienko vzadu, sem dáš žuvačku
int uholStop = 110;    // tu ramienko zastane a žuvačka letí
int rychlost = 100;    // percentá

bool nabite = false, tlacidloPred = HIGH;
unsigned long casNabitia = 0, casSpojenia = 0, casTlacidla = 0;

char riadok[24];
byte dlzka = 0;

void odisti(const char *preco) {
  nabite = false;
  digitalWrite(LED, LOW);
  Serial.print(F("ODISTENE "));
  Serial.println(preco);
}

void pomaly(int ciel) {
  int teraz = servo.read();
  while (teraz != ciel) {
    teraz += (ciel > teraz) ? 1 : -1;
    servo.write(teraz);
    delay(15);
  }
}

void hod() {
  odisti("hod");
  if (rychlost >= 100) {
    servo.write(uholStop);
  } else {
    // Servo prejde 60 stupňov asi za 140 ms, pri nižšej rýchlosti to natiahneme.
    int smer = (uholStop > uholStart) ? 1 : -1;
    long krok = 2333L * 100 / rychlost;  // mikrosekundy na stupeň
    for (int u = uholStart; u != uholStop; u += smer) {
      servo.write(u + smer);
      delayMicroseconds(krok);
    }
  }
  delay(500);
  pomaly(uholStart);
  Serial.println(F("HOTOVO"));
}

void prikaz(char *r) {
  casSpojenia = millis();
  if (r[0] == 'F') {
    if (nabite) hod();
  } else if (r[0] == 'X') {
    if (nabite) odisti("stop");
  } else if (r[0] == 'N') {  // N start stop rychlost
    int a, b, c;
    if (sscanf(r + 1, "%d %d %d", &a, &b, &c) == 3) {
      if (nabite) odisti("nastavenie");
      uholStart = constrain(a, UHOL_MIN, UHOL_MAX);
      uholStop = constrain(b, UHOL_MIN, UHOL_MAX);
      rychlost = constrain(c, 30, 100);
      pomaly(uholStart);
      Serial.println(F("NASTAVENE"));
    }
  }
  // 'H' iba potvrdzuje, že počítač je pripojený
}

void setup() {
  pinMode(TLACIDLO, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
  Serial.begin(115200);
  servo.write(uholStart);
  servo.attach(SERVO);
  Serial.println(F("KRABICKA"));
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
        odisti("tlacidlo");
      } else if (t - casSpojenia < SPOJENIE_MAX) {
        nabite = true;
        casNabitia = t;
        digitalWrite(LED, HIGH);
        Serial.println(F("NABITE"));
      }
    }
  }

  if (nabite && t - casNabitia > NABITE_MAX) odisti("cas");
  if (nabite && t - casSpojenia > SPOJENIE_MAX) odisti("spojenie");
}
