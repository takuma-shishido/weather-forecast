import json
from urllib.request import Request, urlopen

import flet as ft

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
IMAGE_URL = "https://www.jma.go.jp/bosai/forecast/img/{}.svg"

LABELS = {
    "100": "晴れ", "101": "晴れ時々曇り", "102": "晴れ一時雨",
    "103": "晴れ時々雨", "104": "晴れ一時雪", "105": "晴れ時々雪",
    "200": "曇り", "201": "曇り時々晴れ", "202": "曇り一時雨",
    "203": "曇り時々雨", "204": "曇り一時雪", "205": "曇り時々雪",
    "300": "雨", "301": "雨時々晴れ", "302": "雨時々止む",
    "303": "雨時々雪", "400": "雪", "401": "雪時々晴れ",
    "402": "雪時々止む", "403": "雪時々雨",
}

def fetch_json(url):
    request = Request(url, headers={"User-Agent": "WeatherForecastApp/1.0"})
    with urlopen(request, timeout=15) as response:
        return json.load(response)

def at(values, index, fallback="—"):
    if index < len(values) and values[index] not in ("", None):
        return str(values[index])
    return fallback

def weather_card(date, code, pop):
    symbol = {"1": "☀", "2": "☁", "3": "☂", "4": "❄"}.get(code[:1], "—")
    label = LABELS.get(code, f"天気コード {code}")
    rain = f"{pop}%" if pop != "—" else "—"
    return ft.Container(
        width=150, padding=14, border_radius=12, bgcolor="#FFFFFF",
        content=ft.Column([
            ft.Text(date[:10], size=14, weight=ft.FontWeight.BOLD),
            ft.Text(symbol, size=32),
            ft.Text(label, size=14),
            ft.Text(f"降水確率 {rain}", color="#315F78", size=13),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    )

def temp_card(date, low, high):
    low = f"{low}℃" if low != "—" else "—"
    high = f"{high}℃" if high != "—" else "—"
    return ft.Container(
        width=150, padding=12, border_radius=12, bgcolor="#FFFFFF",
        content=ft.Column([
            ft.Text(date[:10], weight=ft.FontWeight.BOLD),
            ft.Text(f"最低 {low}", color="#315F78"),
            ft.Text(f"最高 {high}", color="#B44F42"),
        ]),
    )


def main(page: ft.Page):
    page.title = "週間天気予報"
    page.bgcolor = "#EDF4FA"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 24
    status = ft.Text("地域を選んでください", color="#315F78")
    results = ft.Column(spacing=16)
    region = ft.Dropdown(label="地域", width=300)

    def show_forecast(e):
        if not region.value:
            return
        status.value = "予報を取得しています..."
        results.controls.clear()
        page.update()
        try:
            data = fetch_json(FORECAST_URL.format(region.value))
            weekly = data[1]["timeSeries"]
            weather = weekly[0]
            dates = weather["timeDefines"]
            for area in weather["areas"]:
                results.controls.append(ft.Text(area["area"]["name"], size=20, weight=ft.FontWeight.BOLD))
                cards = [
                    weather_card(date, at(area.get("weatherCodes", []), i), at(area.get("pops", []), i))
                    for i, date in enumerate(dates[:7])
                ]
                results.controls.append(ft.Row(cards, scroll=ft.ScrollMode.AUTO))
            if len(weekly) > 1:
                temps = weekly[1]
                results.controls.append(ft.Text("気温予報", size=20, weight=ft.FontWeight.BOLD))
                for area in temps["areas"]:
                    results.controls.append(ft.Text(area["area"]["name"], weight=ft.FontWeight.BOLD))
                    cards = [
                        temp_card(date, at(area.get("tempsMin", []), i), at(area.get("tempsMax", []), i))
                        for i, date in enumerate(temps["timeDefines"][:7])
                    ]
                    results.controls.append(ft.Row(cards, scroll=ft.ScrollMode.AUTO))
            status.value = "発表: " + data[1].get("reportDatetime", "")[:16].replace("T", " ")
        except Exception as error:
            status.value = f"予報を取得できませんでした: {error}"
        page.update()

    def load_regions(e):
        try:
            offices = fetch_json(AREA_URL)["offices"]
            region.options = [ft.dropdown.Option(key=code, text=info["name"]) for code, info in offices.items()]
            region.value = "130000" if "130000" in offices else next(iter(offices))
            show_forecast(None)
        except Exception as error:
            status.value = f"地域一覧を取得できませんでした: {error}"
            page.update()

    region.on_change = show_forecast
    page.add(
        ft.Text("週間天気予報", size=30, weight=ft.FontWeight.BOLD, color="#16445E"),
        ft.Text("気象庁の予報データ", color="#315F78"),
        ft.Row([region, ft.TextButton("地域一覧を再取得", on_click=load_regions)]),
        status,
        results,
    )
    load_regions(None)


if __name__ == "__main__":
    ft.app(target=main)

