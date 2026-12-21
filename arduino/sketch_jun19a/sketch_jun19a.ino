int redLED = 8;
int yellowLED = 9;
int greenLED = 10;

void setup() {
  pinMode(redLED, OUTPUT);
  pinMode(yellowLED, OUTPUT);
  pinMode(greenLED, OUTPUT);

  Serial.begin(9600);
}

void loop() {

  if (Serial.available()) {

    char command = Serial.read();

    digitalWrite(redLED, LOW);
    digitalWrite(yellowLED, LOW);
    digitalWrite(greenLED, LOW);

    if (command == 'R')
      digitalWrite(redLED, HIGH);

    else if (command == 'Y')
      digitalWrite(yellowLED, HIGH);

    else if (command == 'G')
      digitalWrite(greenLED, HIGH);
  }
}