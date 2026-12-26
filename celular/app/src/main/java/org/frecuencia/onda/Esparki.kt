package org.frecuencia.onda

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.unit.Dp
import java.text.Normalizer

/** Lo que Esparki entiende sin internet. Lo que no reconoce se ofrece como búsqueda, nunca se inventa. */
sealed interface Orden {
    data class Abrir(val app: String) : Orden
    data class Buscar(val que: String) : Orden
    data class Volumen(val a: Int?, val mas: Int) : Orden
    data class Linterna(val si: Boolean) : Orden
    data class Temporizador(val segundos: Int) : Orden
    data class Alarma(val h: Int, val m: Int) : Orden
    data class Musica(val q: Int) : Orden
    data class Fondo(val id: String) : Orden
    data class Fijar(val app: String) : Orden
    data class Anotar(val que: String) : Orden
    data class Ir(val a: String) : Orden
    data class Llamar(val numero: String) : Orden
    data object Hora : Orden; data object Bateria : Orden; data object Ajustes : Orden; data object Pc : Orden; data object Inicio : Orden; data object Salir : Orden; data object Ayuda : Orden
}

fun plano(t: String) = Normalizer.normalize(t.lowercase(), Normalizer.Form.NFD).replace(Regex("\\p{M}+"), "").replace(Regex("[¿?¡!.,;]+"), " ").replace(Regex("\\s+"), " ").trim()
private val NUMEROS = "cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte".split(" ").withIndex().associate { it.value to it.index } +
    mapOf("una" to 1, "uno" to 1, "media" to 30, "veinticinco" to 25, "treinta" to 30, "cuarenta" to 40, "cincuenta" to 50, "sesenta" to 60, "cien" to 100)
private fun num(t: String?) = t?.toIntOrNull() ?: NUMEROS[t]

/** Conserva las tildes y mayúsculas de lo que dijo la persona, desde la palabra n. */
private fun original(dicho: String, resto: String): String { val p = dicho.trim().split(Regex("\\s+")); val n = resto.split(" ").size; return p.takeLast(n).joinToString(" ").trim('.', '?', '!', ',', '¿', '¡') }

fun entiende(dicho: String): Orden? {
    val t = plano(dicho).replace(Regex("^(?:(?:oye|hola|ey|ok) )?(?:esparki|sparky|esparqui|sparki) ?"), "").replace(Regex("^(?:por favor |me puedes |puedes |podrias |quiero que )+"), "").removeSuffix(" por favor")
    fun r(e: String) = Regex(e).matchEntire(t)?.groupValues
    r("(?:abre|abreme|abrir|entra a|lanza) (?:la app |la aplicacion )?(?:de )?(?:el |la |los )?(ajustes|configuracion|panel de control|personalizacion)")?.let { return Orden.Ajustes }
    r("(?:conecta|conectate|conectame|muestra|muestrame|ver|abre|abreme|maneja|manejar|controla|controlar|entra)(?: con| a)? (?:la |el |mi |al )?(?:pantalla de (?:la |mi )?)?(?:pc|compu|computador|computadora|portatil|notebook)")?.let { return Orden.Pc }
    r("(?:manda|mandale|pasa|pasale|envia|enviale|comparte|comparteme) (?:un |una |unos |unas |mis |este |esta )?(?:archivos?|fotos?|videos?|documentos?) (?:a |con )(?:la |el |mi )?(?:pc|compu|computador|computadora|portatil|notebook)")?.let { return Orden.Pc }
    r("(?:abre|muestra|muestrame|ver) (?:el |mis |las )?(?:cajon|inicio|apps|aplicaciones|menu)")?.let { return Orden.Inicio }
    r("(?:pon|agrega|anade|fija|ancla) (.+?) (?:en|a) la barra")?.let { return Orden.Fijar(it[1]) }
    r("(?:abre|abreme|abrir|entra a|lanza|inicia) (?:la app |la aplicacion )?(?:de )?(.+)")?.let { return Orden.Abrir(it[1]) }
    r("(?:busca|buscame|googlea|investiga)(?: en google)?(?: sobre)? (.+)")?.let { return Orden.Buscar(original(dicho, it[1])) }
    r("(?:sube|subele|baja|bajale)(?: el| al)?(?: volumen)?(?: un poco)?")?.let { return Orden.Volumen(null, if (t.startsWith("sub")) 20 else -20) }
    r("(?:pon |sube |baja )?(?:el )?volumen (?:al |a )?(\\w+)(?: por ciento| %|%)?")?.let { g -> num(g[1])?.let { return Orden.Volumen(it.coerceIn(0, 100), 0) } }
    if (t in listOf("silencio", "silencia", "silencia el celular", "quita el sonido")) return Orden.Volumen(0, 0)
    r("(prende|enciende|activa|apaga|desactiva) (?:la )?(?:linterna|luz)")?.let { return Orden.Linterna(it[1] !in listOf("apaga", "desactiva")) }
    r("(?:pon |ponme |inicia )?(?:un |el )?(?:temporizador|timer|cronometro) (?:de |en |para )?(?:dentro de )?(\\w+)? ?(segundos?|minutos?|horas?|hora)?")?.let { g -> val n = num(g[1]) ?: return@let; return Orden.Temporizador(n * when (g[2].take(1)) { "s" -> 1; "h" -> 3600; else -> 60 }) }
    r("(?:pon |ponme |despiertame |crea )?(?:una |la )?(?:alarma )?(?:para |a )?(?:las?) (\\w+)(?: y (\\w+)|:(\\d\\d))?(?: (?:de|en|por) la (manana|tarde|noche)| ?(am|pm|a m|p m))?")?.let { g ->
        if (!t.contains("alarma") && !t.contains("despierta")) return@let
        var h = num(g[1]) ?: return@let; val m = if (g[2] == "cuarto") 15 else num(g[2]) ?: g[3].toIntOrNull() ?: 0
        if ((g[4] == "tarde" || g[4] == "noche" || g[5].startsWith("p")) && h < 12) h += 12 else if ((g[4] == "manana" || g[5].startsWith("a")) && h == 12) h = 0
        if (h in 0..23 && m in 0..59) return Orden.Alarma(h, m) }
    r("(?:pausa|deten|para|reproduce|continua|pon)(?: la| el)? ?(?:musica|cancion|play)?")?.let { if (t.contains("music") || t.contains("cancion") || t == "pausa" || t == "reproduce") return Orden.Musica(0) }
    r("(?:pon |pasa a )?(?:la )?(?:siguiente|otra)(?: cancion)?")?.let { return Orden.Musica(1) }
    r("(?:pon |vuelve a )?(?:la )?(?:cancion )?anterior(?: cancion)?")?.let { return Orden.Musica(-1) }
    r("(?:pon |cambia )?(?:el )?fondo (?:a |al |de |del )?(?:la )?(atardecer|aurora|lago)")?.let { return Orden.Fondo(it[1]) }
    r("(?:anota|apunta|recuerdame|agrega a pendientes|anade a pendientes)(?: que)? (.+)")?.let { return Orden.Anotar(original(dicho, it[1]).replaceFirstChar { c -> c.uppercase() }) }
    r("(?:llevame|como llego|ruta) (?:a |al |hasta )?(.+)")?.let { return Orden.Ir(original(dicho, it[1])) }
    r("(?:llama|marca)(?: al| a)? ([\\d ]{3,})")?.let { return Orden.Llamar(it[1].replace(" ", "")) }
    if (t.contains("que hora") || t == "hora") return Orden.Hora
    if (t.contains("bateria")) return Orden.Bateria
    if (t in listOf("salir de onda", "sal de onda", "cierra onda", "salir")) return Orden.Salir
    if (t in listOf("ayuda", "que puedes hacer", "que sabes hacer")) return Orden.Ayuda
    return null
}

/** Cómo se llaman las cosas en una PC con Windows, y qué app del celular hace lo mismo. */
private val COMO_EN_LA_PC = mapOf(
    listOf("explorador", "explorador de archivos", "administrador de archivos", "mi pc", "este equipo", "mis documentos") to listOf("archivos", "administrador de archivos", "gestor de archivos", "mis archivos", "files"),
    listOf("bloc de notas", "notepad", "notas rapidas", "onenote") to listOf("notas", "keep notas", "google keep", "keep"), listOf("tienda", "microsoft store", "tienda de aplicaciones") to listOf("play store", "google play store"),
    listOf("navegador", "edge", "internet explorer", "internet") to listOf("chrome", "firefox", "navegador"), listOf("correo", "outlook", "email") to listOf("gmail", "correo", "outlook"), listOf("fotos", "visor de fotos") to listOf("galeria", "fotos", "google fotos"),
    listOf("word", "excel", "powerpoint", "office") to listOf("microsoft 365", "documentos", "hojas de calculo", "presentaciones"), listOf("reproductor", "windows media") to listOf("musica", "spotify", "youtube music"), listOf("mapas") to listOf("maps", "google maps"),
    listOf("copilot", "chatgpt", "asistente") to listOf("claude", "chatgpt", "gemini", "copilot"),
)
fun comoEnLaPc(dicho: String, apps: List<App>): App? { val q = plano(dicho); return COMO_EN_LA_PC.entries.find { q in it.key }?.value?.firstNotNullOfOrNull { n -> apps.find { plano(it.nombre) == n } } }

/** La app que más se parece a lo dicho: exacta, que empiece igual, que lo contenga, o a una o dos letras de distancia. */
fun buscarApp(dicho: String, apps: List<App>): App? {
    val q = plano(dicho).replace(Regex("^(?:el|la|los|las|mi) "), ""); if (q.isEmpty()) return null
    val j = q.replace(" ", ""); apps.find { plano(it.nombre) == q }?.let { return it }; comoEnLaPc(q, apps)?.let { return it }
    return apps.map { a -> val n = plano(a.nombre); val s = n.replace(" ", "")
        a to when { n == q || s == j -> 0; n.startsWith(q) || s.startsWith(j) -> 1; j.length > 2 && s.contains(j) -> 2; else -> distancia(j, s).let { if (it <= (j.length / 4).coerceIn(0, 2)) 2 + it else 99 } }
    }.filter { it.second < 99 }.minByOrNull { it.second }?.first
}
private fun distancia(a: String, b: String): Int {
    var f = IntArray(b.length + 1) { it }
    for (i in 1..a.length) { val g = IntArray(b.length + 1); g[0] = i; for (k in 1..b.length) g[k] = minOf(g[k - 1] + 1, f[k] + 1, f[k - 1] + if (a[i - 1] == b[k - 1]) 0 else 1); f = g }
    return f[b.length]
}

private val OLA_LLENA = PathParser().parsePathString("M4.3,36C13,19 22,20 32,32s19,13 27.7,-4A28,28 0 0,1 4.3,36z").toPath()
private val OLA = PathParser().parsePathString("M4.6,36C13,19 22,20 32,32s19,13 27.5,-4").toPath()

/** La esfera de Esparki, igual a la de la PC. */
@Composable
fun Esfera(tam: Dp, m: Modifier = Modifier) = Canvas(m.size(tam)) {
    scale(size.width / 64f, Offset.Zero) {
        val c = Offset(32f, 32f)
        drawCircle(Brush.radialGradient(0f to Color(0xFFFFC9B4), .28f to Color(0xFFFF7A5C), .66f to Color(0xFFC8372A), 1f to Color(0xFF5A1F52), center = Offset(24f, 19f), radius = 48f), 28f, c)
        drawPath(OLA_LLENA, Brush.verticalGradient(listOf(Color(0x008F6FA8), Color(0xD98F6FA8)), 24f, 60f))
        drawPath(OLA, Color.White, style = Stroke(3f, cap = StrokeCap.Round)); drawCircle(Color(0xBFFFFFFF), 27.4f, c, style = Stroke(1.2f))
    }
}
