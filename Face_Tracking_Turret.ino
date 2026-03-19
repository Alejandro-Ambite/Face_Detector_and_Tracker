#include <Servo.h>

Servo servo_x;
Servo servo_y;

String inputString = "";

void setup() {
  // put your setup code here, to run once:
  servo_x.attach(2); // horizontal
  servo_y.attach(3); // vertical

  Serial.begin(9600); // opens serial port, sets data rate to 9600 bps

}

void loop() {
  if (Serial.available()) {
    inputString = Serial.readStringUntil('\n'); // Reads incoming data until newline

    int commaIndex = inputString.indexOf(','); // Finds where the comma is

    if (commaIndex > 0) {
      int x = inputString.substring(0, commaIndex).toInt(); // Takes everything before comma and converts to integer 
      int y = inputString.substring(commaIndex + 1).toInt(); // Takes everything after comma and converts to integer

      // Safety clamp (ensures x and y values are between 0 and 180)
      x = constrain(x, 0, 180);
      y = constrain(y, 0, 180);

      servo_x.write(x); // Sends angle commands to servos
      servo_y.write(y);

      // Debug prints (optional)
      Serial.print("X: ");
      Serial.print(x);
      Serial.print("  Y: ");
      Serial.println(y);
    }
  }
}