import json
import sys
import xml.etree.ElementTree as ET


# Парсинг json файла и вывод
def parse_json_file(filename):
    with open(filename, 'r') as file:
        data = json.load(file)

    print("=" * 80)
    print(f"Данные из JSON файла ({len(data)} записей):")
    print("=" * 80)

    for i, record in enumerate(data, 1):
        print(f"Запись #{i}:")
        print(f"  ID чемодана: {record.get('case-id', 'N/A')}")
        print(f"  Влажность: {record.get('humidity', 'N/A')}")
        print(f"  Движение: {record.get('motion', 'N/A')}")
        print(f"  Напряжение: {record.get('voltage', 'N/A')}")
        print(f"  Время: {record.get('time', 'N/A')}")
        print("-" * 40)


# Парсинг xml файла и вывод
def parse_xml_file(filename):
    tree = ET.parse(filename)
    root = tree.getroot()

    records = root.findall('record')

    print("=" * 80)
    print(f"Данные из XML файла ({len(records)} записей):")
    print("=" * 80)

    for i, record in enumerate(records, 1):
        print(f"Запись #{i}:")

        case_id = record.find('case-id')
        humidity = record.find('humidity')
        motion = record.find('motion')
        voltage = record.find('voltage')
        time_elem = record.find('time')

        print(f"  ID чемодана: {case_id.text if case_id is not None else 'N/A'}")
        print(f"  Влажность: {humidity.text if humidity is not None else 'N/A'}")
        print(f"  Движение: {motion.text if motion is not None else 'N/A'}")
        print(f"  Напряжение: {voltage.text if voltage is not None else 'N/A'}")
        print(f"  Время: {time_elem.text if time_elem is not None else 'N/A'}")
        print("-" * 40)


# Запуск парсера и обработка ошибок
def main():
    try:
        argv = sys.argv
        filename = argv[1]
        parse_json_file(filename)

    except FileNotFoundError as e:
        print(f"Ошибка: Файл не найден - {e}")
    except json.JSONDecodeError as e:
        try:
            parse_xml_file(filename)
        except ET.ParseError as e:
            print(f"Ошибка: Неверный формат файла")
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()