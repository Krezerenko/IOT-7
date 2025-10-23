import paho.mqtt.client as mqtt
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime

# Параметры подключения к MQTT-брокеру
HOST = "192.168.1.24"
PORT = 1883
KEEPALIVE = 60

# MQTT топики для подключения
SUB_TOPICS = {
    '/devices/wb-msw-v3_64/controls/Humidity': 'humidity',
    '/devices/wb-msw-v3_64/controls/Current Motion': 'motion',
    '/devices/battery/controls/Voltage': 'voltage'
}

# Хранение собранных данных в оперативной памяти
RECORD_LIST = []
RECORD_DICT = {'case-id': HOST[-2::]}
for value in SUB_TOPICS.values():
    RECORD_DICT[value] = 0
RECORD_DICT['time'] = ''

LAST_SAVE_TIME = datetime.now()


# Вызывается при подписке на топик
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    for topic in SUB_TOPICS.keys():
        client.subscribe(topic)


# Вызывается при получении сообщения от топика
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

    RECORD_LIST.append(RECORD_DICT.copy())

    print(topic + " " + payload)

    # Запись данных в json файл
    with open('data.json', 'w') as file:
        json_string = json.dumps(RECORD_LIST)
        file.write(json_string)

    # Запись данных в xml файл
    with open('data.xml', 'w') as file:
        root = ET.Element("root")
        for record in RECORD_LIST:
            record_xml = ET.SubElement(root, "record")
            case_id = record['case-id']
            case_id.text = str(case_id)
            humidity = ET.SubElement(record_xml, "humidity")
            humidity.text = record['humidity']
            voltage = ET.SubElement(record_xml, "voltage")
            voltage.text = record['voltage']
            motion = ET.SubElement(record_xml, "motion")
            motion.text = record['motion']
            time = ET.SubElement(record_xml, "time")
            time.text = record['time']

        xml_string = ET.tostring(root, encoding="utf-8")
        parsed = minidom.parseString(xml_string)
        pretty_string = parsed.toprettyxml(indent=" ")

        file.write(pretty_string)


# Создание mqtt клиента и запуск сбора данных
def main():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(HOST, PORT, KEEPALIVE)

    client.loop_forever()


if __name__ == "__main__":
    main()
