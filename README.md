# SmartDrain
## IoT-Based Rain Detection and Automated Drainage Barrier System

### Project Description
SmartDrain is an IoT-based system designed to address
urban flooding challenges under UN Sustainable
Development Goal 11 (Sustainable Cities and Communities).

The system uses a Maker Feather S3 and rain sensor to
detect rainfall conditions. LEDs indicate system status,
while a servo motor controls a miniature drainage barrier.

Sensor information is transmitted through MQTT to a
Google Cloud virtual machine. A Flask web dashboard
displays the received sensor events.

### Hardware
- Maker Feather S3
- Digital rain sensor
- Green LED
- Yellow LED
- Red LED
- SG90 continuous-rotation servo
- Breadboard and resistors

### Software and Technologies
- Arduino IDE
- MQTT / Mosquitto
- Python
- Paho MQTT
- Flask
- SQLite
- Google Cloud VM

### Installation

Install required Python packages:

    sudo apt install python3-paho-mqtt python3-flask

### Running the Dashboard

    python3 app.py

Open:

    http://YOUR_VM_EXTERNAL_IP:5000

### MQTT Configuration
Broker: Google Cloud VM
Port: 1883
Topic: iot

### Project Objective
To demonstrate an IoT system that detects rainfall,
controls a drainage barrier and transmits sensor events
to a cloud-based visualization application.
