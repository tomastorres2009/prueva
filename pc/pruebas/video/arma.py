import subprocess as P, sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/home/claude/prueva/pc/config/includes.chroot_after_packages/usr/share/fonts/truetype/onda/Onest.ttf"
def fu(t,w): f=ImageFont.truetype(F,t); f.set_variation_by_axes([w]); return f
W,H=1920,1080; SX,SY,SW,SH=160,34,1600,900
bg=Image.open("aur.png").convert("RGB").resize((W,H)).filter(ImageFilter.GaussianBlur(46)); bg=Image.blend(bg,Image.new("RGB",(W,H),(16,8,28)),.52)
so=Image.new("L",(W,H),0); ImageDraw.Draw(so).rounded_rectangle((SX-6,SY+8,SX+SW+6,SY+SH+22),34,fill=190); bg.paste((6,2,12),mask=so.filter(ImageFilter.GaussianBlur(22))); bg.save("bg.png")
m=Image.new("L",(SW*2,SH*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,SW*2-1,SH*2-1),44,fill=255); m.resize((SW,SH),Image.LANCZOS).save("mask.png")
E1=[("escritorio","Tu escritorio","El menú encuentra apps, archivos y la web",0,None),("isla","La isla","Tu música, avisos, temporizador y Esparki, arriba",0,None),("archivos","Archivos","Dos carpetas a la vez: arrastra, y si te equivocas, deshaz",0,None),("adentro","Mira sin abrir","Lo que hay dentro de un zip, y extraerlo de un toque",0,None),
 ("division","Pantalla dividida","Windows + flecha, elige qué va al lado y ajusta el tamaño",0,None),("repisa","La repisa","Deja archivos en la isla y sácalos en otra ventana",0,None),("centro","Centro de tu PC","Ventiladores con tu curva y sonido envolvente (notebook simulada)",0,17.2),("luces","Luces del teclado","Color, fuerza y efecto (notebook simulada)",0,None),
 ("musica","Música","Con letra, y en varias bocinas a la vez",0,None),("galeria","Galería","Tus fotos por mes, y editarlas ahí mismo",0,None),("widgets","Widgets","En el escritorio, y se pueden tocar",0,None),("modos","Modos","Un toque y tu PC pasa a Gaming",0,None),("esparki","Esparki","Se lo pides y lo hace, escrito o por voz",0,None),
 ("terminal","El comando onda","Todo también desde la terminal",0,None),("tareas","Tareas","Qué está abierto y cuánto gasta",0,None),("defensa","Defensa","Antivirus, permisos, cortafuegos y volver atrás",0,None)]
def cap(n,t,s):
    i=Image.new("RGBA",(W,140),(0,0,0,0)); d=ImageDraw.Draw(i); d.text((W/2,40),t,font=fu(46,650),fill=(255,250,246,255),anchor="mm"); d.text((W/2,94),s,font=fu(30,450),fill=(255,240,234,235),anchor="mm"); i.save(f"c-{n}.png")
ENC=["-r","30","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-video_track_timescale","15360"]
def dur(f): return float(P.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
def escena(n,src,t,s,ini,fin):
    cap(n,t,s); D=round(((fin or dur(src))-ini)*30)/30
    fc=f"[1:v]trim=start={ini}:duration={D},setpts=PTS-STARTPTS,scale={SW}:{SH},format=yuva420p[v];[2:v]format=gray,loop=-1:1[m];[v][m]alphamerge,fade=in:0:7:alpha=1,fade=out:st={D-.2}:d=0.2:alpha=1[s];[0:v]loop=-1:1,trim=duration={D},setpts=N/30/TB[b];[b][s]overlay={SX}:{SY}:shortest=0[x];[3:v]loop=-1:1,trim=duration={D},setpts=N/30/TB,format=rgba,fade=in:3:10:alpha=1,fade=out:st={D-.22}:d=0.22:alpha=1[c];[x][c]overlay=0:936,format=yuv420p[o]"
    P.run(["ffmpeg","-v","error","-y","-framerate","30","-i","bg.png","-i",src,"-framerate","30","-i","mask.png","-framerate","30","-i",f"c-{n}.png","-filter_complex",fc,"-map","[o]","-t",str(D),*ENC,f"s-{n}.tmp.mp4"],check=True); os.replace(f"s-{n}.tmp.mp4",f"s-{n}.mp4"); print(n,D,flush=True)
if __name__=="__main__":
    q=sys.argv[1:]
    for n,t,s,a,b in E1:
        if not q or n in q: escena(n,f"/srv/banco/r/tmp/v/{n}.mp4",t,s,a,b)
