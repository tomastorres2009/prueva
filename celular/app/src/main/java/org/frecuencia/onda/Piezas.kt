package org.frecuencia.onda

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@OptIn(ExperimentalTextApi::class)
val ONEST = FontFamily(listOf(400, 500, 600).map { Font(R.font.onest, FontWeight(it), variationSettings = FontVariation.Settings(FontVariation.weight(it))) })

@Composable
fun Txt(t: String, m: Modifier = Modifier, tam: TextUnit = 14.sp, peso: Int = 400, color: Color = Color.White, lineas: Int = 1, centro: Boolean = false) =
    BasicText(t, m, TextStyle(color = color, fontSize = tam, fontWeight = FontWeight(peso), fontFamily = ONEST, lineHeight = tam * 1.3f, textAlign = if (centro) TextAlign.Center else TextAlign.Start,
        shadow = Shadow(Color(0x66000000), Offset(0f, 2f), 6f)), maxLines = lineas, overflow = TextOverflow.Ellipsis)

val SUAVE = Color(0xD9FFFFFF)

private fun o(x: Double, y: Double, r: Double) = "M${x - r},${y}a$r,$r 0 1,0 ${2 * r},0a$r,$r 0 1,0 ${-2 * r},0"
private val TRAZOS = mapOf(
    "cajon" to listOf(6.0, 12.0, 18.0).flatMap { y -> listOf(6.0, 12.0, 18.0).map { x -> o(x, y, .9) } }.joinToString(""),
    "ajustes" to "M4,7h8.800M17.200,7H20M4,17h2.800M11.200,17H20" + o(15.0, 7.0, 2.2) + o(9.0, 17.0, 2.2),
    "lupa" to o(11.0, 11.0, 6.5) + "M16,16l5,5",
    "wifi" to "M2.500,9c6,-5 13,-5 19,0M6,13c4,-3 8,-3 12,0M9.500,16.500c2,-1 3,-1 5,0M12,20h0.010",
    "datos" to "M5,20v-4M10,20v-8M15,20V8M20,20V4", "sinred" to "M4,4l16,16M5,20v-4M10,20v-8M15,20v-2M20,15V4",
    "bateria" to "M3,8h15v8H3zM21,11v2", "rayo" to "M13,3L5,13h6l-1,8 8,-10h-6z",
    "musica" to "M9,18V5l11,-2v13" + o(6.5, 18.0, 2.5) + o(17.5, 16.0, 2.5),
    "ant" to "M19,6l-9,6 9,6zM6,6v12", "sig" to "M5,6l9,6 -9,6zM18,6v12", "pausa" to "M8.500,6v12M15.500,6v12", "play" to "M8,5l11,7 -11,7z",
    "cerrar" to "M6,6l12,12M18,6L6,18", "grande" to "M6,6h12v12H6z", "mini" to "M6,17h12", "salir" to "M10,4H4v16h6M15,8l4,4 -4,4M9,12h10",
    "gota" to "M12,3c4,5 6,8 6,11a6,6 0 0,1 -12,0c0,-3 2,-6 6,-11z", "isla" to "M7,8h10a4,4 0 0,1 0,8H7a4,4 0 0,1 0,-8zM8,12h4M16,12h0.010",
    "barra" to "M3,5h18v14H3zM7,15.500h10", "apps" to "M4,4h6v6H4zM14,4h6v6h-6zM4,14h6v6H4zM14,14h6v6h-6z", "celular" to "M7,2h10v20H7zM11,18.500h2",
    "info" to o(12.0, 12.0, 8.5) + "M12,11v5M12,8h0.010", "disco" to "M4,5h16v14H4zM4,14h16M16,17h0.010", "mas" to "M12,5v14M5,12h14",
    "bt" to "M7,7l10,10 -5,4V3l5,4L7,17", "luz" to "M8,3h8v4l-2,3v11h-4V10L8,7zM8,7h8M12,13v2", "luna" to "M20,14.500A8.500,8.500 0 1,1 9.500,4a7,7 0 0,0 10.500,10.500z",
    "sonido" to "M4,9v6h4l5,4V5L8,9zM16,9c1.500,2 1.500,4 0,6M18.500,6.500c3,4 3,7 0,11", "sol" to o(12.0, 12.0, 4.0) + "M12,2v2M12,20v2M2,12h2M20,12h2M5,5l1.500,1.500M17.500,17.500L19,19M5,19l1.500,-1.500M17.500,6.500L19,5",
    "mic" to "M9,5a3,3 0 0,1 6,0v6a3,3 0 0,1 -6,0zM5,11c0,9 14,9 14,0M12,18v3",
    "pc" to "M3.500,5h17v11h-17zM9,20h6M12,16v4", "qr" to "M4,4h6v6H4zM14,4h6v6h-6zM4,14h6v6H4zM14,14h2.500v2.500M20,14v6h-6M7,7h0.010M17,7h0.010M7,17h0.010",
    "archivo" to "M6,3h8l4,4v14H6zM14,3v4h4M9,13h6M9,17h4", "volver" to "M14.500,5l-7,7 7,7",
    "ventana" to "M4,5h16v14H4zM4,9h16", "fijar" to "M8,3h8l-1,7 3,3H6l3,-3zM12,13v8", "ok" to "M5,12l5,5 9,-10",
)
private val HECHOS = HashMap<String, Path>()

@Composable
fun Icono(n: String, tam: Dp = 20.dp, color: Color = Color.White, m: Modifier = Modifier) {
    val p = remember(n) { HECHOS.getOrPut(n) { PathParser().parsePathString(TRAZOS.getValue(n)).toPath() } }
    Canvas(m.size(tam)) { scale(size.width / 24f, Offset.Zero) { drawPath(p, color, style = Stroke(1.9f, cap = StrokeCap.Round, join = StrokeJoin.Round)) } }
}

@Composable
fun Ficha(n: String, color: Color, tam: Dp = 26.dp) = Box(Modifier.size(tam).clip(RoundedCornerShape(27))
    .background(Brush.verticalGradient(listOf(lerp(color, Color.White, .3f), color))), Alignment.Center) { Icono(n, tam * .56f) }

/** El logo. [vueltas] hace correr la ola: en cualquier número entero queda quieta en su sitio. */
@Composable
fun Logo(tam: Dp, vueltas: Float = 0f) {
    val p = remember { Path() }
    Canvas(Modifier.size(tam).clip(RoundedCornerShape(31))) {
        val f = vueltas * 6.2831855f
        drawRect(Color(0xFFD9432F))
        scale(size.width / 48f, Offset.Zero) {
            p.rewind(); p.moveTo(0f, 48f); for (i in 0..32) { val x = i * 1.5f; p.lineTo(x, 30f - 9.4f * kotlin.math.sin(x * .1309f + f)) }; p.lineTo(48f, 48f); p.close(); drawPath(p, Color(0xFF7D2440))
            p.rewind(); for (i in 0..34) { val y = 25f - 9.4f * kotlin.math.sin(i * .1848f + f); if (i == 0) p.moveTo(7f, y) else p.lineTo(7f + i, y) }; drawPath(p, Color(0xFFFFF3E6), style = Stroke(5f, cap = StrokeCap.Round, join = StrokeJoin.Round))
        }
    }
}

/** Achica apenas la pieza mientras está apretada y la suelta con un rebote corto. */
@Composable
fun Modifier.rebote(i: MutableInteractionSource, a: Float = .92f): Modifier {
    val apretado by i.collectIsPressedAsState()
    val k by animateFloatAsState(if (apretado) a else 1f, spring(.5f, if (apretado) 1400f else 500f), label = "rebote")
    return graphicsLayer { scaleX = k; scaleY = k }
}

@Composable
fun Modifier.toque(dice: String? = null, rebota: Boolean = true, f: () -> Unit): Modifier {
    val i = remember { MutableInteractionSource() }
    return then(if (rebota) Modifier.rebote(i) else Modifier).clickable(i, null, role = Role.Button, onClick = f).then(if (dice != null) Modifier.semantics { contentDescription = dice } else Modifier)
}

/** Recibe los toques para que no pasen a lo que hay detrás. */
fun Modifier.tapa() = pointerInput(Unit) { detectTapGestures {} }

@Composable
fun Redondo(n: String, dice: String, tam: Dp = 36.dp, tinte: Color = CLARO, f: () -> Unit) =
    Box(Modifier.size(44.dp).toque(dice, f = f), Alignment.Center) { Box(Modifier.size(tam).vidrio(tam / 2, tinte), Alignment.Center) { Icono(n, tam * .48f) } }

@Composable
fun Boton(t: String, tinte: Color = CLARO, m: Modifier = Modifier, f: () -> Unit) =
    Box(m.heightIn(min = 40.dp).toque(null, f = f).vidrio(13.dp, tinte).padding(horizontal = 15.dp, vertical = 9.dp), Alignment.Center) { Txt(t, peso = 600) }

@Composable
fun Interruptor(on: Boolean, acento: Color, dice: String, f: (Boolean) -> Unit) {
    val x by animateDpAsState(if (on) 21.dp else 3.dp, spring(.6f, 600f), label = "x"); val c by animateColorAsState(if (on) acento else Color(0x3DFFFFFF), label = "c")
    Box(Modifier.size(56.dp, 40.dp).toque("$dice: ${if (on) "activado" else "apagado"}") { f(!on) }, Alignment.Center) {
        Box(Modifier.size(46.dp, 28.dp).clip(CircleShape).background(c)) {
            Box(Modifier.offset(x, 3.dp).size(22.dp).clip(CircleShape).background(Brush.verticalGradient(listOf(Color.White, Color(0xCCFFFFFF)))))
        }
    }
}

/** Selector con una pastilla de vidrio que se desliza hasta la opción elegida. */
@Composable
fun Elegir(l: List<String>, i: Int, f: (Int) -> Unit) = BoxWithConstraints(Modifier.fillMaxWidth().height(46.dp).clip(RoundedCornerShape(14.dp)).background(Color(0x33000000)).padding(4.dp)) {
    val w = maxWidth / l.size; val x by animateDpAsState(w * i, spring(.72f, 500f), label = "elegido")
    Box(Modifier.offset { IntOffset(x.roundToPx(), 0) }.width(w).fillMaxHeight().padding(horizontal = 2.dp).vidrio(11.dp, ELEGIDO))
    Row { l.forEachIndexed { n, t -> Box(Modifier.width(w).fillMaxHeight().toque { f(n) }, Alignment.Center) { Txt(t, peso = if (n == i) 600 else 500) } } }
}
