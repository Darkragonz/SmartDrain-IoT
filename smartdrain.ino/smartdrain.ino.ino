
#include <WiFi.h>
#include <PubSubClient.h>
#include <ESP32Servo.h>

// WiFi
const char* ssid = "POCO X6 5G";
const char* password = "afiq7355#";

// Google Cloud MQTT
const char* mqtt_server = "34.56.41.203";

// Confirmed Maker pins
const int rainPin = 4;
const int greenLED = 9;
const int redLED = 5;
const int yellowLED = 6;
const int servoPin = 7;

// Objects
WiFiClient espClient;
PubSubClient client(espClient);
Servo barrier;

// Rain state
bool previousRainState = false;

// Servo calibration
const int SERVO_STOP = 90;
const int SERVO_OPEN = 0;
const int SERVO_CLOSE = 180;
const int SERVO_MOVE_TIME = 4000;

void setup_wifi() {
  Serial.print("Connecting to WiFi");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected!");
  Serial.println(WiFi.localIP());
}

void reconnect() {
  while (!client.connected()) {
    Serial.println("Connecting to MQTT...");

    if (client.connect("SmartDrain")) {
      Serial.println("MQTT connected!");
      client.publish("iot", "SmartDrain Online");
    } else {
      Serial.print("MQTT failed: ");
      Serial.println(client.state());
      delay(3000);
    }
  }
}

void moveBarrier(int direction) {
  barrier.write(direction);
  delay(SERVO_MOVE_TIME);
  barrier.write(SERVO_STOP);
}

void setup() {
  Serial.begin(9600);

  pinMode(rainPin, INPUT);

  pinMode(greenLED, OUTPUT);
  pinMode(redLED, OUTPUT);
  pinMode(yellowLED, OUTPUT);

  barrier.setPeriodHertz(50);
  barrier.attach(servoPin, 500, 2400);
  barrier.write(SERVO_STOP);

  setup_wifi();

  client.setServer(mqtt_server, 1883);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }

  client.loop();

  int rainValue = digitalRead(rainPin);
  bool rainDetected = !rainValue;

  if (rainDetected != previousRainState) {

    digitalWrite(yellowLED, HIGH);
    digitalWrite(greenLED, LOW);
    digitalWrite(redLED, LOW);

    if (rainDetected) {
      Serial.println("RAIN DETECTED!");

      moveBarrier(SERVO_CLOSE);

      digitalWrite(redLED, HIGH);

      client.publish("iot", "Rain detected - Barrier closing");
    }
    else {
      Serial.println("NO RAIN");

      moveBarrier(SERVO_OPEN);

      digitalWrite(greenLED, HIGH);

      client.publish("iot", "No rain - Barrier opening");
    }

    digitalWrite(yellowLED, LOW);

    previousRainState = rainDetected;
  }

  delay(200);
}
