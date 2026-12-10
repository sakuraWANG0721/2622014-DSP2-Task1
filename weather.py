"""気象庁のJSONを使った天気予報アプリ。"""

import json
import os
from pathlib import Path

import flet as ft
import httpx

BASE = "https://www.jma.go.jp/bosai/"
HERE = Path(__file__).resolve().parent
WEATHER_CODES = json.loads((HERE / "src/assets/weather_codes.json").read_text())


def forecast_rows(data):
    """日付と地域コードを使い、短期予報と週間予報をまとめる。"""
    rows = {}
    for report in reversed(data):
        for series in report.get("timeSeries", []):
            for area in series.get("areas", []):
                if "weatherCodes" not in area:
                    continue
                for i, date in enumerate(series["timeDefines"]):
                    code = area["weatherCodes"][i]
                    info = WEATHER_CODES.get(code, ["200.svg", "", "", code])
                    text = area.get("weathers", [])
                    rows[(area["area"]["code"], date[:10])] = {
                        "area": area["area"]["name"], "date": date[:10],
                        "weather": text[i] if i < len(text) else info[3],
                        "icon": info[0],
                    }
    return list(rows.values())


async def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    page.window.width = 1100
    page.window.height = 800
    regions = ft.Column(scroll=ft.ScrollMode.AUTO, height=570)
    forecast = ft.Column()
    heading = ft.Text("地域を選択してください", size=22, weight=ft.FontWeight.BOLD)
    status = ft.Text()
    progress = ft.ProgressRing(visible=False, width=22, height=22)
    selected = None
    request_number = 0

    async def load_weather(code, name):
        nonlocal selected, request_number
        selected = (code, name)
        request_number += 1
        current = request_number
        heading.value = name
        status.value = "読み込み中…"
        progress.visible = True
        forecast.controls.clear()
        page.update()
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                response = await client.get(BASE + f"forecast/data/forecast/{code}.json")
                response.raise_for_status()
                data = response.json()
            if current != request_number:
                return
            rows = forecast_rows(data)
            if not rows:
                raise ValueError("予報がありません")
            for area_name in dict.fromkeys(row["area"] for row in rows):
                cards = []
                for row in sorted(rows, key=lambda row: row["date"]):
                    if row["area"] == area_name:
                        cards.append(ft.Container(
                            width=155, padding=14, bgcolor=ft.Colors.WHITE,
                            border_radius=10,
                            content=ft.Column([
                                ft.Text(row["date"], weight=ft.FontWeight.BOLD),
                                ft.Image(src="weather/" + row["icon"], width=65, height=50),
                                ft.Text(row["weather"], size=13),
                            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        ))
                forecast.controls.extend([
                    ft.Text(area_name, size=18, weight=ft.FontWeight.BOLD),
                    ft.Row(cards, wrap=True, spacing=10, run_spacing=10),
                ])
            status.value = "発表：" + data[0]["reportDatetime"].replace("T", " ")[:16]
        except (httpx.HTTPError, ValueError, KeyError, IndexError):
            if current == request_number:
                status.value = "天気情報を取得できませんでした。通信を確認して更新してください。"
        finally:
            if current == request_number:
                progress.visible = False
                page.update()

    async def select_region(e):
        await load_weather(*e.control.data)

    async def reload_weather(e):
        if selected:
            await load_weather(*selected)
        else:
            await load_regions()

    async def load_regions():
        status.value = "地域一覧を読み込み中…"
        page.update()
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                response = await client.get(BASE + "common/const/area.json")
                response.raise_for_status()
                areas = response.json()
            regions.controls.clear()
            for center_code, center in areas["centers"].items():
                items = []
                for code, office in areas["offices"].items():
                    if office["parent"] == center_code:
                        items.append(ft.ListTile(
                            title=ft.Text(office["name"]), subtitle=ft.Text(code),
                            data=(code, office["name"]), on_click=select_region,
                        ))
                regions.controls.append(ft.ExpansionTile(
                    title=ft.Text(center["name"]), controls=items,
                    initially_expanded=center["name"] == "関東甲信地方",
                ))
            await load_weather("130000", "東京都")
        except (httpx.HTTPError, ValueError, KeyError):
            status.value = "地域一覧を取得できませんでした。更新ボタンで再試行してください。"
            page.update()

    page.add(
        ft.Row([
            ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.ORANGE),
            ft.Text("天気予報", size=28, weight=ft.FontWeight.BOLD),
            progress, ft.ElevatedButton("更新", on_click=reload_weather),
        ]),
        ft.Text("気象庁のデータを使用。左の一覧から地域を選択します。"),
        status,
        ft.ResponsiveRow([
            ft.Container(regions, col={"xs": 12, "md": 3},
                         padding=8, bgcolor=ft.Colors.BLUE_GREY_50, border_radius=8),
            ft.Container(ft.Column([heading, forecast]),
                         col={"xs": 12, "md": 9}, padding=12,
                         bgcolor=ft.Colors.BLUE_50, border_radius=8),
        ]),
    )
    await load_regions()


if __name__ == "__main__":
    options = {"assets_dir": str(HERE / "src/assets")}
    if os.getenv("FLET_WEB") == "1":
        options.update(view=ft.AppView.WEB_BROWSER, port=int(os.getenv("PORT", "8551")))
    ft.app(target=main, **options)
