from arma import *
W2="/home/claude/prueva/pc/config/includes.chroot_after_packages/usr/share/wallpapers/Onda-Videos/"
def tapa(n,video,l1,l2,D,logo=True):
    i=Image.new("RGBA",(W,H),(10,4,20,96)); d=ImageDraw.Draw(i)
    if logo: g=Image.open("logo.png").convert("RGBA").resize((210,210),Image.LANCZOS); i.alpha_composite(g,(W//2-105,250))
    d.text((W/2,570),l1,font=fu(112,700),fill=(255,250,246,255),anchor="mm")
    for k,x in enumerate(l2): d.text((W/2,680+k*52),x,font=fu(36,450),fill=(255,240,234,240),anchor="mm")
    i.save(f"t-{n}.png"); im="" if n=="fin" else ",fade=in:0:12"
    P.run(["ffmpeg","-v","error","-y","-stream_loop","-1","-i",W2+video,"-framerate","30","-i",f"t-{n}.png","-filter_complex",f"[0:v]fps=30,trim=duration={D},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[b];[1:v]loop=-1:1,trim=duration={D},setpts=N/30/TB,format=rgba,fade=in:6:18:alpha=1[t];[b][t]overlay=0:0{im},fade=out:st={D-0.5}:d=0.5,format=yuv420p[o]","-map","[o]","-t",str(D),*ENC,f"s-{n}.mp4"],check=True)
tapa("inicio","aurora.mp4","Onda 0.12",["Un sistema operativo creado por Tomás Torres","Grabado del sistema funcionando, no son dibujos"],4.5)
tapa("fin","atardecer.mp4","Onda 0.12",["Hecho por Tomás Torres, sobre Debian 13 y KDE Plasma"],4.5)
