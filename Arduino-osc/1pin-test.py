const int analogPin = A0; // Используем один пин

void setup() {
  Serial.begin(115200);
  Serial.println("Мониторинг одного аналогового пина A0:");
}

void loop() {
  int sensorValue = analogRead(analogPin);
  float voltage = sensorValue * (5.0 / 1023.0);
  
  Serial.print("A0: ");
  Serial.print(sensorValue);
  Serial.print(" (");
  Serial.print(voltage, 3);
  Serial.println("V)");
  
  delay(100);
}
