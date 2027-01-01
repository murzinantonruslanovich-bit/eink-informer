import requests
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

host = "api." + "open-meteo" + ".com"
base_url = "https://" + host + "/v1/forecast"

params = {
    "latitude": 55.75,
    "longitude": 37.61,
    "current_weather": "true",
    "daily": "temperature_2m_max,temperature_2m_min",
    "timezone": "Europe/Moscow"
}
data = requests.get(base_url, params=params, timeout=15).json()

temp = round(data["current_weather"]["temperature"])
t_max = round(data["daily"]["temperature_2m_max"][0])
t_min = round(data["daily"]["temperature_2m_min"][0])
wcode = data["current_weather"]["weathercode"]

weather_desc = {
    0: "Ясно", 1: "Преимущественно ясно", 2: "Переменная облачность", 3: "Пасмурно",
    45: "Туман", 48: "Изморозь", 51: "Лёгкая морось", 53: "Морось", 55: "Сильная морось",
    61: "Небольшой дождь", 63: "Дождь", 65: "Сильный дождь",
    71: "Небольшой снег", 73: "Снег", 75: "Сильный снег", 77: "Снежные зёрна",
    80: "Ливень", 85: "Снегопад", 95: "Гроза"
}.get(wcode, "Облачно")

msk = datetime.now(timezone(timedelta(hours=3)))
months = ["января", "февраля", "марта", "апреля", "мая", "июня",
          "июля", "августа", "сентября", "октября", "ноября", "декабря"]
weekdays = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]

day_str = f"{msk.day} {months[msk.month - 1]}"
weekday_str = weekdays[msk.weekday()]
updated_str = msk.strftime("%H:%M")

img = Image.new("L", (600, 800), color=255)
draw = ImageDraw.Draw(img)

font_date = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
font_week = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 38)
font_temp = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 145)
font_desc = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
font_range = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
font_foot = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)

draw.text((40, 55), day_str, fill=0, font=font_date)
draw.text((40, 140), weekday_str, fill=70, font=font_week)
draw.line([(40, 215), (560, 215)], fill=0, width=4)

draw.text((40, 270), f"{temp:+d}°", fill=0, font=font_temp)
draw.text((40, 460), weather_desc, fill=0, font=font_desc)
draw.text((40, 535), f"Днём {t_max:+d}°   •   Ночью {t_min:+d}°", fill=60, font=font_range)

draw.line([(40, 710), (560, 710)], fill=160, width=2)
draw.text((40, 735), f"Москва  •  обновлено в {updated_str}", fill=90, font=font_foot)

img.save("dashboard.png")
