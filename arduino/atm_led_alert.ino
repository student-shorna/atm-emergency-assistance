// Reference sketch reconstructed for the documented serial protocol.
// Confirm actual pins, resistors, and GND before connecting hardware.
const int GREEN = 2, YELLOW = 3, RED = 4;

void setIndicator(char command) {
  digitalWrite(GREEN, command == 'G' ? HIGH : LOW);
  digitalWrite(YELLOW, command == 'Y' ? HIGH : LOW);
  digitalWrite(RED, command == 'R' ? HIGH : LOW);
}

void setup() {
  pinMode(GREEN, OUTPUT);
  pinMode(YELLOW, OUTPUT);
  pinMode(RED, OUTPUT);
  setIndicator('O');
  Serial.begin(9600);
}

void loop() {
  if (Serial.available()) {
    char command = Serial.read();
    if (command == 'G' || command == 'Y' || command == 'R' || command == 'O') {
      setIndicator(command);
    }
  }
}
