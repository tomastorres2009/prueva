from film import *
P.Popen("onda-centro luces > /tmp/k.log 2>&1", shell=True, env=E); espera(3.5); clic(1193, 416, luego=1.5); corre("foto","/tmp/w1.png"); clic(1193, 409, luego=1.5); corre("foto","/tmp/w2.png"); print(open("/tmp/k.log").read(), open("/tmp/fs/etc/onda/notebook.json").read() if os.path.exists("/tmp/fs/etc/onda/notebook.json") else "sin guardar")
cierra("onda-centro")
