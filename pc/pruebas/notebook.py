#!/usr/bin/python3
"""Pruebas de ventiladores y luces con un /sys de mentira. Uso (sin ser root): python3 pruebas/notebook.py"""
import json, os, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config/includes.chroot_after_packages/usr/lib/onda/notebook.py")
if not os.path.exists(M): M = "/usr/lib/onda/notebook.py"
S = tempfile.mkdtemp() if len(sys.argv) < 2 else sys.argv[1]; bien = mal = 0
def pon(r, v): os.makedirs(os.path.dirname(S + r), exist_ok=True); open(S + r, "w").write(str(v))
def lee(r): return open(S + r).read()
def va(*a):
    r = subprocess.run([sys.executable, "-B", M, "--sys", S, *a], capture_output=True, text=True); sys.stderr.write(r.stderr); return json.loads(r.stdout or "{}")
def ve(q, ok):
    global bien, mal; bien += bool(ok); mal += not ok
    if not ok: print("FALLA:", q)
H = "/sys/class/hwmon/hwmon"; D = "/sys/class/dmi/id/"
for r, v in {D + "product_name": "ASUS TUF Gaming A15 FA507NV_FA507NV", D + "sys_vendor": "ASUSTeK COMPUTER INC.", D + "chassis_type": 10, "/proc/cpuinfo": "model name\t: AMD Ryzen 7 7735HS with Radeon Graphics\n", "/proc/stat": "cpu 100 0 50 800 50 0 0 0 0 0\n", H + "1/name": "k10temp", H + "1/temp1_input": 62000, H + "2/name": "asus", H + "2/fan1_input": 2900, H + "2/fan1_label": "cpu_fan", H + "2/fan2_input": 3100, H + "2/fan2_label": "gpu_fan", H + "2/pwm1_enable": 2,
    H + "3/name": "asus_custom_fan_curve", H + "3/pwm1_enable": 2, H + "3/pwm2_enable": 2, "/sys/class/leds/asus::kbd_backlight/brightness": 2, "/sys/class/leds/asus::kbd_backlight/max_brightness": 3, "/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode": "",
    "/sys/class/power_supply/BAT1/type": "Battery", "/sys/class/power_supply/BAT1/capacity": 82, "/sys/class/power_supply/BAT1/charge_control_end_threshold": 80, "/sys/class/power_supply/BAT1/energy_full": 87000000, "/sys/class/power_supply/BAT1/energy_full_design": 90000000, "/sys/class/power_supply/BAT1/status": "Discharging",
    "/sys/bus/pci/devices/0000:01:00.0/vendor": "0x10de", "/sys/bus/pci/devices/0000:01:00.0/class": "0x030000", "/sys/bus/pci/devices/0000:01:00.0/power/runtime_status": "suspended"}.items(): pon(r, v)
for n in (1, 2):
    for i, (t, p) in enumerate(((30, 0), (45, 10), (55, 40), (62, 80), (70, 120), (78, 170), (86, 220), (95, 255)), 1): pon(f"{H}3/pwm{n}_auto_point{i}_temp", t); pon(f"{H}3/pwm{n}_auto_point{i}_pwm", p)
if len(sys.argv) > 1: sys.exit()
d = va("mira"); ve("modelo", d["modelo"] == "ASUS TUF Gaming A15 FA507NV"); ve("procesador", d["cpu"]["nombre"] == "Ryzen 7 7735HS" and d["cpu"]["temp"] == 62); ve("ventiladores", [x["rpm"] for x in d["fans"]] == [2900, 3100] and d["fans"][1]["cual"] == "gpu"); ve("curvas", d["curvas"]["cpu"]["puntos"][7] == [95, 100] and not d["curvas"]["cpu"]["mia"]); ve("no despierta la gráfica", d["gpu"].get("duerme")); ve("batería", d["bat"]["wh"] == 90 and d["bat"]["salud"] == 97 and d["bat"]["limite"] == 80); ve("luces", d["luz"]["modos"])
va("curva", "cpu", "30:0,45:0,55:20,62:30,70:45,78:60,86:80,95:100"); ve("curva puesta", lee(H + "3/pwm1_enable") == "1" and lee(H + "3/pwm1_auto_point5_pwm") == "115" and lee(H + "3/pwm2_enable") == "2")
va("curva", "gpu", "30:0,40:0,50:0,60:0,70:0,80:0,90:0,95:0"); ve("curva peligrosa se corrige", int(lee(H + "3/pwm2_auto_point6_pwm")) >= 150 and lee(H + "3/pwm2_auto_point8_pwm") == "255")
va("curva", "gpu", "90:50,40:10,30:0,60:0,70:0,80:0,90:0,95:0"); t = [int(lee(f"{H}3/pwm2_auto_point{i}_temp")) for i in range(1, 9)]; ve("siempre de menor a mayor", t == sorted(t))
ve("curva sin sentido", "error" in va("curva", "cpu", "1;rm -rf /") and "error" in va("curva", "../x", "30:0"))
va("luz", "3", "respira", "ff8040", "lento"); ve("luz", lee("/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode") == "0 1 255 128 64 0" and lee("/sys/class/leds/asus::kbd_backlight/brightness") == "3" and va("mira")["luz"]["tono"] == "ff8040"); ve("luz sin sentido", "error" in va("luz", "3", "fijo", "zzz", "lento"))
pon(H + "3/pwm1_enable", 2); pon("/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode", ""); subprocess.run([sys.executable, "-B", M, "--sys", S, "aplica"]); ve("al despertar vuelve todo", lee(H + "3/pwm1_enable") == "1" and "255 128 64" in lee("/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode"))
va("curva", "normal"); ve("volver a lo normal", lee(H + "3/pwm1_enable") == "2")
print(f"{bien} bien, {mal} mal"); sys.exit(bool(mal))
