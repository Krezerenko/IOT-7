import dataclasses
import random
import time

import paho.mqtt.client as mqtt
from datetime import datetime


@dataclasses.dataclass
class SensorData:
    greenhouse_id: str
    timestamp: str
    temperature: float
    humidity: float
    light: int
    co2: int

    def as_dict(self):
        return dataclasses.asdict(self)

    def __str__(self):
        return (f"[{self.timestamp[11:19]}] "
                f"Темп: {self.temperature:5.1f}°C | "
                f"Вл-ть: {self.humidity:5.1f}% | "
                f"Свет: {self.light:4d}lux | "
                f"CO2: {self.co2:4d}ppm")


class SensorEmulator:
    """Эмулятор датчиков теплицы"""

    def __init__(self, greenhouse_id="GH_001", broker_host="localhost", broker_port=1883):
        self.greenhouse_id = greenhouse_id
        self.broker_host = broker_host
        self.broker_port = broker_port

        self.mqtt_client = mqtt.Client()
        self.mqtt_client.on_connect = self.on_connect
        self.mqtt_client.on_publish = self.on_publish
        self.sensor_readings = {
            'temperature': {'min': 18.0, 'max': 35.0, 'current': 25.0, 'trend': 0.1},
            'humidity': {'min': 40.0, 'max': 85.0, 'current': 65.0, 'trend': 0.2},
            'light': {'min': 0, 'max': 2000, 'current': 1200, 'trend': -10},
            'co2': {'min': 300, 'max': 1200, 'current': 500, 'trend': 5}
        }

        self.mqtt_topics = {
            'temperature': f"greenhouse/{greenhouse_id}/sensors/temperature",
            'humidity': f"greenhouse/{greenhouse_id}/sensors/humidity",
            'light': f"greenhouse/{greenhouse_id}/sensors/light",
            'co2': f"greenhouse/{greenhouse_id}/sensors/co2"
        }

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print(f"Успешное подключение к MQTT брокеру {self.broker_host}:{self.broker_port}")
        else:
            print(f"Ошибка подключения к MQTT брокеру. Код: {rc}")

    def on_publish(self, client, userdata, mid):
        print(f"Сообщение опубликовано (mid: {mid})")

    def update_sensor_readings(self):
        for sensor, params in self.sensor_readings.items():
            change = params['trend'] + random.uniform(-1, 1)
            params['current'] += change

            if params['current'] < params['min']:
                params['current'] = params['min']
                params['trend'] = abs(params['trend'])
            elif params['current'] > params['max']:
                params['current'] = params['max']
                params['trend'] = -abs(params['trend'])

            if random.random() < 0.1:
                params['trend'] = random.uniform(-1, 1)

    def generate_sensor_data(self) -> SensorData:
        self.update_sensor_readings()

        hour = datetime.now().hour
        if 6 <= hour <= 18:
            temp_multiplier = 1.0 + (min(hour - 6, 18 - hour) * 0.05)
            light_multiplier = 1.0 + (min(hour - 6, 18 - hour) * 0.1)
        else:
            temp_multiplier = 0.8
            light_multiplier = 0.1

        return SensorData(
            greenhouse_id=self.greenhouse_id,
            timestamp=datetime.now().isoformat(),
            temperature=round(self.sensor_readings['temperature']['current'] * temp_multiplier, 1),
            humidity=round(self.sensor_readings['humidity']['current'], 1),
            light=int(self.sensor_readings['light']['current'] * light_multiplier),
            co2=int(self.sensor_readings['co2']['current'])
        )

    def publish(self, sensor_data: SensorData):
        msgs = [
            (self.mqtt_topics["temperature"], sensor_data.temperature),
            (self.mqtt_topics["humidity"], sensor_data.humidity),
            (self.mqtt_topics["light"], sensor_data.light),
            (self.mqtt_topics["co2"], sensor_data.co2)
        ]
        for topic, value in msgs:
            self.mqtt_client.publish(topic, str(value))
        # print(sensor_data)

    def start_emulation(self, interval):
        print(f"Запуск эмуляции датчиков теплицы {self.greenhouse_id}")
        self.mqtt_client.connect(self.broker_host, self.broker_port, 60)

        try:
            while True:
                data = self.generate_sensor_data()

                self.publish(data)
                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\nЭмуляция остановлена пользователем")


if __name__ == "__main__":
    emulator = SensorEmulator(
        greenhouse_id="GH_001",
        broker_host="localhost",
        broker_port=1883
    )
    emulator.start_emulation(interval=1)
