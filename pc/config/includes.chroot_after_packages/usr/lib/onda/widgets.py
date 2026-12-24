#!/usr/bin/python3
"""Los widgets del escritorio, desde Ajustes.
widgets.py lista | pon QUE TAMAÑO | quita ID
QUE: musica pendientes interruptores clima calendario fotos tiempo bateria notas equipo. TAMAÑO: chico mediano grande"""
import json, os, sys
from urllib.parse import unquote
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from modos import VISTO, plasma
QUE = ("musica", "pendientes", "interruptores", "clima", "calendario", "fotos", "tiempo", "bateria", "notas")
MIDE = {"chico": (200, 190), "mediano": (400, 220), "grande": (400, 400)}


def lista():
    r = plasma("var d = " + VISTO + "; print(encodeURIComponent(JSON.stringify(d.widgets().filter(function(w) { return w.type === 'org.onda.widget' || w.type === 'org.onda.equipo' }).map(function(w) { w.currentConfigGroup = ['General']; return { id: w.id, que: w.type === 'org.onda.equipo' ? 'equipo' : String(w.readConfig('que', 'musica')) } }))))")
    return json.loads(unquote(r.strip() or "[]"))


def pon(que, tam):
    an, al = (250, 344) if que == "equipo" else MIDE[tam]; tipo = "org.onda.equipo" if que == "equipo" else "org.onda.widget"
    # Busca el primer hueco libre, de arriba abajo y de izquierda a derecha. Los iconos del escritorio van a la derecha.
    r = plasma("var d = " + VISTO + f"; var S = screenGeometry(d.screen), an = {an}, al = {al}, o = d.widgets().map(function(w) {{ var g = w.geometry; return [g.x, g.y, g.x + g.width, g.y + g.height] }}), q = null; "
               "for (var x = 36; !q && x + an <= S.width - 130; x += 18) for (var y = 78; !q && y + al <= S.height - 96; y += 18) if (!o.some(function(r) { return x < r[2] + 16 && x + an + 16 > r[0] && y < r[3] + 16 && y + al + 16 > r[1] })) q = [x, y]; "
               f"if (!q) print('lleno'); else {{ var w = d.addWidget('{tipo}', q[0], q[1], an, al); w.currentConfigGroup = ['General']; w.writeConfig('que', '{que}'); w.reloadConfig(); print(w.id) }}").strip()
    return {"lleno": True} if "lleno" in r else {"id": int(r or 0)}


def quita(i): plasma("var d = " + VISTO + f"; d.widgets().forEach(function(w) {{ if (w.id === {int(i)}) w.remove() }})"); return {"bien": True}


def main(a):
    if a == ["lista"]: r = lista()
    elif len(a) == 3 and a[0] == "pon" and a[1] in QUE + ("equipo",) and a[2] in MIDE: r = pon(a[1], a[2])
    elif len(a) == 2 and a[0] == "quita" and a[1].isdigit(): r = quita(a[1])
    else: print(__doc__); return 2
    print(json.dumps(r)); return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
