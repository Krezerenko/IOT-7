import paho.mqtt.client as mqtt
import sqlite3
from datetime import datetime

HOST = "localhost"
PORT = 1883
KEEPALIVE = 60
greenhouse_id = "GH_001"

SUB_TOPICS = {
    f"greenhouse/{greenhouse_id}/sensors/temperature": 'temperature',
    f"greenhouse/{greenhouse_id}/sensors/humidity": 'humidity',
    f"greenhouse/{greenhouse_id}/sensors/light": 'light',
    f"greenhouse/{greenhouse_id}/sensors/co2": 'co2'
}

RECORD_DICT = {}
DB_PATH = "mqtt_sensors.db"

LAST_SAVE_TIME = datetime.now()


def setup_db(db_path: str):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS sensor_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        sensor TEXT,
        topic TEXT,
        value REAL
    )
    """)
    conn.commit()
    return conn


def insert_record(conn, sensor, topic, value):
    ts = datetime.now().isoformat()
    conn.execute(
        "INSERT INTO sensor_data (timestamp, sensor, topic, value) VALUES (?, ?, ?, ?)",
        (ts, sensor, topic, value),
    )
    conn.commit()


def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    for topic in SUB_TOPICS.keys():
        client.subscribe(topic)


def on_message(client, userdata, msg):
    global LAST_SAVE_TIME
    payload = msg.payload.decode()
    topic = msg.topic

    param_name = SUB_TOPICS[topic]
    RECORD_DICT[param_name] = payload
    RECORD_DICT['time'] = str(datetime.now())
    if (datetime.now() - LAST_SAVE_TIME).total_seconds() < 5:
        return
    LAST_SAVE_TIME = datetime.now()

    for sensor, data in RECORD_DICT.items():
        insert_record(userdata["db_conn"], sensor, msg.topic, data)

    print(topic + " " + payload)


# Создание mqtt клиента и запуск сбора данных
def main():
    conn = setup_db(DB_PATH)
    client = mqtt.Client(userdata={"db_conn": conn})
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(HOST, PORT, KEEPALIVE)

    client.loop_forever()


if __name__ == "__main__":
    main()
