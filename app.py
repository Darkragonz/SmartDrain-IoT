
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import paho.mqtt.client as mqtt
from flask import Flask, render_template_string

app = Flask(__name__)

DATABASE = "smartdrain.db"

def save_message(topic, message):
    rain = "Waiting for sensor"
    barrier = "Ready"

    if "Rain detected" in message:
        rain = "Rain detected"
        barrier = "Closing"

    elif "No rain" in message:
        rain = "No rain"
        barrier = "Opening"

    timestamp = datetime.now(
        ZoneInfo("Asia/Kuala_Lumpur")
    ).strftime("%Y-%m-%d %H:%M:%S")

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        INSERT INTO readings
        (topic, message, rain, barrier, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (topic, message, rain, barrier, timestamp))

    connection.commit()
    connection.close()

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker!")
    client.subscribe("iot")

def on_message(client, userdata, msg):
    message = msg.payload.decode()
    print("Received:", message)

    save_message(msg.topic, message)

connection = sqlite3.connect(DATABASE)

connection.execute("""
CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT,
    message TEXT,
    rain TEXT,
    barrier TEXT,
    timestamp TEXT
)
""")

connection.commit()
connection.close()

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect("localhost", 1883, 60)
mqtt_client.loop_start()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>SmartDrain Dashboard</title>
    <meta http-equiv="refresh" content="5">

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef2f7;
            margin: 0;
            padding: 30px;
        }

        h1 { color: #17365d; }

        .cards {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            flex: 1;
            min-width: 180px;
            box-shadow: 0 2px 8px #0001;
        }

        .card h3 { color: #555; }

        .value {
            font-size: 22px;
            font-weight: bold;
        }

        table {
            width: 100%;
            background: white;
            border-collapse: collapse;
            margin-top: 25px;
        }

        th, td {
            padding: 14px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }

        th { background: #17365d; color: white; }

        .footer {
            margin-top: 20px;
            color: #666;
        }
    </style>
</head>

<body>

<h1>SmartDrain Monitoring Dashboard</h1>
<p>IoT-Based Rain Detection and Automated Drainage Barrier System</p>

<div class="cards">

    <div class="card">
        <h3>Rain Sensor Status</h3>
        <div class="value">{{ rain }}</div>
    </div>

    <div class="card">
        <h3>Barrier Status</h3>
        <div class="value">{{ barrier }}</div>
    </div>

    <div class="card">
        <h3>Last Update</h3>
        <div class="value">{{ timestamp }}</div>
    </div>

</div>

<h2>Sensor Event History</h2>

<table>
    <tr>
        <th>No.</th>
        <th>Topic</th>
        <th>Message</th>
        <th>Rain Status</th>
        <th>Barrier</th>
        <th>Time</th>
    </tr>

    {% for item in readings %}
    <tr>
        <td>{{ item[0] }}</td>
        <td>{{ item[1] }}</td>
        <td>{{ item[2] }}</td>
        <td>{{ item[3] }}</td>
        <td>{{ item[4] }}</td>
        <td>{{ item[5] }}</td>
    </tr>
    {% endfor %}
</table>

<p class="footer">
    SmartDrain | CPC357 IoT Architecture & Smart Applications
    | Dashboard refreshes every 5 seconds
</p>

</body>
</html>
"""

@app.route("/")
def dashboard():
    connection = sqlite3.connect(DATABASE)

    readings = connection.execute("""
        SELECT id, topic, message, rain, barrier, timestamp
        FROM readings
        ORDER BY id DESC
        LIMIT 20
    """).fetchall()

    connection.close()

    if readings:
        latest = readings[0]
        rain = latest[3]
        barrier = latest[4]
        timestamp = latest[5]
    else:
        rain = "Waiting for sensor"
        barrier = "Ready"
        timestamp = "No data yet"

    return render_template_string(
        HTML,
        readings=readings,
        rain=rain,
        barrier=barrier,
        timestamp=timestamp
    )

if __name__ == "__main__":
    print("Starting SmartDrain Dashboard...")
    app.run(host="0.0.0.0", port=5000)
