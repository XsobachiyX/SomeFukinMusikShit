// Простая программа для чтения аналоговых сигналов 0-5V
const int numPins = 6; // Arduino Uno имеет 6 аналоговых пинов (A0-A5)
int analogPins[numPins] = {A0, A1, A2, A3, A4, A5};
int sensorValues[numPins];

void setup() {
  // Инициализируем последовательный порт
  Serial.begin(115200);
  
  // Выводим заголовок
  Serial.println("Аналоговые значения 0-5V:");
  Serial.println("Пин\tЗначение\tНапряжение(V)");
  Serial.println("--------------------------------");
}

void loop() {
  // Читаем значения со всех аналоговых пинов
  for (int i = 0; i < numPins; i++) {
    sensorValues[i] = analogRead(analogPins[i]);
  }
  
  // Выводим значения в Serial Monitor
  for (int i = 0; i < numPins; i++) {
    // Преобразуем значение в напряжение (0-5V)
    float voltage = sensorValues[i] * (5.0 / 1023.0);
    
    Serial.print("A");
    Serial.print(i);
    Serial.print("\t");
    Serial.print(sensorValues[i]);
    Serial.print("\t\t");
    Serial.print(voltage, 3); // Выводим с 3 знаками после запятой
    Serial.println("V");
  }
  
  Serial.println("--------------------------------");
  
  // Ждем перед следующим чтением
  delay(100); // Обновление 10 раз в секунду
}
