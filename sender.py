import flet as ft
import socket
import json
import time

class Config:
    def __init__(self):
        self.data = ft.SharedPreferences()

    async def set(self, **cfg):
        await self.data.set("RemotePad.config", json.dumps(cfg))

    async def get(self, key, basic):
        return json.loads(await self.data.get("RemotePad.config") or r"{}").get(key, basic)

class Window(ft.Page):
    def __call__(self):
        self.title = "RemotePad"

        self.window.width = 720
        self.window.height = 360

        self.connected = False

        self.theme_mode = ft.ThemeMode.DARK
        self.bgcolor = ft.Colors.GREY_900

        self.ip_input = ft.TextField(
            label="IP",
            value="",
            width=240,
            align=ft.Alignment.CENTER
        )
        self.port_input = ft.TextField(
            label="Port",
            value="",
            width=160,
            keyboard_type=ft.KeyboardType.NUMBER,
            align=ft.Alignment.CENTER
        )

        self.break_value = False
        self.gas_value = False

        self.gas_btn = ft.GestureDetector(
            on_pan_start=lambda: self.__setattr__("gas_value", True),
            on_pan_end=lambda: self.__setattr__("gas_value", False),
            content=ft.Container(ft.Text("GAS", size=16, weight=ft.FontWeight.BOLD), width=120, bgcolor=ft.Colors.WHITE_24, alignment=ft.Alignment.CENTER),
            height=self.window.height-50
        )

        self.break_btn = ft.GestureDetector(
            on_pan_start=lambda: self.__setattr__("break_value", True),
            on_pan_end=lambda: self.__setattr__("break_value", False),
            content=ft.Container(ft.Text("BREAK", size=16, weight=ft.FontWeight.BOLD), width=120, bgcolor=ft.Colors.WHITE_24, alignment=ft.Alignment.CENTER),
            height=self.window.height-50
        )

        self.status = ft.Text(align=ft.Alignment.CENTER)

        self.config = Config()

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(1)

        self.add(
                ft.Row([
                    self.break_btn,
                    ft.Column([ft.Text("RemotePad", size=24, weight=ft.FontWeight.BOLD, align=ft.Alignment.CENTER), self.ip_input, self.port_input, ft.FilledButton("Connect", align=ft.Alignment.CENTER, on_click=self.connect), self.status], expand=True),
                    self.gas_btn
                ])
                )

        if self.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS):
            self.services.append(
                        ft.Accelerometer(
                            on_reading=self.accel_upd,
                            interval=ft.Duration(milliseconds=40)
                        )
                    )
        else:
            self.status.value = f"No accelerometer"
            self.update()

        self.run_task(self.async_init)

    async def async_init(self):
        ip = await self.config.get("ip", "")
        self.ip_input.value = ip

        port = await self.config.get("port", "9999")
        self.port_input.value = port

        self.update()

    async def save(self):
        await self.config.set(ip=self.ip_input.value, port=self.port_input.value)

    def connect(self):
        self.run_task(self.save)
        self.connected = False
        if self.send({"ts": time.time(), "type": "connection"}):
            self.connected = True

    def accel_upd(self, e: ft.AccelerometerReadingEvent):
        if not self.connected:
            return
        
        self.send({
            "ts": time.time(), "type": "accel",
            "x": e.x, "y": e.y, "z": e.z,
            "btn_right": self.gas_value, "btn_left": self.break_value
            })

    def send(self, payload:dict):
        ip = self.ip_input.value.strip()
        try:
            port = int(self.port_input.value.strip())
        except ValueError:
            self.status.value = "Invalid port"
            self.update()
            return False

        try:
            data = json.dumps(payload).encode("utf-8")
            self.sock.sendto(data, (ip, port))
        except Exception as e:
            self.status.value = f"EXCEPTION: {e}"
            self.update()
            return False
        else:
            return True

    def on_close(self):
        self.sock.close()

def main(page):
    page.__class__ = Window
    page()

ft.run(main)
