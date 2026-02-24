import time
import requests
import xml.etree.ElementTree as ET

VMIX_API = "http://localhost:8088/api"
MIC_NAME = "Mic1"       # Точное имя микрофона
TITLE_INPUT = "MicTitle" # Overlay Input с текстом
TEXT_ELEMENT = "Text1"    # Имя текстового элемента

THRESHOLD = 0.05
HOLD_TIME = 1.5
REAPPEAR_DELAY = 1.0

last_active = 0
title_visible = False
last_hidden = 0

OVERLAY_NUMBER = 1  # Overlay 1

def get_audio_levels():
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

def show_title(text):
    global last_hidden, title_visible
    now = time.time()
    if now - last_hidden < REAPPEAR_DELAY:
        return
    try:
        requests.get(f"{VMIX_API}?Function=SetText&Input={TITLE_INPUT}&SelectedName={TEXT_ELEMENT}&Value={text}")
        requests.get(f"{VMIX_API}?Function=OverlayInput{OVERLAY_NUMBER}&Input={TITLE_INPUT}")
        title_visible = True
    except Exception as e:
        print("Ошибка при показе титра:", e)

def hide_title():
    global last_hidden, title_visible
    try:
        requests.get(f"{VMIX_API}?Function=OverlayInput{OVERLAY_NUMBER}Off")
        last_hidden = time.time()
        title_visible = False
    except Exception as e:
        print("Ошибка при скрытии титра:", e)

print("▶ vMix auto-title started")

while True:
    try:
        now = time.time()
        levels = get_audio_levels()
        mic_level = levels.get(MIC_NAME, 0.0)

        # Обновляем последнюю активность микрофона
        if mic_level > THRESHOLD:
            last_active = now

        # Проверка скрытия Overlay по таймеру
        if title_visible and (now - last_active) > HOLD_TIME:
            hide_title()

        # Проверка показа Overlay при активности микрофона
        if mic_level > THRESHOLD and not title_visible and (now - last_hidden) > REAPPEAR_DELAY:
            show_title("🎤 Микрофон активен")

        # DEBUG
        print(f"Mic: {mic_level:.2f}, Title visible: {title_visible}, Last active: {now - last_active:.2f}s", end="\r")
        time.sleep(0.2)

    except KeyboardInterrupt:
        print("\nВыход из программы")
        break
    except Exception as e:
        print("Ошибка:", e)
        time.sleep(1)