from film import *
def vive():
    a = 100
    while True:
        a += random.randint(15, 60); open("/tmp/fs/proc/stat", "w").write(f"cpu {a} 0 {a//2} {a*2+800} 50 0 0 0 0 0\n"); h = "/tmp/fs/sys/class/hwmon/hwmon"
        open(h + "1/temp1_input", "w").write(str(random.randint(60, 65) * 1000)); open(h + "2/fan1_input", "w").write(str(random.randint(28, 31) * 100)); open(h + "2/fan2_input", "w").write(str(random.randint(30, 33) * 100)); time.sleep(8)
threading.Thread(target=vive, daemon=True).start()
cierra("onda-archivos","onda-centro"); raton(800, 640, .1); graba("centro"); espera(.3); abre("onda-centro", luego=4); clic(290, 204, luego=1.2); lleva(717, 376, 717, 322, .7, luego=1.6)
clic(290, 243, luego=1.3); clic(1000, 279, luego=1.3); clic(1175, 279, luego=1.2); clic(290, 282, luego=1); clic(1205, 384, luego=1); clic(1112, 543, luego=2.6); corta()
