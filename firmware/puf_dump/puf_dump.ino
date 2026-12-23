#include <Arduino.h>

const int N = 1024;
// Not zeroed at startup: holds the raw power-up state of these SRAM cells
volatile uint8_t puf[N] __attribute__((section(".noinit")));

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println(F("BEGIN"));
  for (int i = 0; i < N; i++) {
    if (puf[i] < 16) Serial.print('0');
    Serial.print(puf[i], HEX);
    if (i % 32 == 31) Serial.println();
  }
  Serial.println(F("END"));
}

void loop() {}
