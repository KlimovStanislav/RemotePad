import socket
import json
import vgamepad

from collections import deque
import statistics

gamepad = vgamepad.VX360Gamepad()

def get_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

print(f"IP: {get_ip()}")
print("Port: 9999")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 9999))

def norm(v):
    s = max(-1.0, min(1.0, v/9.8))
    if abs(s)<0.05:
        return 0
    return s

buf = deque(maxlen=5)

while True:
    data, addr = sock.recvfrom(4096)
    try:
        payload = json.loads(data.decode("utf-8"))
    except json.JSONDecodeError:
        print("bad packet from", addr)
        continue

    if payload["type"] == "connection":
        print("Connected with phone")
        continue

    if payload["type"] == "accel":
        buf.append(payload["y"])
        y = statistics.median(buf)
        print(f"Y: {y*100:.1f}%", end="\r")
        gamepad.left_joystick_float(y, 0)
        gamepad.right_trigger_float(1 if payload["btn_right"] else 0)
        gamepad.left_trigger_float(1 if payload["btn_left"] else 0)
        gamepad.update()