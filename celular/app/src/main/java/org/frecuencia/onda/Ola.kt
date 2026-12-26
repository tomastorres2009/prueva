package org.frecuencia.onda

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.unit.Dp
import kotlin.math.*

/** En qué está Esparki. La ola de la esfera se mueve distinto en cada caso. */
enum class Ola { QUIETA, MECE, OYE, PIENSA, HABLA }

private const val VUELTA = (2 * PI).toFloat()
private const val K = (PI / 24).toFloat()   // con esta onda y 8,2 de alto, la ola quieta cae justo sobre la del logo

/**
 * El movimiento, separado del dibujo para poder probarlo sin pantalla. Sube rápido y baja despacio, como el oído espera de una voz:
 * si bajara igual de rápido que sube, la ola temblaría con cada sílaba.
 */
class Movimiento {
    var fase = 0f; private set
    var alto = 0f; private set
    var viva = 0f; private set      // 0 es el logo quieto, 1 es la ola suelta
    val aros = ArrayList<Float>()   // edad de cada aro que sale de la esfera, de 0 a 1
    private var ultimo = 9f
    val quieta get() = viva == 0f && fase == 0f && aros.isEmpty()

    fun paso(dt: Float, ola: Ola, nivel: Float) {
        val t = dt.coerceIn(0f, .05f); val meta = if (ola == Ola.OYE || ola == Ola.HABLA) nivel.coerceIn(0f, 1f) else 0f
        alto += (meta - alto) * (1 - exp(-t * if (meta > alto) 24f else 6.5f))
        val v = when (ola) { Ola.QUIETA -> 0f; Ola.MECE -> .35f; else -> 1f }
        viva += (v - viva) * (1 - exp(-t * 7f)); if (ola == Ola.QUIETA && viva < .004f) viva = 0f
        fase += t * when (ola) { Ola.QUIETA -> if (fase > 0f) 2f + 3f * (VUELTA - fase) else 0f; Ola.MECE -> 1.1f; Ola.OYE -> 2.4f + 6f * alto; Ola.PIENSA -> 6.5f; Ola.HABLA -> 3f + 7f * alto }
        // Quieta termina la vuelta empezada y para justo en el logo
        if (fase >= VUELTA) fase = if (ola == Ola.QUIETA) 0f else fase - VUELTA
        ultimo += t
        if (meta > .42f && alto > .36f && ultimo > .42f && aros.size < 3) { aros.add(0f); ultimo = 0f }
        for (i in aros.indices.reversed()) { aros[i] += t / .95f; if (aros[i] >= 1f) aros.removeAt(i) }
    }
}

/** Altura de la ola en x, en el cuadro de 64 del logo. */
fun ola(x: Float, fase: Float, alto: Float, viva: Float): Float {
    val a = 8.2f + (-3.2f + 11f * alto) * viva; val lado = (x - 32f) / 29f
    val junta = 1f - viva * .55f * lado * lado   // con voz se recoge hacia los bordes, y así no se ve como una sierra
    return 32f + junta * (a * sin(K * (x - 32f) + fase) + viva * alto * 2.6f * sin(2f * K * (x - 32f) - 2 * fase))
}

private fun trazo(p: Path, fase: Float, alto: Float, viva: Float, cierra: Boolean = false) {
    p.rewind(); var x = 3f; p.moveTo(x, ola(x, fase, alto, viva)); while (x < 61f) { x += 1.5f; p.lineTo(x, ola(x, fase, alto, viva)) }
    if (cierra) { p.lineTo(61f, 62f); p.lineTo(3f, 62f); p.close() }
}

private val CORAL = Color(0xFFFF8A6A)
private val BOLA = Path().apply { addOval(Rect(4f, 4f, 60f, 60f)) }

/** La esfera de Esparki, igual a la de la PC. [nivel] se lee en cada cuadro: la voz de la persona cuando oye, la de Esparki cuando habla. */
@Composable
fun Esfera(tam: Dp, m: Modifier = Modifier, ola: Ola = Ola.QUIETA, ligera: Boolean = false, nivel: () -> Float = { 0f }) {
    val s = remember { Movimiento() }; var cuadro by remember { mutableIntStateOf(0) }; val n by rememberUpdatedState(nivel); val p = remember { Path() }
    LaunchedEffect(ola) {
        if (ola == Ola.QUIETA && s.quieta) return@LaunchedEffect   // quieta no gasta ni un cuadro
        var antes = withFrameNanos { it }
        while (true) { withFrameNanos { t -> s.paso((t - antes) / 1e9f, ola, n()); antes = t; cuadro++ }; if (ola == Ola.QUIETA && s.quieta) break }
    }
    Canvas(m.size(tam)) { cuadro; scale(size.width / 64f, Offset.Zero) { esfera(s, p, ola, ligera) } }
}

private fun DrawScope.esfera(s: Movimiento, p: Path, ola: Ola, ligera: Boolean) {
    val c = Offset(32f, 32f); val v = s.viva; val h = s.alto
    if (!ligera && v > .4f) {
        val r = 34f + 12f * h; val fuerza = (v - .4f) / .6f
        drawCircle(Brush.radialGradient(.55f to CORAL.copy(alpha = (.30f + .34f * h) * fuerza), 1f to CORAL.copy(alpha = 0f), center = c, radius = r), r, c)
        s.aros.forEach { e -> val q = 1 - (1 - e) * (1 - e); drawCircle(Color.White.copy(alpha = .5f * (1 - e) * fuerza), 28f + 15f * q, c, style = Stroke(1.8f * (1 - e) + .4f)) }
    }
    scale(1f + .06f * h, c) {
        drawCircle(Brush.radialGradient(0f to Color(0xFFFFC9B4), .28f to Color(0xFFFF7A5C), .66f to Color(0xFFC8372A), 1f to Color(0xFF5A1F52), center = Offset(24f, 19f), radius = 48f), 28f, c)
        clipPath(BOLA) {
            // Dos olas de fondo que aparecen con la voz: dan volumen sin tapar la del logo
            if (v > .02f) {
                trazo(p, s.fase * 2 + 2.1f, h * .8f, v, true); drawPath(p, Color(0xFFFFD2C2).copy(alpha = .20f * v))
                trazo(p, -s.fase + 4f, h * .65f, v); drawPath(p, Color.White.copy(alpha = .42f * v), style = Stroke(1.7f))
            }
            trazo(p, s.fase, h, v, true); drawPath(p, Brush.verticalGradient(listOf(Color(0x008F6FA8), Color(0xD98F6FA8)), 24f, 60f))
            trazo(p, s.fase, h, v); drawPath(p, Color.White, style = Stroke(3f + .8f * h, cap = StrokeCap.Round, join = StrokeJoin.Round))
        }
        drawCircle(Color(0xBFFFFFFF), 27.4f, c, style = Stroke(1.2f))
        if (ola == Ola.PIENSA) rotate(s.fase * 360f / VUELTA, c) { drawArc(Brush.sweepGradient(0f to Color.Transparent, .34f to Color.White, 1f to Color.White, center = c), 0f, 122f, false, Offset(1.6f, 1.6f), Size(60.8f, 60.8f), style = Stroke(2.4f, cap = StrokeCap.Butt)) }
    }
}

/**
 * Qué tan fuerte suena la voz de Esparki en cada momento. El motor de voz entrega el sonido más rápido de lo que suena,
 * así que se guarda por trocitos de 40 ms y se lee según el tiempo que lleva sonando.
 */
class Sobre {
    private var trozos = FloatArray(256); private var n = 0; private var hz = 0; private var canales = 1; private var bytes = 2
    private var suma = 0.0; private var van = 0; private var tope = .04f; private var suelto = -1; @Volatile private var desde = 0L

    @Synchronized fun formato(hz: Int, bytes: Int, canales: Int) { n = 0; suma = 0.0; van = 0; tope = .04f; suelto = -1; desde = 0; this.hz = hz; this.bytes = bytes; this.canales = canales.coerceAtLeast(1) }
    @Synchronized fun llega(b: ByteArray) {
        if (hz <= 0 || bytes != 2) return   // sin saber leerlo, la ola se mueve sola
        val largo = hz * canales / 25; var i = 0
        fun muestra(v: Int) { val f = v / 32768.0; suma += f * f; if (++van >= largo) { val r = sqrt(suma / van).toFloat(); if (n == trozos.size) trozos = trozos.copyOf(n * 2); trozos[n++] = r; tope = max(tope, r); suma = 0.0; van = 0 } }
        if (suelto >= 0 && b.isNotEmpty()) { muestra((b[0].toInt() shl 8) or suelto); suelto = -1; i = 1 }   // un pedazo puede llegar cortado a mitad de una muestra
        while (i + 1 < b.size) { muestra((b[i + 1].toInt() shl 8) or (b[i].toInt() and 255)); i += 2 }
        if (i < b.size) suelto = b[i].toInt() and 255
    }
    fun suena(ahora: Long) { desde = ahora }
    @Synchronized fun en(ahora: Long): Float {
        if (desde == 0L) return 0f
        val t = (ahora - desde).coerceAtLeast(0) / 40f
        if (n == 0) return .3f + .35f * abs(sin(t * .37f)) * abs(sin(t * .11f + 1f))
        val i = t.toInt(); if (i >= n) return 0f
        val a = trozos[i]; val z = trozos[min(i + 1, n - 1)]; return ((a + (z - a) * (t - i)) / tope).pow(.75f).coerceIn(0f, 1f)
    }
}
