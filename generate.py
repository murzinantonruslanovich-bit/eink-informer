import requests
import requests
import time
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

# 1. Запрос расширенной погоды для Москвы (Open-Meteo)
host = "api." + "open-meteo" + ".com"
base_url = "https://" + host + "/v1/forecast"
params = {
    "latitude": 55.7558,
    "longitude": 37.6173,
    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
    "daily": "weather_code,temperature_2m_max,temperature_2m_min",
    "wind_speed_unit": "ms",
    "timezone": "Europe/Moscow",
    "forecast_days": 2
}
data = requests.get(base_url, params=params, timeoudata = None
for _ in range(3):
    try:
        resp = requests.get(base_url, params=params, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        break
    except Exception as e:
        print("Retry due to:", e)
        time.sleep(5)

if not data:
    raise RuntimeError("Не удалось получить данные от Open-Meteo после 3 попыток")
t=15).json()

cur = data["current"]
daily = data["daily"]

temp = round(cur["temperature_2m"])
feels = round(cur["apparent_temperature"])
humidity = round(cur["relative_humidity_2m"])
wind = round(cur["wind_speed_10m"], 1)
wcode = cur["weather_code"]

t_max = round(daily["temperature_2m_max"][0])
t_min = round(daily["temperature_2m_min"][0])

tom_code = daily["weather_code"][1]
tom_max = round(daily["temperature_2m_max"][1])
tom_min = round(daily["temperature_2m_min"][1])

def get_weather_text(code):
    return {
        0: "Ясно", 1: "Малооблачно", 2: "Переменная облачность", 3: "Пасмурно",
        45: "Туман", 48: "Изморозь", 51: "Лёгкая морось", 53: "Морось", 55: "Сильная морось",
        61: "Небольшой дождь", 63: "Дождь", 65: "Сильный дождь",
        71: "Небольшой снег", 73: "Снег", 75: "Сильный снег", 77: "Снежные зёрна",
        80: "Ливень", 85: "Снегопад", 95: "Гроза"
    }.get(code, "Облачно")

# 2. Дата и время по Москве (UTC+3)
msk = datetime.now(timezone(timedelta(hours=3)))
months = ["января", "февраля", "марта", "апреля", "мая", "июня",
          "июля", "августа", "сентября", "октября", "ноября", "декабря"]
weekdays = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]

day_str = f"{msk.day} {months[msk.month - 1]}"
weekday_str = weekdays[msk.weekday()]
updated_str = msk.strftime("%H:%M")

# Автоматическая ночная тема (с 22:00 до 07:00)
#is_night = msk.hour >= 22 or msk.hour < 7
#bg_color = 0 if is_night else 255
#fg_color = 255 if is_night else 0
#sec_color = 190 if is_night else 75
#line_color = 110 if is_night else 150

bg_color = 255
fg_color = 0
sec_color = 75
line_color = 150


# 3. Создание холста 600x800
img = Image.new("L", (600, 800), color=bg_color)
draw = ImageDraw.Draw(img)

font_date = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
font_week = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)
font_temp = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 132)
font_desc = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
font_info = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
font_tom_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
font_foot = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)

# Функция отрисовки иконки погоды
def draw_weather_icon(cx, cy, code, scale=1.0):
    r = int(28 * scale)
    if code in (0, 1):  # Солнце
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fg_color, width=max(2, int(4 * scale)))
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7)]:
            x1, y1 = cx + int(dx * r * 1.35), cy + int(dy * r * 1.35)
            x2, y2 = cx + int(dx * r * 1.75), cy + int(dy * r * 1.75)
            draw.line([(x1, y1), (x2, y2)], fill=fg_color, width=max(2, int(4 * scale)))
    else:  # Облако + осадки
        if code == 2:
            draw.ellipse([cx - int(35 * scale), cy - int(35 * scale), cx - int(5 * scale), cy - int(5 * scale)],
                         outline=fg_color, width=max(2, int(3 * scale)))
        draw.rounded_rectangle([cx - int(45 * scale), cy - int(10 * scale), cx + int(45 * scale), cy + int(22 * scale)],
                               radius=int(15 * scale), fill=bg_color, outline=fg_color, width=max(2, int(4 * scale)))
        draw.ellipse([cx - int(28 * scale), cy - int(28 * scale), cx + int(12 * scale), cy + int(10 * scale)],
                     fill=bg_color, outline=fg_color, width=max(2, int(4 * scale)))
        draw.rectangle([cx - int(24 * scale), cy - int(8 * scale), cx + int(10 * scale), cy + int(8 * scale)], fill=bg_color)
        if code in (51, 53, 55, 61, 63, 65, 80, 95):  # Дождь
            for ox in (-22, 0, 22):
                draw.line([(cx + int(ox * scale), cy + int(28 * scale)),
                           (cx + int((ox - 8) * scale), cy + int(46 * scale))],
                          fill=fg_color, width=max(2, int(3 * scale)))
        elif code in (71, 73, 75, 77, 85):  # Снег
            for ox in (-22, 0, 22):
                sx, sy = cx + int(ox * scale), cy + int(36 * scale)
                draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=fg_color)

# Верх: Дата и день недели
draw.text((40, 38), day_str, fill=fg_color, font=font_date)
draw.text((40, 112), weekday_str, fill=sec_color, font=font_week)
draw.line([(40, 168), (560, 168)], fill=fg_color, width=3)

# Центр: Температура и иконка
draw.text((38, 192), f"{temp:+d}°", fill=fg_color, font=font_temp)
draw_weather_icon(480, 265, wcode, scale=1.25)

draw.text((40, 350), get_weather_text(wcode), fill=fg_color, font=font_desc)
draw.text((40, 405), f"Ощущается как {feels:+d}°", fill=sec_color, font=font_info)
draw.text((40, 445), f"Днём {t_max:+d}°  •  Ночью {t_min:+d}°", fill=sec_color, font=font_info)
draw.text((40, 485), f"Ветер: {wind} м/с  •  Влажность: {humidity}%", fill=sec_color, font=font_info)

# Блок прогноза на завтра
draw.line([(40, 542), (560, 542)], fill=line_color, width=2)
draw.text((40, 565), "ЗАВТРА", fill=sec_color, font=font_tom_title)
draw_weather_icon(515, 615, tom_code, scale=0.75)
draw.text((40, 610), f"{tom_max:+d}° / {tom_min:+d}° — {get_weather_text(tom_code)}", fill=fg_color, font=font_info)

# Подвал
draw.line([(40, 690), (560, 690)], fill=line_color, width=2)
draw.text((40, 710), f"Москва  •  обновлено в {updated_str}", fill=sec_color, font=font_foot)

img.save("dashboard.png")
