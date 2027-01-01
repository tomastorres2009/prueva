import QtQuick
import QtQuick.Layouts
Ventana { id: app
    nombre: encargo ? encargo.titulo || (encargo.modo === "guardar" ? "Guardar como" : encargo.modo === "carpeta" ? "Elegir una carpeta" : encargo.varios ? "Elegir archivos" : "Elegir un archivo") : "Archivos"; alLado: "Archivos"; pestanas: true; prefijo: "A"; buscador: ""; hojaFija: "ACentro.qml"; cabeza: encargo ? titular : pestanas
    Component { id: pestanas; APestanas {} } Component { id: titular; Item { Letra { width: parent.width; anchors.verticalCenter: parent.verticalCenter; text: app.nombre; font.pixelSize: 21; font.weight: Font.DemiBold } } }
    // --- cuando otra app pide un archivo (onda-elegir): la misma ventana, con lo suyo abajo y una respuesta al cerrar
    // {modo: abrir|guardar|carpeta, varios, titulo, boton, carpeta, nombre, sufijo, filtros: [{dice, tipos: ["*.png"]}], filtro, padre}
    readonly property var encargo: paginaInicial[0] === "{" ? json(paginaInicial, null) : null; property int filtro: encargo && encargo.filtro || 0; property bool dicho: false; property string comoSeLlama: encargo && encargo.nombre || ""
    onFiltroChanged: vuelta++
    readonly property var moldes: { const f = encargo && encargo.filtros && encargo.filtros[filtro]; return f ? f.tipos.filter(t => t !== "*" && t !== "*.*").map(t => new RegExp("^" + t.replace(/[.+^${}()|\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\?/g, ".") + "$", "i")) : [] }
    function sirve(f) { return !encargo || f.d || encargo.modo !== "carpeta" && (!moldes.length || moldes.some(m => m.test(f.n))) }
    function contesta(l) { if (dicho) return; dicho = true; if (l.length) sis.pon("ondarc", "Elegir", encargo.recuerda || encargo.modo, encargo.modo === "carpeta" ? l[0] : madre(l[0])); sis.responde(JSON.stringify({ rutas: l, filtro: filtro })); close() }
    onClosing: if (encargo && !dicho) { dicho = true; sis.responde("{}") }
    function listoEncargo() { const m = encargo.modo, v = marcados
        if (m === "carpeta") return ruta[0] === "/" || v.length ? contesta([v.length && v[0].d ? v[0].r : ruta]) : avisa("Entra a una carpeta para elegirla")
        if (m === "abrir") { const a = v.filter(f => !f.d); return a.length ? contesta(a.map(f => f.r)) : v.length === 1 ? ve(v[0].r) : avisa("Toca primero un archivo") }
        let n = comoSeLlama.trim().replace(/\//g, "-"); if (!n || n === "." || n === "..") return avisa("Escribe un nombre"); if (ruta[0] !== "/") return avisa("Entra a una carpeta para guardar ahí")
        if (encargo.sufijo && n.toLowerCase().indexOf("." + encargo.sufijo.toLowerCase(), 1) < 0) n += "." + encargo.sufijo; const r = (ruta === "/" ? "" : ruta) + "/" + n
        if (sis.existe(r)) dialogo.pregunta("Ya hay un «" + n + "»", "Si sigues, queda el nuevo en lugar del que estaba", "Reemplazar", () => contesta([r])); else contesta([r]) }
    onMarcadosChanged: if (encargo && encargo.modo === "guardar" && marcados.length === 1 && !marcados[0].d) comoSeLlama = marcados[0].n
    readonly property var ventana: app; readonly property string py: "/usr/lib/onda/archivos.py"
    function motor(a, cb) { sis.ejecuta(["/usr/bin/python3", "-I", py].concat(a), t => { if (cb) cb(json(t.split("\n").pop(), {})) }) }
    function json(t, d) { try { return JSON.parse(t) } catch (e) { return d } }
    function url(r) { return r ? "file://" + r.split("/").map(encodeURIComponent).join("/") : "" }
    function base(r) { return r.slice(r.lastIndexOf("/") + 1) } function madre(r) { return r.slice(0, r.lastIndexOf("/")) || "/" }
    function mide(b) { return b >= 1e12 ? (b / 1e12).toLocaleString(Qt.locale(), "f", 1) + " TB" : b >= 1e10 ? Math.round(b / 1e9) + " GB" : b >= 1e9 ? (b / 1e9).toLocaleString(Qt.locale(), "f", 1) + " GB" : b >= 1e6 ? Math.round(b / 1e6) + " MB" : b >= 1000 ? Math.round(b / 1000) + " kB" : b + " B" }
    function fecha(s) { const d = new Date(s * 1000), h = new Date(), y = new Date(h.getFullYear(), h.getMonth(), h.getDate() - 1), l = Qt.locale("es_CO"), t = (d.getHours() % 12 || 12) + ":" + String(d.getMinutes()).padStart(2, "0") + (d.getHours() < 12 ? " a. m." : " p. m."); return d.toDateString() === h.toDateString() ? "Hoy, " + t : d.toDateString() === y.toDateString() ? "Ayer, " + t : d.toLocaleDateString(l, d.getFullYear() === h.getFullYear() ? "d 'de' MMMM" : "d MMM yyyy") }
    function cuantos(l) { return l.length === 1 ? "«" + (l[0].n || base(l[0])) + "»" : l.length + " elementos" }

    // --- lugares de la barra lateral
    readonly property string casa: sis.casa(); property var lug: ({ discos: [], carpetas: {}, favoritos: [], proyectos: "" }); property var nodos: ({})
    function lugares() { motor(["lugares"], r => { if (r.carpetas) lug = r }) }
    secciones: { const c = lug.carpetas, l = [["@inicio", "Inicio", "casa", "#e2402c"], ["@recientes", "Recientes", "reloj", "#7a55c0"], ["@favoritos", "Favoritos", "estrella", "#c98414"], ["DOCUMENTS", "Documentos", "nota", "#2f76d0"], ["DOWNLOAD", "Descargas", "bajar", "#1787a8"], ["PICTURES", "Imágenes", "foto", "#4c9a3a"], ["VIDEOS", "Videos", "video", "#7a55c0"], ["MUSIC", "Música", "musica", "#c23a58"]]
        const v = l.filter(x => x[0][0] === "@" || c[x[0]]).map(x => ({ id: x[0], dice: x[1], glifo: x[2], tono: x[3], ruta: x[0] === "@inicio" ? casa : x[0][0] === "@" ? x[0] : c[x[0]], sub: "", busca: "" }))
        if (lug.privada) v.push({ id: "privada", dice: "Privada", glifo: "candado", tono: "#7a5cc0", ruta: lug.privada, sub: "", busca: "" });
        (lug.nubes || []).forEach(n => v.push({ id: "nube:" + n, dice: base(n), glifo: "solnube", tono: "#2f86c4", ruta: n, sub: "", busca: "" }))
        if (lug.proyectos) v.push({ id: "proyectos", dice: "Proyectos", glifo: "codigo", tono: "#b54a86", ruta: lug.proyectos, sub: "", busca: "" })
        if (!encargo) v.push({ id: "celular", dice: "Mi celular", glifo: "celular", tono: "#37323f", sub: "", busca: "" }, { id: "@espacio", dice: "Qué ocupa espacio", glifo: "disco", tono: "#6d6a80", ruta: "@espacio", sub: "", busca: "" })
        lug.discos.forEach(d => v.push({ id: "disco:" + d.nodo, dice: d.nombre, glifo: d.usb ? "usb" : "disco", tono: d.windows ? "#2370a0" : "#6d6a80", ruta: d.ruta, nodo: d.nodo, expulsa: d.usb && d.ruta ? () => app.expulsa(d) : null, sub: "", busca: "" }))
        if (!encargo) v.push({ id: "@papelera", dice: "Papelera", glifo: "papelera", tono: "#c23a58", ruta: "@papelera", sub: "", busca: "" }); return v }
    pagina: { const r = ruta; let m = null; secciones.forEach(s => { if (s.ruta && (r === s.ruta || r.startsWith(s.ruta + "/")) && (!m || s.ruta.length > m.ruta.length)) m = s }); return m ? m.id : "" }
    function vaA(id, otra) { const s = secciones.find(x => x.id === id); if (!s) return; if (id === "celular") return sis.abre(["onda-compartir"]); const y = r => otra ? abrePestana(r) : ve(r); if (s.ruta) return y(s.ruta); motor(["monta", s.nodo], r => { if (r.error) avisa(r.error, true); else { lugares(); if (r.ruta) y(r.ruta) } }) }
    function expulsa(d) { if (tabs.some(t => t.l.some(p => rutaP(p).startsWith(d.ruta)))) tabs = tabs.map(t => Object.assign({}, t, { l: t.l.map(p => rutaP(p).startsWith(d.ruta) ? { h: [casa], i: 0 } : p) })); motor(["expulsa", d.nodo], r => { avisa(r.error || "Ya puedes sacar «" + d.nombre + "»", !!r.error); lugares() }) }
    acepta: id => { const s = secciones.find(x => x.id === id); return !!s && (id === "@papelera" || id === "@favoritos" || !!s.ruta && s.ruta[0] === "/") }
    function suelta(id, d) { const v = rutasDe(d); if (!v.length) return; d.accept(Qt.CopyAction); const s = secciones.find(x => x.id === id); if (id === "@papelera") bota(v); else if (id === "@favoritos") v.forEach(r => favorito(r, true)); else llega(d, s.ruta, v) }
    Timer { interval: 4000; running: app.active; repeat: true; onTriggered: app.lugares() }

    // --- pestanas: cada una con uno o dos paneles, y cada panel con su historia
    property var tabs: [{ l: [{ h: [casa], i: 0 }, { h: [casa], i: 0 }], doble: false, foco: 0 }]; property int cual: 0
    readonly property var tab: tabs[Math.min(cual, tabs.length - 1)]; readonly property int foco: tab.doble ? tab.foco : 0; readonly property string ruta: rutaP(tab.l[foco])
    function rutaP(p) { return p.h[p.i] }
    function cambia(d) { const v = tabs.slice(); v[cual] = Object.assign({}, tab, d); tabs = v }
    function ponP(lado, p) { const l = tab.l.slice(); l[lado] = p; cambia({ l: l, foco: lado }) }
    function ve(r, lado) { const n = lado === undefined ? foco : lado, p = tab.l[n]; if (rutaP(p) === r) return vuelta++; ponP(n, { h: p.h.slice(0, p.i + 1).concat([r]).slice(-60), i: Math.min(59, p.i + 1) }) }
    function pasa(k) { const p = tab.l[foco], i = p.i + k; if (i >= 0 && i < p.h.length) ponP(foco, { h: p.h, i: i }) }
    function arriba() { const r = ruta; if (r[0] === "@") return r.startsWith("@busca:") ? pasa(-1) : ve(casa); if (r !== "/") { elige = [r]; ve(madre(r)) } }
    function abrePestana(r) { tabs = tabs.concat([{ l: [{ h: [r], i: 0 }, { h: [casa], i: 0 }], doble: false, foco: 0 }]); cual = tabs.length - 1 }
    function cierraPestana(i) { if (tabs.length === 1) return close(); const n = i < cual ? cual - 1 : Math.min(cual, tabs.length - 2); tabs = tabs.filter((x, k) => k !== i); cual = n }
    function titulo(r) { const e = { "@inicio": "Inicio", "@recientes": "Recientes", "@favoritos": "Favoritos", "@papelera": "Papelera", "@espacio": "Qué ocupa espacio" }; if (e[r]) return e[r]; if (r.startsWith("@busca:")) return "Buscar «" + r.slice(7, r.indexOf("|")) + "»"; if (r === casa) return "Inicio"; if (r === "/") return "Este equipo"; const s = secciones.find(x => x.ruta === r); return s ? s.dice : base(r) }
    function busca(q) { q = q.trim(); const b = ruta.startsWith("@busca:") ? ruta.slice(ruta.indexOf("|") + 1) : ruta[0] === "/" ? ruta : casa; if (!q) { if (ruta.startsWith("@busca:")) ve(b) } else { const r = "@busca:" + q.replace(/\|/g, " ") + "|" + b; if (ruta.startsWith("@busca:")) { const p = tab.l[foco], h = p.h.slice(); h[p.i] = r; ponP(foco, { h: h, i: p.i }) } else ve(r) } }
    property int vuelta: 0; property var elige: []     // lo que queda marcado al llegar a una carpeta
    property string ver: String(sis.lee("ondarc", "Archivos", "ver", "cuadros")); property string orden: String(sis.lee("ondarc", "Archivos", "orden", "nombre")); property bool alreves: String(sis.lee("ondarc", "Archivos", "alreves", false)) === "true"; property bool ocultos: String(sis.lee("ondarc", "Archivos", "ocultos", false)) === "true"; property bool vista: String(sis.lee("ondarc", "Archivos", "vista", false)) === "true"
    onVerChanged: sis.pon("ondarc", "Archivos", "ver", ver); onOrdenChanged: sis.pon("ondarc", "Archivos", "orden", orden); onAlrevesChanged: sis.pon("ondarc", "Archivos", "alreves", alreves); onOcultosChanged: sis.pon("ondarc", "Archivos", "ocultos", ocultos); onVistaChanged: sis.pon("ondarc", "Archivos", "vista", vista)
    function ordena(l) { if (encargo) l = l.filter(sirve); const k = alreves ? -1 : 1; const o = orden; return l.slice().sort((a, b) => a.d !== b.d ? (a.d ? -1 : 1) : k * (o === "tam" ? b.t - a.t : o === "fecha" ? b.c - a.c : o === "tipo" ? ext(a).localeCompare(ext(b)) : 0) || k * natural(a.n, b.n)) }
    // «foto 2» va antes que «foto 10».
    function natural(a, b) { const x = a.toLowerCase().split(/(\d+)/), y = b.toLowerCase().split(/(\d+)/); for (let i = 0; i < Math.min(x.length, y.length); i++) { if (x[i] === y[i]) continue; if (i % 2) { const d = Number(x[i]) - Number(y[i]); if (d) return d } else return x[i].localeCompare(y[i]) } return x.length - y.length }
    function ext(f) { const n = f.n.toLowerCase(), m = n.match(/\.(tar\.\w+|[^.]+)$/); return f.d || !m || n[0] === "." && n.lastIndexOf(".") === 0 ? "" : m[1] }
    readonly property var tipos: ({ foto: "jpg jpeg png webp gif bmp heic heif avif tif tiff svg", video: "mp4 mkv webm mov avi m4v 3gp", musica: "mp3 flac ogg m4a wav opus aac", caja: "zip rar 7z tar tgz txz tbz2 tzst iso cab tar.gz tar.xz tar.bz2 tar.zst", nota: "pdf doc docx odt txt md rtf ppt pptx odp xls xlsx ods csv epub", codigo: "js ts py html css json xml sh c cpp h java kt qml sql go rs php ino yml yaml toml", abre: "appimage deb exe msi flatpakref apk" })
    function tipo(f) { if (f.d) return "carpeta"; const e = ext(f); for (const k in tipos) if (e && (" " + tipos[k] + " ").indexOf(" " + e + " ") >= 0) return k; return "" }
    readonly property var tonos: ({ carpeta: "#d08a16", foto: "#4c9a3a", video: "#7a55c0", musica: "#c23a58", caja: "#8f5a2a", nota: "#2f76d0", codigo: "#b54a86", abre: "#1787a8" }); readonly property var colores: ({ Rojo: "#e2503a", Naranja: "#e8892a", Amarillo: "#e0b423", Verde: "#4c9a3a", Azul: "#3b82dc", Morado: "#8a5cd0", Rosa: "#c8508a" })

    // --- hacer
    property var obras: ({}); property int nObra: 0; property string nota: ""; property bool mal: false; property bool puedeDeshacer: false; property var marcados: []   // lo elegido en el panel activo
    function avisa(t, m, d) { nota = t; mal = !!m; puedeDeshacer = !!d; quita.restart() }
    Timer { id: quita; interval: app.mal ? 7000 : 5000; onTriggered: app.nota = "" }
    function obra(a, dice, listo, dato) { const id = "obra" + (++nObra), o = Object.assign({}, obras); o[id] = { a: a, dice: dice, listo: listo, va: 0, total: 0, n: 0, de: 0 }; obras = o; if (dato !== undefined) sis.entrega(id, ["/usr/bin/python3", "-I", py].concat(a), dato); else sis.sigue(id, ["/usr/bin/python3", "-I", py].concat(a)); return id }
    function para(id) { sis.para(id); const o = Object.assign({}, obras); delete o[id]; obras = o; avisa("Cancelado. Lo que ya estaba copiado se quedó", false, true); vuelta++ }
    Connections { target: sis
        function onLinea(id, t) { const o = app.obras[id]; if (!o) return; const r = app.json(t, null); if (!r) return
            if (r.total !== undefined) { const v = Object.assign({}, app.obras); v[id] = Object.assign({}, o, r); app.obras = v; return }
            o.fin = true; if (r.clave) return dialogo.clave(app.base(o.a[1]), r.mala, c => app.obra(o.a, o.dice, o.listo, c)); if (r.error) return app.avisa(r.error, true)
            if (r.nuevos && r.nuevos.length) app.elige = r.nuevos; app.vuelta++
            if (r.nfallos) app.avisa(r.fallos[0] + (r.nfallos > 1 ? " y " + (r.nfallos - 1) + " más" : ""), true); else if (o.listo && r.hechos) app.avisa(typeof o.listo === "function" ? o.listo(r) : o.listo, false, o.a[0] !== "borra" && o.a[0] !== "vacia" && o.a[0] !== "restaura") }
        function onTermino(id, c) { const o = app.obras[id]; if (!o) return; if (!o.fin && c) app.avisa("Se interrumpió. No se perdió nada", true); const v = Object.assign({}, app.obras); delete v[id]; app.obras = v; app.vuelta++ } }
    function rutasDe(d) { return d.hasUrls ? d.urls.map(u => sis.ruta(u)).filter(r => r) : [] }
    // Soltar: en el mismo disco se mueve, a otro se copia. Con Ctrl siempre copia. Lo que viene de otra app se copia.
    property var arrastra: []
    function llega(d, destino, v) { const mio = arrastra.length > 0, mueve = mio && d.proposedAction !== Qt.CopyAction && sis.mismoDisco(v[0], destino); lleva(mueve, destino, v) }
    function lleva(mueve, destino, v) { v = v.filter(r => r !== destino && !(mueve && madre(r) === destino)); if (!v.length) return
        const va = c => obra([mueve ? "mueve" : "copia", destino, c].concat(v), mueve ? "Moviendo" : "Copiando", r => (mueve ? "Pasé " : "Copié ") + (r.nuevos.length === 1 ? "«" + base(r.nuevos[0]) + "»" : v.length + " elementos") + " a " + titulo(destino))
        motor(["choca", destino].concat(v), r => { if (r.l && r.l.length) dialogo.choque(r.l, titulo(destino), va); else va("ambos") }) }
    function bota(v) { obra(["bota"].concat(v), "Pasando a la papelera", r => "Pasé " + (v.length === 1 ? "«" + base(v[0]) + "»" : v.length + " elementos") + " a la papelera") }
    function borra(v) { dialogo.pregunta("¿Borrar para siempre?", v.length === 1 ? "«" + v[0].n + "» no se podrá recuperar" : v.length + " elementos no se podrán recuperar", "Borrar", () => obra(["borra"].concat(v.map(x => x.r)), "Borrando", "Borrado")) }
    function vacia() { dialogo.pregunta("¿Vaciar la papelera?", "Lo que hay adentro no se podrá recuperar", "Vaciar", () => obra(["vacia"], "Vaciando", "La papelera quedó vacía")) }
    function deshace() { motor(["deshace"], r => { avisa(r.error || r.dice + (r.fallos ? ", pero " + r.fallos + " ya no estaban" : ""), !!r.error); vuelta++ }) }
    function copia(v, corta) { if (!v.length) return; sis.ponRutas(v.map(x => x.r), corta); cortados = corta ? v.map(x => x.r) : []; avisa((corta ? "Cortado: " : "Copiado: ") + cuantos(v) + ". Pégalo con Ctrl + V") } property var cortados: []
    function pega() { if (ruta[0] !== "/") return; const p = sis.rutasCopiadas(); if (!p.rutas.length) return avisa("No hay archivos copiados"); lleva(p.corta, ruta, p.rutas); if (p.corta) { cortados = []; sis.ponTexto("") } }
    function crea(que) { if (ruta[0] === "/") dialogo.nombre(que === "carpeta" ? "Carpeta nueva" : "Documento de texto", que === "carpeta" ? "Carpeta nueva" : "Sin título.txt", "Crear", n => motor(["crea", ruta, que, n], r => { if (r.error) return avisa(r.error, true); elige = r.nuevos; vuelta++ })) }
    function renombra(f) { dialogo.nombre("Cambiar el nombre", f.n, "Cambiar", n => motor(["renombra", f.r, n], r => { if (r.error) return avisa(r.error, true); if (r.hechos) avisa("Ahora se llama «" + base(r.nuevos[0]) + "»", false, true); elige = r.nuevos; vuelta++ })) }
    function comprime(v, t) { obra(["comprime", ruta[0] === "/" ? ruta : madre(v[0].r), t].concat(v.map(x => x.r)), "Comprimiendo", r => "Listo: «" + base(r.nuevos[0]) + "»") }
    function extrae(f) { obra(["extrae", f.r, madre(f.r)], "Extrayendo", r => "Quedó en «" + base(r.nuevos[0]) + "»", "") }
    function favorito(r, si) { motor(["favorito", r, si ? "si" : "no"], () => { lugares(); if (ruta === "@favoritos") vuelta++ }); avisa(si ? "«" + base(r) + "» está en Favoritos" : "Quitado de Favoritos") }
    function comparte(v) { sis.abre(["onda-compartir"].concat(v.map(x => x.r))) }
    function abre(f, otra) { if (encargo) return f.d ? ve(f.r) : listoEncargo(); if (ruta === "@papelera") return avisa("Sácalo de la papelera para abrirlo"); if (f.d) return otra ? abrePestana(f.r) : ve(f.r); if (imagenDisco(f)) return monta(f); if (tipo(f) === "caja") { vista = true; return } if (ext(f) === "appimage") { motor(["previa", f.r], d => dialogo.pregunta("¿Abrir «" + f.n + "»?", (d.origen ? "Lo bajaste de " + d.origen + ". " : "") + "Es un programa: ábrelo solo si confías en quien lo hizo", "Abrir", () => motor(["ejecuta", f.r], r => { if (r.error) avisa(r.error, true) }))); return } sis.abre([sis.programa("kde-open") ? "kde-open" : "xdg-open", f.r]) }
    function abreCon(quien, x, y, f) { motor(["con", f.r], r => { const l = (r.apps || []).map(a => ({ id: a.id, dice: a.nombre + (a.id === r.de ? " (la de siempre)" : "") })); if (!l.length) return avisa("No tienes una app para esto. Búscala en la Tienda"); menuEn(quien, x, y, l, a => { motor(["abrecon", a, f.r]); if (a !== r.de) { const n = l.find(z => z.id === a).dice; dialogo.pregunta("¿Abrir siempre con " + n + "?", "Todos los archivos como «" + f.n + "»", "Siempre", () => motor(["siempre", a, f.r]), "Solo esta vez") } }) }) }
    function menuEn(quien, x, y, l, cb) { menuea(quien, x, y, l, cb) }
    readonly property var py2: ["/usr/bin/python3", "-I", "/usr/lib/onda/convertir.py"]
    readonly property string convierteEstos: " jpg jpeg png webp avif heic heif bmp tif tiff gif ico jfif mp4 mkv webm mov avi m4v mpg mpeg wmv flv 3gp ts mp3 m4a aac ogg opus flac wav wma aiff amr doc docx odt rtf txt html htm md xls xlsx ods csv ppt pptx odp pdf "
    function imagenDisco(f) { return !f.d && (ext(f) === "iso" || ext(f) === "img") }
    function monta(f) { avisa("Abriendo el disco"); sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/herramientas.py", "monta", f.r], t => { const q = json(t.trim().split("\n").pop(), {}); if (q.error || !q.ruta) return avisa(q.error || "No pude abrir esa imagen", true); lugares(); ve(q.ruta) }) }
    function resumible(f) { return !f.d && " pdf doc docx odt rtf txt md html htm pptx odp ".indexOf(" " + ext(f) + " ") >= 0 }
    function convertible(v) { return v.length > 0 && v.every(z => !z.d && convierteEstos.indexOf(" " + ext(z) + " ") >= 0) }
    function menuDe(quien, x, y, v) {
        const l = [], f = v[0], uno = v.length === 1, m = (id, dice, glifo, linea) => l.push({ id: id, dice: dice, glifo: glifo, linea: !!linea }), aca = ruta[0] === "/"
        if (encargo) { if (aca) m("carpeta", "Carpeta nueva", "carpeta"); if (uno) m("nombre", "Cambiar el nombre", "lapiz"); m("ver", ver === "lista" ? "Ver en cuadros" : "Ver en lista", ver === "lista" ? "apps" : "lista"); m("orden", "Ordenar", "lista"); m("ocultos", ocultos ? "Ocultar lo oculto" : "Ver lo oculto", "ojo") }
        else if (ruta === "@papelera") { if (v.length) { m("restaura", "Devolver a su lugar", "vuelta"); m("borra", "Borrar para siempre", "papelera") } m("vacia", "Vaciar la papelera", "papelera", v.length) }
        else if (!v.length) { if (aca) { m("carpeta", "Carpeta nueva", "carpeta"); m("texto", "Documento de texto", "nota"); m("pega", "Pegar", "pegar"); m("term", "Abrir una terminal aquí", "term", true) } m("ver", ver === "lista" ? "Ver en cuadros" : "Ver en lista", ver === "lista" ? "apps" : "lista", true); m("orden", "Ordenar", "ajustes"); if (aca) m("pilas", "Juntar por tipo en carpetas", "caja"); m("ocultos", ocultos ? "Esconder los ocultos" : "Mostrar los ocultos", "ojo"); if (aca) m("todo", "Elegir todo", "si"); m("deshace", "Deshacer lo último", "vuelta") }
        else { if (uno) { m("abre", "Abrir", "abre"); if (f.d) m("pestana", "Abrir en otra pestaña", "mas"); else { m("con", "Abrir con", "apps"); if (imagenDisco(f)) { m("monta", "Abrir como disco", "disco"); m("graba", "Grabar en una USB", "usb") } if (tipo(f) === "caja") m("extrae", "Extraer aquí", "caja") } if (!aca) m("donde", "Ver en su carpeta", "carpeta") }
            m("copia", "Copiar", "copiar", uno); m("corta", "Cortar", "cortar"); if (uno) m("nombre", "Cambiar el nombre", "lapiz"); if (uno && f.d) m("fav", lug.favoritos.indexOf(f.r) >= 0 ? "Quitar de Favoritos" : "Poner en Favoritos", "estrella"); m("etiqueta", "Etiqueta", "etiqueta")
            m("comparte", "Compartir o enviar al celular", "compartir", true); m("repisa", "Dejar en la isla", "isla"); if (tipo(f) !== "caja" || !uno) m("comprime", "Comprimir", "caja"); if (convertible(v)) m("convierte", "Convertir", "vuelta"); if (v.length && v.every(z => !z.d && " jpg jpeg png webp bmp tif tiff ".indexOf(" " + ext(z) + " ") >= 0)) m("achica", "Cambiar tamaño", "mini"); if (v.length > 1) m("nombres", "Cambiar los nombres", "lapiz"); if (uno && f.d && aca) m("red", "Compartir en la red", "wifi"); if (uno && !f.d && ext(f) === "pdf") m("firma", "Firmar o llenar", "lapiz"); if (v.length && v.every(z => !z.d && tipo(z) === "video")) m("edita", v.length > 1 ? "Juntar en un video" : "Editar video", "video"); if (uno && resumible(f)) m("resume", "Resumir", "hoja2"); if (uno && f.d && aca) m("preguntale", "Preguntar a estos archivos", "chat"); if (uno && !f.d) m("versiones", "Versiones anteriores", "reloj"); if (uno) { m("ruta", "Copiar la ruta", "copiar"); if (f.d) m("term", "Abrir una terminal aquí", "term") }
            m("bota", "Borrar", "papelera", true); if (uno) m("info", "Propiedades", "info") }
        menuEn(quien, x, y, l, id => haz(id, v, quien, x, y)) }
    function haz(id, v, quien, x, y) { const f = v[0], r = v.map(z => z.r)
        if (id === "abre") abre(f); else if (id === "pestana") abrePestana(f.r); else if (id === "con") abreCon(quien, x, y, f); else if (id === "extrae") extrae(f); else if (id === "donde") { elige = [f.r]; ve(madre(f.r)) } else if (id === "copia") copia(v, false); else if (id === "corta") copia(v, true); else if (id === "pega") pega(); else if (id === "nombre") renombra(f)
        else if (id === "fav") favorito(f.r, lug.favoritos.indexOf(f.r) < 0); else if (id === "comparte") comparte(v); else if (id === "repisa") { sis.abre(["onda", "repisa"].concat(r)); avisa("Quedó en la isla. Arrástralo de ahí a donde quieras") } else if (id === "ruta") { sis.ponTexto(f.r); avisa("Ruta copiada") } else if (id === "term") sis.abre(["konsole", "--workdir", f && f.d ? f.r : ruta])
        else if (id === "bota") bota(r); else if (id === "info") vista = true; else if (id === "restaura") obra(["restaura"].concat(r), "Devolviendo", v.length === 1 ? "Volvió a su lugar" : "Volvieron a su lugar"); else if (id === "borra") borra(v); else if (id === "vacia") vacia(); else if (id === "carpeta" || id === "texto") crea(id)
        else if (id === "ver") ver = ver === "lista" ? "cuadros" : "lista"; else if (id === "ocultos") ocultos = !ocultos; else if (id === "todo") todo(); else if (id === "deshace") deshace()
        else if (id === "orden") menuEn(quien, x, y, [["nombre", "Por nombre"], ["fecha", "Lo más nuevo primero"], ["tam", "Lo más pesado primero"], ["tipo", "Por tipo"], ["alreves", alreves ? "Orden normal" : "Al revés"]].map(z => ({ id: z[0], dice: z[1], glifo: z[0] === orden ? "si" : "" })), z => { if (z === "alreves") alreves = !alreves; else orden = z })
        else if (id === "comprime") menuEn(quien, x, y, [{ id: "zip", dice: "ZIP, abre en cualquier lado" }, { id: "7z", dice: "7Z, ocupa menos" }, { id: "tar.gz", dice: "TAR.GZ, para Linux" }], z => comprime(v, z))
        else if (id === "convierte") sis.ejecuta(py2.concat(["puede"], r), t => { const l = (json(t, {}).l || []).map(z => ({ id: z.id, dice: z.dice })); if (!l.length) return avisa("Esto no lo sé convertir", true); menuEn(quien, x, y, l, z => { avisa("Convirtiendo"); quita.stop(); sis.ejecuta(py2.concat(["a", z], r), t => { const q = json(t.trim().split("\n").pop(), {}); if (q.error) avisa(q.error, true); else avisa("Listo: «" + base(q.hecho[0]) + "»"); if (q.hecho && q.hecho.length) elige = q.hecho; vuelta++ }) }) })
        else if (id === "monta") monta(f); else if (id === "graba") sis.abre(["onda-ajustes", "z-usb:" + f.r]); else if (id === "red") sis.abre(["onda-ajustes", "z-red:" + f.r])
        else if (id === "achica") menuEn(quien, x, y, [["1920", "Para la pantalla, 1920"], ["1280", "Para mandar, 1280"], ["800", "Pequeña, 800"], ["mitad", "La mitad"]].map(z => ({ id: z[0], dice: z[1] })), z => { avisa("Cambiando el tamaño"); quita.stop(); sis.ejecuta(py2.concat(["mide", z], r), t => { const q = json(t.trim().split("\n").pop(), {}); if (q.error) avisa(q.error, true); else avisa(q.hecho.length > 1 ? "Listas, al lado de las originales" : "Lista: «" + base(q.hecho[0]) + "»"); if (q.hecho && q.hecho.length) elige = q.hecho; vuelta++ }) })
        else if (id === "nombres") dialogo.nombre("Un nombre para las " + v.length + " cosas", "", "Cambiar", n => obra(["nombres", n].concat(r), "Cambiando los nombres", "Quedaron numeradas: «" + n + " 1», «" + n + " 2»…"))
        else if (id === "pilas") obra(["ordena", ruta], "Juntando", null)
        else if (id === "firma") sis.abre(["onda-pdf", f.r, "firma"])
        else if (id === "edita") sis.abre(["onda-video", r.join("\n")])
        else if (id === "resume") sis.abre(["onda-portapapeles", "piensa:resume\n" + f.r])
        else if (id === "preguntale") dialogo.nombre("¿Qué quieres saber?", "", "Preguntar", q => sis.abre(["onda-portapapeles", "piensa:pregunta\n" + q + "\n" + f.r]))
        else if (id === "versiones") sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/copias.py", "versiones", f.r], t => { const q = json(t.trim().split("\n").pop(), {}), l = q.l || []; if (q.error || !l.length) return avisa(q.error || "Este archivo no tiene versiones guardadas", !!q.error); menuEn(quien, x, y, l.map(z => ({ id: z.r, dice: z.dice })), z => sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/copias.py", "devuelve", z, f.r], t => { const p = json(t.trim().split("\n").pop(), {}); if (p.error) return avisa(p.error, true); avisa("Quedó al lado: «" + base(p.ruta) + "»"); elige = [p.ruta]; vuelta++ })) })
        else if (id === "etiqueta") menuEn(quien, x, y, Object.keys(colores).map(k => ({ id: k, dice: k, tinta: colores[k] })).concat([{ id: "nada", dice: "Sin etiqueta" }]), z => motor(["etiqueta", z].concat(r), q => { if (q.error) avisa(q.error, true); vuelta++ })) }
    signal todo()
    ADialogo { id: dialogo; anchors.fill: parent; z: 40 }

    // --- llegar desde afuera: carpetas, archivos para marcar, o una palabra (busca, espacio, papelera)
    function pide(p, otra) { const l = p.split("\n").map(x => x.startsWith("file://") ? sis.ruta(x) : x).filter(x => x); if (!l.length) return
        if (/^[a-z]+:\//.test(l[0])) { sis.abre(["dolphin", "--new-window", l[0]]); return }
        const y = r => otra ? abrePestana(r) : ve(r)
        if (l[0] === "elige" && l[1]) { elige = l.slice(1); y(madre(l[1])) } else if (l[0] === "busca" && l[1]) y("@busca:" + l[1].replace(/\|/g, " ") + "|" + casa); else if (["espacio", "papelera", "recientes", "favoritos"].indexOf(l[0]) >= 0) y("@" + l[0]); else if (l[0][0] === "/") y(l[0].length > 1 ? l[0].replace(/\/+$/, "") : l[0]) }
    Connections { target: puerta; function onPide(p) { if (p) app.pide(p, true) } }
    Component.onCompleted: { lugares(); if (encargo) { const c = [encargo.carpeta, String(sis.lee("ondarc", "Elegir", encargo.recuerda || encargo.modo, "")), casa].find(x => x && sis.existe(x)); ponP(0, { h: [c.length > 1 ? c.replace(/\/+$/, "") : c], i: 0 }); sis.encimaDe(app, encargo.padre || "") } else if (paginaInicial) { pide(paginaInicial, false); const p = tab.l[0]; ponP(0, { h: [rutaP(p)], i: 0 }) } }
    Shortcut { enabled: !!app.encargo; sequence: "Escape"; onActivated: app.close() } Shortcut { enabled: !app.encargo; sequences: ["Ctrl+T"]; onActivated: app.abrePestana(app.ruta) } Shortcut { sequence: "Ctrl+Tab"; onActivated: app.cual = (app.cual + 1) % app.tabs.length } Shortcut { sequence: "Ctrl+Shift+Tab"; onActivated: app.cual = (app.cual + app.tabs.length - 1) % app.tabs.length }
    Shortcut { enabled: !app.encargo; sequence: "F3"; onActivated: app.cambia({ doble: !app.tab.doble }) } Shortcut { sequence: "Alt+Left"; onActivated: app.pasa(-1) } Shortcut { sequence: "Alt+Right"; onActivated: app.pasa(1) } Shortcut { sequence: "Alt+Up"; onActivated: app.arriba() } Shortcut { sequence: "F5"; onActivated: app.vuelta++ } Shortcut { sequence: "Ctrl+H"; onActivated: app.ocultos = !app.ocultos } Shortcut { sequence: "Ctrl+Shift+N"; onActivated: app.crea("carpeta") }
}
