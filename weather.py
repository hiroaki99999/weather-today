"""狭山市・ふじみ野市の今日の朝昼晩の天気と気温を weather.txt に書き出す（Open-Meteo 使用）。
GitHub Actions が毎朝実行し、iPhone のショートカットが 6:30 にこのファイルを読んで通知する"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

CITIES = [("狭山市", 35.8528, 139.4122), ("ふじみ野市", 35.8795, 139.5197)]
SLOTS = [("朝", 9), ("昼", 12), ("晩", 18)]
JST = timezone(timedelta(hours=9))

WMO = {
    0: "☀️晴", 1: "🌤晴", 2: "⛅️曇時々晴", 3: "☁️曇",
    45: "🌫霧", 48: "🌫霧",
    51: "🌦霧雨", 53: "🌦霧雨", 55: "🌦霧雨", 56: "🌧着氷霧雨", 57: "🌧着氷霧雨",
    61: "🌧小雨", 63: "🌧雨", 65: "🌧大雨", 66: "🌧着氷雨", 67: "🌧着氷雨",
    71: "🌨小雪", 73: "🌨雪", 75: "❄️大雪", 77: "🌨霧雪",
    80: "🌦にわか雨", 81: "🌧にわか雨", 82: "⛈激しいにわか雨",
    85: "🌨にわか雪", 86: "❄️にわか雪",
    95: "⛈雷雨", 96: "⛈雷雨", 99: "⛈雷雨",
}


def fetch():
    lats = ",".join(str(c[1]) for c in CITIES)
    lons = ",".join(str(c[2]) for c in CITIES)
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lats}&longitude={lons}"
        "&hourly=temperature_2m,weather_code,precipitation_probability"
        "&daily=temperature_2m_max,temperature_2m_min"
        "&timezone=Asia%2FTokyo&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def main():
    for attempt in range(5):
        try:
            data = fetch()
            break
        except Exception as e:
            if attempt == 4:
                sys.exit(f"天気の取得に失敗しました: {e}")
            time.sleep(30)
    blocks = []
    for (name, _, _), d in zip(CITIES, data):
        h = d["hourly"]
        parts = []
        for label, hour in SLOTS:
            w = WMO.get(h["weather_code"][hour], "?")
            t = round(h["temperature_2m"][hour])
            p = h["precipitation_probability"][hour]
            parts.append(f"{label} {w} {t}℃ ☔{p}%")
        hi = round(d["daily"]["temperature_2m_max"][0])
        lo = round(d["daily"]["temperature_2m_min"][0])
        blocks.append(f"【{name}】最高{hi}℃/最低{lo}℃\n" + "\n".join(parts))
    today = datetime.now(JST)
    head = f"{today.month}/{today.day}（{'月火水木金土日'[today.weekday()]}）の天気"
    with open("weather.txt", "w", encoding="utf-8") as f:
        f.write(head + "\n\n" + "\n\n".join(blocks) + "\n")


if __name__ == "__main__":
    main()
