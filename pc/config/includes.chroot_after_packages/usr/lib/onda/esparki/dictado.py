"""Dictado: lo que se habla va saliendo escrito donde esta el cursor, mientras se dice, como en el teclado de un celular.

Quien escribe es el escritorio (onda-dedos, dentro de KWin): sabe cual es la casilla sin buscarla. Mientras se habla el texto
va subrayado y se corrige solo; al hacer una pausa queda firme. Las apps que no reciben texto asi lo reciben pegado.
"""
import re, subprocess, time
from entiende import plano
from recado import Fallo, pide

SIGNOS = {"punto": ".", "coma": ",", "dos puntos": ":", "punto y coma": ";", "signo de pregunta": "?", "cierra pregunta": "?", "cierra signo de pregunta": "?", "signo de exclamacion": "!", "cierra exclamacion": "!", "puntos suspensivos": "…"}
RENGLON = r"(?:punto,? (?:y |i |e |ya |gl?i |li |il |en |el )?a ?parte|nuev[oa] (?:rengl[oó]n|l[ií]nea|p[aá]rrafo)|salto de l[ií]nea)"
DENTRO = [(rf"[\s,.]*\b{RENGLON}\b[\s,.]*", lambda m: ("." if "punto" in m[0].lower() else "") + "\n"),
          (r"[\s,.]*\bpunto y seguido\b[\s,.]*", ". "), (r"[\s,.]*\bpunto y coma\b[,.]*", ";"),
          (r"\babre (?:signo de )?pregunta\b[\s,.]*", "¿"), (r"[\s,.]*\bcierra (?:signo de )?pregunta\b[,.]*", "?"),
          (r"\babre (?:signo de )?(?:exclamaci[oó]n|admiraci[oó]n)\b[\s,.]*", "¡"), (r"[\s,.]*\bcierra (?:signo de )?(?:exclamaci[oó]n|admiraci[oó]n)\b[,.]*", "!"),
          (r"\babre comillas\b[\s,.]*", "«"), (r"[\s,.]*\bcierra comillas\b[,.]*", "»"), (r"\babre par[eé]ntesis\b[\s,.]*", "("), (r"[\s,.]*\bcierra par[eé]ntesis\b[,.]*", ")")]
PARA = r"(?:(?:oye )?esparki )?(?:para|deja|termina|basta|listo)(?: ya)? (?:de (?:escribir|dictar|escuchar)|(?:el )?dictado)|fin del dictado|termine de dictar"
BORRA = r"borra (?:eso|lo ultimo|esa frase|lo que dije)|eso no"


def acomoda(t):
    """Los signos dichos con palabras. «Coma» y «punto» sueltos solo valen si son toda la frase: «que coma bien» no lleva signo."""
    if plano(t) in SIGNOS: return SIGNOS[plano(t)]
    for a, b in DENTRO: t = re.sub(a, b, t, flags=re.I)
    return re.sub(r"(\n|^[¿¡«(]?|[.?!] [¿¡]?)([a-zñáéíóú])", lambda m: m[1] + m[2].upper(), t).strip(" ") if re.search(r"[\n¿¡«(]", t) else t


def dedos(met, *a):
    try: return pide("org.kde.KWin", "/org/onda/Dedos", "org.onda.Dedos", met, *a, espera=3)
    except Fallo: return "nada"


def _copia(t, tipo=None): subprocess.run(["wl-copy", *(["--type", tipo] if tipo else [])], input=t if isinstance(t, bytes) else t.encode(), timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def pegado(t):
    """Pasa por lo copiado y lo deja como estaba."""
    def pide_(*o): return subprocess.run(["wl-paste", *o], capture_output=True, timeout=3).stdout
    try:
        hay = pide_("--list-types").decode("utf-8", "replace").split(); tipo = next((x for x in ("image/png", "text/plain;charset=utf-8", "text/plain") if x in hay), None)
        antes = pide_("--no-newline", "--type", tipo) if tipo else b""
        _copia(t); time.sleep(0.06); r = dedos("Pega"); time.sleep(0.3)
        if r == "bien" and antes: _copia(antes, tipo)
        return r
    except (OSError, subprocess.TimeoutExpired): return "nada"


def corre(oido, trozos, corta, muestra, alerta):
    """Devuelve todo lo escrito. «muestra» recibe lo que se va oyendo; «alerta», lo que la persona tiene que saber."""
    hecho = []; pegar = [False]; fin = None

    def junta(t):
        antes = hecho[-1] if hecho else ""
        return t if not antes or antes.endswith(("\n", "¿", "¡", "«", "(")) or t[:1] in ".,;:?!…»)\n" else " " + t

    def va(t):
        muestra(t)
        if not pegar[0] and plano(t) not in SIGNOS and dedos("Escribe", junta(acomoda(t)), False) == "pega": pegar[0] = True

    while not corta():
        t = oido.una(trozos, pausa=0.7 if pegar[0] else 1.0, tope=20, espera=45, mientras=va)
        if t is None: break
        p = plano(t)
        if re.fullmatch(PARA, p): dedos("Escribe", "", True); break
        if re.fullmatch(BORRA, p):
            dedos("Escribe", "", True)
            if hecho: dedos("Borra", len(hecho.pop()))
            continue
        t = acomoda(t)
        if t[:1] in tuple(",;:?!…") and hecho and hecho[-1].endswith("."): dedos("Borra", 1); hecho[-1] = hecho[-1][:-1]      # el punto lo habia puesto el oido
        if t[:1] == "." and hecho and hecho[-1][-1:] in tuple(".?!…:\n"): t = t[1:]      # ya tenia su punto
        t = junta(t) if t.strip(" ") else ""
        r = dedos("Escribe", t, True)
        if not t: continue
        if r == "pega": pegar[0] = True; r = pegado(t)      # pegado, el renglon nuevo va dentro del texto
        if r == "clave": fin = ("Las contraseñas las escribes tú", ""); break
        hecho.append(t)
        if r != "bien": _copia("".join(hecho)); fin = ("Toca primero dónde escribir", "Lo que dijiste quedó copiado: pégalo con Ctrl + V"); break
    if fin: alerta("cuidado", *fin)
    return "".join(hecho)
