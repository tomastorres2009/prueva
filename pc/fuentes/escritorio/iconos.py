#!/usr/bin/env python3
"""Genera los iconos «Onda» (losetas de vidrio con dibujo blanco) y el Glifo.qml que usan las piezas del escritorio.

Uso: iconos.py RAIZ_INCLUDES
"""
import json, os, sys
R = sys.argv[1]
G = {
 'flecha':'<path d="M5 19L19 5M9 5h10v10"/>','marcador':'<path d="M14 4l6 6-8 8H6v-6zM4 21.500h16"/>','tapar':'<path d="M4 4h16v16H4z"/><path d="M4 4h8v8H4zM12 12h8v8h-8z" fill="#fff"/>',
 'letra':'<path d="M5 7V4.500h14V7M12 4.500V20M9 20h6"/>','traduce':'<path d="M3.500 6h9M8 4v2M10.500 6c-.8 4-3 6.500-6.500 8M5.500 9c1.300 2.500 3 4 5.500 5M12.500 20l4-10 4 10M14 17h5"/>','larga':'<path d="M7 3h10v18H7zM12 7.500v8.500M9.300 13.300L12 16l2.700-2.700"/>',
 'graba':'<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="4" fill="#fff"/>','numero':'<circle cx="12" cy="12" r="8.500"/><path d="M10.300 9.300l2.200-1.300v8"/>','lazo':'<path d="M12 4.500c5 0 8.500 2.200 8.500 5s-3.500 5-8.500 5-8.500-2.200-8.500-5 3.500-5 8.500-5zM7.500 14c-1.200 2 .4 3.500 1 5.500"/>',
 'tilde':'<path d="M5 12.500l4.500 4.500L19 7"/>','marco':'<path d="M4 8.500V4h4.500M15.500 4H20v4.500M20 15.500V20h-4.500M8.500 20H4v-4.500"/>','aro':'<circle cx="12" cy="12" r="8.500"/>','cuadro':'<path d="M4 5h16v14H4z"/>',
 'circulo':'<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="3.500" fill="#fff"/>',
 'chat':'<path d="M4 5h16v11H11l-5 4v-4H4z"/><path d="M8 10.5h1.5l1-2 2 4 1-2H16"/>',
 'tienda':'<path d="M5 8h14l1 12H4zM8.5 11V7a3.500 3.500 0 0 1 7 0v4"/>','carpeta':'<path d="M3 6h6l2 2.500h10V19H3z"/>',
 'juego':'<path d="M7 8h10a4 4 0 0 1 4 4l.5 4.500a2.300 2.300 0 0 1-4 1.500L15.500 16h-7l-2 2a2.300 2.300 0 0 1-4-1.500L3 12a4 4 0 0 1 4-4zM8 10.500v3M6.500 12h3M15.500 11h.01M17.500 13h.01"/>',
 'nota':'<path d="M5 3h10l4 4v14H5zM9 10h6M9 14h6"/>','term':'<path d="M4 6l6 6-6 6M12 18h8"/>',
 'ajustes':'<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.200"/><circle cx="9" cy="17" r="2.200"/>',
 'pincel':'<path d="M20 4L10 14M7 14c-3 0-2 5-5 5 3 2 8 1 8-2a3 3 0 0 0-3-3z"/>',
 'musica':'<path d="M9 18V5l11-2v13"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="17.500" cy="16" r="2.500"/>',
 'libro':'<path d="M12 6c-3-2-6-2-9-1v13c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v13"/>',
 'lupa':'<circle cx="11" cy="11" r="6.500"/><path d="M16 16l5 5"/>',
 'wifi':'<path d="M2.500 9c6-5 13-5 19 0M6 13c4-3 8-3 12 0M9.500 16.500c2-1 3-1 5 0M12 20h.01"/>',
 'cable':'<path d="M9 3h6v5H9zM12 8v4M4 16v-4h16v4M2 16h5v5H2zM17 16h5v5h-5z"/>',
 'sinred':'<path d="M20.200 10.800A8.500 8.500 0 1 0 11 20.400M3.500 11.800h9.500M12 3.500c-4.300 4.200-4.600 12-1.500 16.300M12 3.500c2 2 3.200 4.500 3.400 7.200"/><circle cx="17.500" cy="17.500" r="4.200"/><path d="M14.700 20.300l5.600-5.600"/>',
 'wifi1':'<path d="M2.500 9c6-5 13-5 19 0M6 13c4-3 8-3 12 0M9.500 16.500c2-1 3-1 5 0" stroke-opacity=".32"/><path d="M12 20h.01"/>','wifi2':'<path d="M2.500 9c6-5 13-5 19 0M6 13c4-3 8-3 12 0" stroke-opacity=".32"/><path d="M9.500 16.500c2-1 3-1 5 0M12 20h.01"/>','wifi3':'<path d="M2.500 9c6-5 13-5 19 0" stroke-opacity=".32"/><path d="M6 13c4-3 8-3 12 0M9.500 16.500c2-1 3-1 5 0M12 20h.01"/>',
 'wifino':'<path d="M2.500 9c6-5 13-5 19 0M6 13c3-2.200 6-2.800 9-1.800M9.500 16.500c1-.5 1.800-.8 2.600-.8M12 20h.01M19 13v4.500M19 21h.01"/>','cableno':'<path d="M4 5h12v9H4zM10 14v4M6 18h8M20 10v6M20 20h.01"/>',
 'bt':'<path d="M7 7l10 10-5 4V3l5 4L7 17"/>','campana':'<path d="M6 17V11a6 6 0 0 1 12 0v6l2 1H4zM10 21h4"/>',
 'mic':'<path d="M9 5a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0zM5 11c0 9 14 9 14 0M12 18v3"/>',
 'camara':'<path d="M4 7h4l2-3h4l2 3h4v12H4z"/><circle cx="12" cy="13" r="3.500"/>',
 'sol':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.500 1.500M17.500 17.500L19 19M5 19l1.500-1.500M17.500 6.500L19 5"/>',
 'luz':'<path d="M9 21h6M9 18h6c0-4 3-4 3-9A6 6 0 0 0 6 9c0 5 3 5 3 9z"/>',
 'reinicia':'<path d="M19.500 12a7.500 7.500 0 1 1-2.500-5.600M17.500 3v4h-4"/>','salir':'<path d="M10 4H5v16h5M14.500 8l4 4-4 4M18 12H9.500"/>',
 'candado':'<path d="M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3"/>','rayo':'<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>',
 'sonido':'<path d="M4 9v6h4l5 4V5L8 9zM16 9c1.500 2 1.500 4 0 6M18.500 6.500c3 4 3 7 0 11"/>','mudo':'<path d="M4 9v6h4l5 4V5L8 9zM16.500 9.500l5 5M21.500 9.500l-5 5"/>',
 'apagar':'<path d="M12 3v9M7 6a8 8 0 1 0 10 0"/>','puntos':'<path d="M6 6h.01M12 6h.01M18 6h.01M6 12h.01M12 12h.01M18 12h.01M6 18h.01M12 18h.01M18 18h.01" stroke-width="4"/>',
 'monitor':'<path d="M3 12h4l3-7 4 14 3-7h4"/>','calc':'<path d="M6 3h12v18H6zM9 7h6M9 12h.01M12 12h.01M15 12h.01M9 16h.01M12 16h.01M15 16h.01"/>',
 'foto':'<path d="M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 5M16 9h.01"/>','caja':'<path d="M4 8h16v12H4zM3 4h18v4H3zM10 12h4"/>',
 'papelera':'<path d="M5 7h14M9 7V4h6v3M7 7l1 14h8l1-14M10.500 11v6M13.500 11v6"/>','equipo':'<path d="M4 5h16v11H4zM2 20h20"/>',
 'atras':'<path d="M15 5l-7 7 7 7"/>','adelante':'<path d="M9 5l7 7-7 7"/>','x':'<path d="M6 6l12 12M18 6L6 18"/>',
 'filtro':'<path d="M4 5h16l-6.200 7.500V19l-3.600 1.500v-8z"/>','ordenar':'<path d="M8 4v15M4.500 15.500L8 19l3.500-3.500M16 20V5M12.500 8.500L16 5l3.500 3.500"/>','cara':'<circle cx="12" cy="12" r="8.500"/><path d="M8.500 14c1.500 2.400 5.500 2.400 7 0M9 9.500v.400M15 9.500v.400"/>','pausa':'<path d="M8.500 5v14M15.500 5v14"/>','menos':'<path d="M5 12h14"/>','mini':'<path d="M5 18h14"/>','maxi':'<path d="M6 6h12v12H6z"/>','mas':'<path d="M12 5v14M5 12h14"/>','si':'<path d="M5 12.500l4.500 4.500L19 7"/>',
 'gota':'<path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z"/>','isla':'<path d="M7 8h10a4 4 0 0 1 0 8H7a4 4 0 0 1 0-8zM8 12h4M16 12h.01"/>',
 'pantalla':'<path d="M3 4h18v12H3zM8 20h8M12 16v4"/>','vuelta':'<path d="M20 12a8 8 0 1 1-2.500-5.800M20 3v5h-5"/>',
 'apps':'<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>','persona':'<circle cx="12" cy="8" r="4"/><path d="M4 21c0-10 16-10 16 0"/>',
 'teclado':'<path d="M2 7h20v11H2zM6 11h.01M10 11h.01M14 11h.01M18 11h.01M7 15h10"/>','info':'<circle cx="12" cy="12" r="8.500"/><path d="M12 11v5M12 8h.01"/>',
 'acceso':'<circle cx="12" cy="4.500" r="1.500"/><path d="M4 8.500l5 1.500h6l5-1.500M9 10v5l-2 6M15 10v5l2 6M9 15h6"/>',
 'pila':'<path d="M3 8h15v8H3zM21 11v2M6 11v2M9 11v2M12 11v2"/>','avion':'<path d="M12 3c1 0 1.500 1.200 1.500 2.500V10l7.500 4.500v2l-7.500-2.300V18l2.500 2v1.500L12 20.500l-4 1V20l2.500-2v-3.800L3 16.500v-2L10.500 10V5.500C10.500 4.200 11 3 12 3z"/>',
 'luna':'<path d="M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z"/>','escudo':'<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/><path d="M8.500 12l2.500 2.500 4.500-5"/>','alerta':'<path d="M12 4l9.500 16h-19zM12 10v4M12 17h.01"/>','virus':'<circle cx="12" cy="12" r="5"/><path d="M12 7V3M12 21v-4M7 12H3M21 12h-4M8.500 8.500L6 6M18 18l-2.500-2.500M15.500 8.500L18 6M6 18l2.500-2.500"/>',
 'barra':'<path d="M3 5h18v14H3zM7 15.500h10"/>','piezas':'<path d="M4 4h7v9H4zM14 4h6v5h-6zM14 12h6v8h-6zM4 16h7v4H4z"/>','mueve':'<path d="M3 18C9 18 8 6 14 6h7M3 6h5M16 18h5"/>','paleta':'<path d="M12 3.500a8.500 8.500 0 1 0 0 17c1.800 0 2-1.200 1.400-2.300-.8-1.500.2-2.700 1.800-2.700h2.300c1.800 0 3-1.300 3-3.200 0-5-3.800-8.800-8.500-8.800zM8 11h.01M11 7.500h.01M15.500 8.500h.01"/>','medidor':'<path d="M4 18a9 9 0 1 1 16 0M12 14l4-5"/>',
 'llave':'<path d="M14.500 6.500a4.500 4.500 0 0 1 5.700-2.400l-2.700 2.700 .4 2.300 2.300 .4 2.200-2.200a4.500 4.500 0 0 1-6.200 5.400L8.600 20.300a2.100 2.100 0 0 1-3-3L13.200 9.700a4.500 4.500 0 0 1 1.300-3.200z"/>','usb':'<path d="M12 21V4M9 7l3-4 3 4M12 17l-5-3v-3M12 14l5-3V8"/>','globo':'<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c5 5 5 12 0 17c-5-5-5-12 0-17"/>','estrella':'<path d="M12 3l2.700 6 6.300.700-4.700 4.300 1.300 6.500L12 17.200 6.400 20.500l1.300-6.500L3 9.700 9.300 9z"/>','fuego':'<path d="M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 2-6 2 0 3 1 3 3 1-2 1-5 1-8z"/>',
 'vent':'<circle cx="12" cy="12" r="2"/><path d="M12 10c-3-6 3-8 4-5s-2 4-4 5zM14 12c6-3 8 3 5 4s-4-2-5-4zM12 14c3 6-3 8-4 5s2-4 4-5zM10 12c-6 3-8-3-5-4s4 2 5 4z"/>','bocina':'<path d="M7 3h10v18H7z"/><circle cx="12" cy="14" r="3"/><path d="M12 7h.01"/>','casa':'<path d="M4 11l8-7 8 7v9H4zM10 20v-6h4v6"/>','reloj':'<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>','enviar':'<path d="M4 12l16-8-6 16-3-6z"/>',
 'impresora':'<path d="M7 9V4h10v5M7 17H4V9h16v8h-3"/><path d="M7 14h10v6H7z"/>','celular':'<rect x="7" y="3" width="10" height="18" rx="2.500"/><path d="M11 18h2"/>','raton':'<rect x="6.500" y="3" width="11" height="18" rx="5.500"/><path d="M12 6.500v3"/>','router':'<rect x="3.500" y="13.500" width="17" height="6.500" rx="2"/><path d="M7 16.800v.1M10.500 16.800v.1M12 10.500v3M9 8a4.200 4.200 0 0 1 6 0M6.500 5.200a7.800 7.800 0 0 1 11 0"/>','audifono':'<path d="M4.500 15v-3a7.500 7.500 0 0 1 15 0v3M4.500 14h3v6h-3zM16.500 14h3v6h-3z"/>',
 'solnube':'<circle cx="9" cy="9" r="3.500"/><path d="M9 2.500v1M2.500 9h1M4.400 4.400l.7.7M13.600 4.400l-.7.7M10 19h7.500a3.500 3.500 0 0 0 .3-7 5 5 0 0 0-9.500 1.200A3 3 0 0 0 10 19z"/>','fecha':'<path d="M4 6h16v14H4zM4 10.500h16M8 3.500V7M16 3.500V7M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01"/>','borra':'<path d="M8 5h13v14H8l-6-7zM12 9.500l5 5M17 9.500l-5 5"/>','alarma':'<circle cx="12" cy="13" r="7.500"/><path d="M12 9v4l2.500 2M4.500 3.500L2.500 6M19.500 3.500l2 2.500"/>','recoge':'<path d="M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M8.500 9h7M12 9v7"/>','pin':'<path d="M9 4h6l-1 6 3 3v2H7v-2l3-3zM12 15v6"/>','mano':'<path d="M8 12V6a1.500 1.500 0 0 1 3 0v5V4.500a1.500 1.500 0 0 1 3 0V11V6a1.500 1.500 0 0 1 3 0v8c0 4-2 7-6 7-3 0-4.500-1.500-6-4l-2-3.500c-.8-1.500 1-2.500 2-1.500z"/>',
 'hoja2':'<path d="M6 3h8l4 4v14H6zM14 3v4h4"/>','copiar':'<path d="M9 8h11v13H9zM5 16H4V3h11v2"/>','cortar':'<circle cx="6" cy="18" r="2.500"/><circle cx="18" cy="18" r="2.500"/><path d="M7.500 16L17 3M16.500 16L7 3"/>','pegar':'<path d="M7 5H5v16h14V5h-2M9 3h6v4H9zM9 12h6M9 16h4"/>','lapiz':'<path d="M4 20l1-5L16 4l4 4L9 19zM13.500 6.500l4 4"/>','compartir':'<path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2"/>','doble':'<path d="M3 4h18v16H3zM12 4v16"/>','lista':'<path d="M8 6h13M8 12h13M8 18h13M3.500 6h.01M3.500 12h.01M3.500 18h.01"/>','ojo':'<path d="M2 12c5-9 15-9 20 0-5 9-15 9-20 0z"/><circle cx="12" cy="12" r="3"/>','etiqueta':'<path d="M3 4h9l9 9-8 8-10-10zM7.500 8.500h.01"/>','disco':'<path d="M4 5h16v14H4zM4 13h16M16.500 16h.01"/>','video':'<path d="M3 6h12v12H3zM15 11l6-4v10l-6-4z"/>','arriba':'<path d="M12 20V4M6 10l6-6 6 6"/>','expulsar':'<path d="M12 4l7 9H5zM5 18h14"/>','codigo':'<path d="M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16"/>','abre':'<path d="M8 5l11 7-11 7z"/>','bajar':'<path d="M12 4v12M7 11l5 5 5-5M4 20h16"/>','subir':'<path d="M12 16V4M7 9l5-5 5 5M4 20h16"/>',
 'hoja':'<path d="M5 19c0-9 5-14 15-14 0 10-5 15-14 14M5 21c1-5 4-8 9-10"/>',
}
def mezcla(c, k):  # acerca el color al blanco
    v = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(x + (255 - x) * k) for x in v)
def loseta(g, c):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>'
      f'<linearGradient id="a" x1=".2" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="{mezcla(c,.36)}"/><stop offset=".65" stop-color="{c}"/><stop offset="1" stop-color="{mezcla(c,.1)}"/></linearGradient>'
      '<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset=".45" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient></defs>'
      '<rect x="3" y="3" width="58" height="58" rx="17" fill="url(#a)"/><rect x="3.700" y="3.700" width="56.600" height="56.600" rx="16.300" fill="none" stroke="url(#b)" stroke-width="1.400"/>'
      f'<g transform="translate(16.400 16.400) scale(1.300)" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{G[g]}</g></svg>')
T = {  # nombres con que cada programa pide su icono
 'chat #e2402c':'onda', 'tienda #1787a8':'onda-tienda plasmadiscover org.kde.discover system-software-install software-store',
 'carpeta #d08a16':'system-file-manager org.kde.dolphin onda-archivos', 'term #37323f':'utilities-terminal org.kde.konsole konsole',
 'ajustes #77738a':'preferences-system systemsettings org.kde.systemsettings', 'juego #8a2850':'applications-games lutris net.lutris.Lutris',
 'nota #a58320':'onda-notas', 'letra #2f73c4':'onda-textos kate org.kde.kate kwrite org.kde.kwrite accessories-text-editor', 'libro #8a6234':'okular org.kde.okular',
 'musica #c23a58':'elisa org.kde.elisa', 'monitor #2b8570':'utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd',
 'mic #d9432f':'onda-grabadora', 'solnube #2f86c4':'onda-clima', 'fecha #c23a58':'onda-calendario', 'alarma #d08a16':'onda-alarmas', 'calc #4a5fa8':'onda-calculadora accessories-calculator org.kde.kcalc kcalc', 'foto #3f77a6':'gwenview org.kde.gwenview',
 'caja #8f5a2a':'ark org.kde.ark', 'camara #50505e':'spectacle org.kde.spectacle', 'candado #7a5cc0':'onda-claves', 'hoja2 #c23a58':'onda-estudio', 'libro #5a4fc4':'onda-ia', 'celular #2f9a55':'onda-android', 'camara #3d4a63':'onda-camara', 'hoja #d9432f':'onda-pdf', 'video #7a55c0':'onda-video', 'abre #2b6fb8':'onda-reproductor', 'globo #1f8a66':'onda-traductor', 'pincel #ad3f78':'kolourpaint org.kde.kolourpaint',
 'llave #c9661a':'onda-herramientas', 'vent #1787a8':'onda-centro', 'pegar #6b45a8':'onda-portapapeles klipper', 'equipo #2370a0':'onda-revisar', 'escudo #1f8a66':'onda-defensa', 'estrella #7a4bb0':'onda-bienvenida', 'papelera #5b5068':'user-trash user-trash-full',
}
ESFERA = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><radialGradient id="a" cx=".36" cy=".26" r=".85"><stop offset="0" stop-color="#ffc9b4"/><stop offset=".28" stop-color="#ff7a5c"/><stop offset=".66" stop-color="#c8372a"/><stop offset="1" stop-color="#5a1f52"/></radialGradient>'
  '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f6fa8" stop-opacity="0"/><stop offset="1" stop-color="#8f6fa8" stop-opacity=".85"/></linearGradient></defs>'
  '<circle cx="32" cy="32" r="28" fill="url(#a)"/><path d="M4.300 36C13 19 22 20 32 32s19 13 27.700-4A28 28 0 0 1 4.300 36z" fill="url(#b)"/>'
  '<path d="M4.600 33C14 18 22 20 31 30s20 12 28.300-5" fill="none" stroke="#ffd9cc" stroke-opacity=".7" stroke-width="1.6"/><path d="M4.600 36C13 19 22 20 32 32s19 13 27.500-4" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
  '<ellipse cx="24" cy="15" rx="12" ry="6" fill="#fff" fill-opacity=".28" transform="rotate(-24 24 15)"/><circle cx="32" cy="32" r="27.4" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.2"/></svg>')
D = f'{R}/usr/share/icons/Onda'; A = f'{D}/scalable/apps'; os.makedirs(A, exist_ok=True)
for k, ns in T.items():
    g, c = k.split()
    for n in ns.split():
        open(f'{A}/{n}.svg', 'w').write(loseta(g, c))
open(f'{A}/onda-esparki.svg', 'w').write(ESFERA)
# El aviso de microfono de la barra: KDE lo guarda y no lo repinta al pasar de oscuro a claro, asi que lleva un color que se lee en los dos.
for n in ('mic-on', 'mic-ready', 'audio-input-microphone-symbolic', 'microphone-sensitivity-high', 'microphone-sensitivity-medium', 'microphone-sensitivity-low'):
    open(f'{A}/{n}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#ea5a40" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{G["mic"]}</svg>')
open(f'{D}/index.theme', 'w').write('[Icon Theme]\nName=Onda\nComment=Losetas de vidrio de Onda\nInherits=Papirus-Dark,breeze-dark,hicolor\nExample=onda\nDirectories=scalable/apps\n\n[scalable/apps]\nSize=64\nMinSize=16\nMaxSize=512\nContext=Applications\nType=Scalable\n')
# el icono suelto tambien queda en hicolor (instalador, arranque)
qml = ('// Generado por iconos.py: dibujos de linea de Onda.\nimport QtQuick\nImage {\n    property string nombre\n    property real tam: 20\n    property color tinta: "#ffffff"\n    property real grosor: 1.9\n'
  '    readonly property var dibujos: (' + json.dumps(G) + ')\n    width: tam; height: tam; sourceSize: Qt.size(Math.ceil(tam * 2), Math.ceil(tam * 2)); smooth: true\n'
  '    source: "data:image/svg+xml;utf8," + encodeURIComponent(\'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="\' + tinta + \'" stroke-width="\' + grosor + \'" stroke-linecap="round" stroke-linejoin="round">\' + (dibujos[nombre] || "") + \'</svg>\')\n}\n')
for p in ('estado', 'hora', 'cajon', 'equipo'):
    u = f'{R}/usr/share/plasma/plasmoids/org.onda.{p}/contents/ui'; os.makedirs(u, exist_ok=True)
    open(f'{u}/Glifo.qml', 'w').write(qml)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../apps/Glifo.qml'), 'w').write(qml)
