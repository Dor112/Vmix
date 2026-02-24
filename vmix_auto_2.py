import time
import requests
import xml.etree.ElementTree as ET

# Настройки vMix
VMIX_API = "http://localhost:8088/api"

MICs = [
    {
        "name": "Mic1",           # Точное имя микрофона 1
        "overlay_number": 1,       # Overlay 1
        "title_input": "MicTitle",# Overlay Input 1
        "text_element": "Text1",   # Текстовый элемент
        "threshold": 0.05,         # Порог срабатывания
        "hold_time": 1.5,          # Время показа титра после последней активности
        "reappear_delay": 1.0,     # Задержка перед повторным появлением
        "last_active": 0,
        "last_hidden": 0,
        "title_visible": False
    },
    {
        "name": "Mic2",           # Точное имя микрофона 2
        "overlay_number": 2,       # Overlay 2
        "title_input": "MicTitle2",# Overlay Input 2
        "text_element": "Text1",   # Текстовый элемент
        "threshold": 0.1,
        "hold_time": 1.5,
        "reappear_delay": 1.0,
        "last_active": 0,
        "last_hidden": 0,
        "title_visible": False
    }
]

def get_audio_levels():
    """Получаем уровни микрофонов с vMix XML API"""
    try:
        r = requests.get(VMIX_API, timeout=1)
        root = ET.fromstring(r.text)
        levels = {}
        for inp in root.findall("inputs/input"):
            name = inp.get("title")
            meter = inp.get("meterF1")
            if meter:
                levels[name] = float(meter)
        return levels
    except Exception as e:
        print("Ошибка запроса vMix:", e)
        return {}

def show_title(mic):
    now = time.time()
    if now - mic["last_hidden"] < mic["reappear_delay"]:
        return
    try:
        requests.get(f"{VMIX_API}?Function=SetText&Input={mic['title_input']}&SelectedName={mic['text_element']}&Value= {mic['name']} активен")
        requests.get(f"{VMIX_API}?Function=OverlayInput{mic['overlay_number']}&Input={mic['title_input']}")
        mic["title_visible"] = True
    except Exception as e:
        print(f"Ошибка при показе титра {mic['name']}:", e)

def hide_title(mic):
    try:
        requests.get(f"{VMIX_API}?Function=OverlayInput{mic['overlay_number']}Off")
        mic["last_hidden"] = time.time()
        mic["title_visible"] = False
    except Exception as e:
        print(f"Ошибка при скрытии титра {mic['name']}:", e)

print("▶ vMix auto-title for 2 mics started")

while True:
    try:
        now = time.time()
        levels = get_audio_levels()

        for mic in MICs:
            mic_level = levels.get(mic["name"], 0.0)

            # Обновляем последнюю активность микрофона
            if mic_level > mic["threshold"]:
                mic["last_active"] = now

            # Проверка скрытия Overlay по таймеру
            if mic["title_visible"] and (now - mic["last_active"]) > mic["hold_time"]:
                hide_title(mic)

            # Проверка показа Overlay при активности микрофона
            if mic_level > mic["threshold"] and not mic["title_visible"] and (now - mic["last_hidden"]) > mic["reappear_delay"]:
                show_title(mic)

            # DEBUG
            print(f"{mic['name']}: {mic_level:.2f}, Title visible: {mic['title_visible']}, Last active: {now - mic['last_active']:.2f}s", end=" | ")

        print("\r", end="")
        time.sleep(0.2)

    except KeyboardInterrupt:
        print("\nВыход из программы")
        break
    except Exception as e:
        print("Ошибка:", e)
        time.sleep(1)


