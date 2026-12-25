from arma import *
T="/tmp/p-todo/fotos-todo/fotos/todo-"; L=[("03-borrar-todo",1.1),("14-va-6",1.1),("19-termino",1.0),("31-enciende-0",.9),("34-enciende-3",.9),("37-entrada",1.2),("38-adentro",1.9)]
ps=[]
for i,(n,d) in enumerate(L):
    Image.open(T+n+".jpg").convert("RGB").resize((SW,SH),Image.LANCZOS).save(f"a{i}.png"); ps+=["-framerate","30","-i",f"a{i}.png"]
X=.25; fc=""; pre=""; t=0
for i,(n,d) in enumerate(L):
    fc+=f"[{i}:v]loop=-1:1,trim=duration={d+X},setpts=N/30/TB,format=yuv420p,settb=1/30[p{i}];"
pre="p0"
for i in range(1,len(L)): t+=L[i-1][1]; fc+=f"[{pre}][p{i}]xfade=transition=fade:duration={X}:offset={t:.3f}[w{i}];"; pre=f"w{i}"
D=round(t+L[-1][1],2)
P.run(["ffmpeg","-v","error","-y",*ps,"-filter_complex",fc+f"[{pre}]trim=duration={D},format=yuv420p[o]","-map","[o]","-r","30","-c:v","libx264","-crf","14","-preset","veryfast","arr.mp4"],check=True)
escena("arranque","arr.mp4","Se instala y arranca","Prueba real de la 0.12 en una máquina virtual",0,None)
