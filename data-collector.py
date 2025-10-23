import paho.mqtt.client as mqtt
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime

# Параметры подключения к MQTT-брокеру
HOST = "192.168.1.24"
PORT = 1883
KEEPALIVE = 60

SUB_TOPICS = {
    '/devices/wb-msw-v3_64/controls/Humidity': 'humidity',
    '/devices/wb-msw-v3_64/controls/Current Motion': 'motion',
    '/devices/battery/controls/Voltage': 'voltage'
}

JSON_LIST = []
JSON_DICT = {}
for value in SUB_TOPICS.values():
    JSON_DICT[value] = 0

last_save_time = datetime.now()


def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    for topic in SUB_TOPICS.keys():
        client.subscribe(topic)

def on_message(client, userdata, msg):
    global last_save_time, file_counter
    payload = msg.payload.decode()
    topic = msg.topic

    param_name = SUB_TOPICS[topic]
    JSON_DICT[param_name] = payload
    JSON_DICT['time'] = str(datetime.now())
    if (datetime.now() - last_save_time).total_seconds() < 5:
        return
    last_save_time = datetime.now()

    JSON_LIST.append(JSON_DICT.copy())

    print(topic + " " + payload)

    with open('data.json', 'w') as file:
        json_string = json.dumps(JSON_LIST)
        file.write(json_string)

    with open('data.xml', 'w') as file:
        root = ET.Element("root")
        for record in JSON_LIST:
            record_xml = ET.SubElement(root, "record")
            humidity = ET.SubElement(record_xml, "humidity")
            humidity.text = record['humidity']
            voltage = ET.SubElement(record_xml, "voltage")
            voltage.text = record['voltage']
            motion = ET.SubElement(record_xml, "motion")
            motion.text = record['motion']

        xml_string = ET.tostring(root, encoding="utf-8")
        parsed = minidom.parseString(xml_string)
        pretty_string = parsed.toprettyxml(indent=" ")

        file.write(pretty_string)



def main():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(HOST, PORT, KEEPALIVE)

    client.loop_forever()


if __name__ == "__main__":
    main()