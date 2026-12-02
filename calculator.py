"""Flet公式の電卓サンプルを参考にした科学計算電卓。"""

import math
import os

import flet as ft


class CalculatorApp(ft.Container):
    def __init__(self):
        super().__init__()
        self.result = ft.Text("0", size=30, color=ft.Colors.WHITE)
        self.reset()
        self.scientific = ft.Column(visible=False)
        for labels in [("sin", "cos", "tan"), ("log", "ln", "√"), ("x²", "10ˣ", "π")]:
            self.scientific.controls.append(self.make_row(labels, scientific=True))
        self.mode = ft.Switch(label="科学計算モード", on_change=self.change_mode)
        self.bgcolor = ft.Colors.BLACK87
        self.padding = 20
        self.border_radius = 16
        self.width = 400
        self.content = ft.Column([
            ft.Text("科学計算電卓", size=22, color=ft.Colors.WHITE),
            self.mode,
            ft.Row([self.result], alignment=ft.MainAxisAlignment.END, scroll=ft.ScrollMode.AUTO),
            self.scientific,
            self.make_row(("AC", "+/-", "%", "/")),
            self.make_row(("7", "8", "9", "*")),
            self.make_row(("4", "5", "6", "-")),
            self.make_row(("1", "2", "3", "+")),
            self.make_row(("0", ".", "=")),
            ft.Text("三角関数：度数法（DEG）", color=ft.Colors.WHITE70),
            ft.Text("数値を入力してから関数ボタンを押します。", color=ft.Colors.WHITE70),
        ])

    def make_row(self, labels, scientific=False):
        buttons = []
        for label in labels:
            color = ft.Colors.BLUE_GREY_700 if scientific else ft.Colors.GREY_800
            if label in ("+", "-", "*", "/", "="):
                color = ft.Colors.ORANGE_800
            buttons.append(ft.ElevatedButton(
                text=label, data=label, expand=1, height=45,
                bgcolor=color, color=ft.Colors.WHITE,
                on_click=self.button_clicked,
            ))
        return ft.Row(buttons)

    def reset(self):
        self.operand1 = 0.0
        self.operator = None
        self.new_operand = True
        self.waiting_operand = False

    def change_mode(self, e):
        self.scientific.visible = e.control.value
        self.update()

    def button_clicked(self, e):
        self.press(e.control.data)
        self.update()

    def format_number(self, number):
        if not math.isfinite(number):
            raise ValueError("計算できない値")
        return format(number, ".12g")

    def calculate(self, first, second, operator):
        if operator == "+":
            return first + second
        if operator == "-":
            return first - second
        if operator == "*":
            return first * second
        if operator == "/":
            return first / second
        return second

    def science(self, value, key):
        # 三角関数は、入力した角度を度からラジアンに変換する。
        if key in ("sin", "cos", "tan"):
            angle = value % 360
            if key == "tan" and math.isclose(angle % 180, 90, abs_tol=1e-10):
                raise ValueError("tanはこの角度では計算できない")
            radians = math.radians(angle)
            function = {"sin": math.sin, "cos": math.cos, "tan": math.tan}[key]
            answer = function(radians)
            return 0.0 if abs(answer) < 1e-14 else answer
        if key == "log":
            return math.log10(value)
        if key == "ln":
            return math.log(value)
        if key == "√":
            return math.sqrt(value)
        if key == "x²":
            return value ** 2
        if key == "10ˣ":
            return 10.0 ** value
        raise ValueError("不明な関数")

    def press(self, key):
        if key == "AC":
            self.result.value = "0"
            self.reset()
            return
        if self.result.value == "Error":
            self.result.value = "0"
            self.reset()
        try:
            if key in "0123456789.":
                self.waiting_operand = False
                if self.new_operand:
                    self.result.value = "0"
                    self.new_operand = False
                if key == ".":
                    if "." not in self.result.value:
                        self.result.value += "."
                elif self.result.value == "0":
                    self.result.value = key
                else:
                    self.result.value += key
            elif key == "π":
                self.result.value = self.format_number(math.pi)
                self.new_operand = True
                self.waiting_operand = False
            elif key in ("+", "-", "*", "/"):
                if self.operator is not None and not self.waiting_operand:
                    answer = self.calculate(self.operand1, float(self.result.value), self.operator)
                    self.result.value = self.format_number(answer)
                self.operand1 = float(self.result.value)
                self.operator = key
                self.new_operand = True
                self.waiting_operand = True
            elif key == "=":
                answer = self.calculate(self.operand1, float(self.result.value), self.operator)
                self.result.value = self.format_number(answer)
                self.reset()
            elif key == "+/-":
                # 入力中の小数点を残して、符号だけを変える。
                if self.result.value.startswith("-"):
                    self.result.value = self.result.value[1:]
                elif self.result.value != "0":
                    self.result.value = "-" + self.result.value
                self.waiting_operand = False
            elif key == "%":
                self.result.value = self.format_number(float(self.result.value) / 100)
                self.new_operand = True
                self.waiting_operand = False
            else:
                answer = self.science(float(self.result.value), key)
                self.result.value = self.format_number(answer)
                self.new_operand = True
                self.waiting_operand = False
        except (ValueError, ZeroDivisionError, OverflowError):
            self.result.value = "Error"
            self.reset()


def main(page: ft.Page):
    page.title = "科学計算電卓"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = 450
    page.window.height = 790
    page.scroll = ft.ScrollMode.AUTO
    page.add(CalculatorApp())


if __name__ == "__main__":
    if os.environ.get("CALCULATOR_WEB") == "1":
        ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8550)
    else:
        ft.app(target=main)
