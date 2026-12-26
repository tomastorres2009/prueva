package org.frecuencia.onda

import android.provider.Settings
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.horizontalDrag
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Barra gruesa que se arrastra, como las del centro de control. */
@Composable
fun Deslizador(n: String, dice: String, v: Float, f: (Float) -> Unit) {
    val cambia by rememberUpdatedState(f)
    BoxWithConstraints(Modifier.fillMaxWidth().height(40.dp).clip(RoundedCornerShape(14.dp)).background(Color(0x33FFFFFF))
        .semantics { contentDescription = dice; progressBarRangeInfo = ProgressBarRangeInfo(v, 0f..1f); setProgress { cambia(it.coerceIn(0f, 1f)); true } }
        .pointerInput(Unit) { awaitEachGesture { val d = awaitFirstDown(); cambia((d.position.x / size.width).coerceIn(0f, 1f)); horizontalDrag(d.id) { it.consume(); cambia((it.position.x / size.width).coerceIn(0f, 1f)) } } }, Alignment.CenterStart) {
        Box(Modifier.fillMaxHeight().width(maxWidth * v).background(Color(0xE6FFFFFF)))
        Icono(n, 21.dp, if (v > .14f) Color(0xFF4A2A55) else Color.White, Modifier.padding(start = 14.dp))
    }
}

@Composable
private fun Mando(n: String, t: String, on: Boolean, acento: Color, m: Modifier, f: () -> Unit) = Column(m.toque(f = f).semantics(mergeDescendants = true) { stateDescription = if (on) "activado" else "apagado" }, Arrangement.spacedBy(3.dp), Alignment.CenterHorizontally) {
    Box(Modifier.size(42.dp).then(if (on) Modifier.clip(CircleShape).background(acento) else Modifier.vidrio(21.dp, CLARO)), Alignment.Center) { Icono(n, 20.dp) }; Txt(t, tam = 12.sp, peso = 500)
}

/** Centro de control. Android no deja que una app apague el wifi o el Bluetooth: esos dos abren su panel. */
@Composable
fun Control(e: Estado, m: Modifier, irAjustes: () -> Unit, salir: () -> Unit) = Column(m.width(296.dp).tapa().vidrio(28.dp, VENTANA, 16.dp).padding(14.dp), Arrangement.spacedBy(9.dp)) {
    Row { Mando(if (e.red == "Sin conexión") "sinred" else "wifi", if (e.red == "Sin conexión") "Internet" else e.red, e.red != "Sin conexión", e.acento, Modifier.weight(1f)) { e.ajusteAndroid(Settings.Panel.ACTION_INTERNET_CONNECTIVITY) }
        Mando("bt", "Bluetooth", false, e.acento, Modifier.weight(1f)) { e.ajusteAndroid(Settings.ACTION_BLUETOOTH_SETTINGS) }
        Mando("luz", "Linterna", e.linterna, e.acento, Modifier.weight(1f)) { e.ponerLinterna(!e.linterna) } }
    Row { Mando("luna", "No molestar", e.calla, e.acento, Modifier.weight(1f)) { e.ponerCalla(!e.calla) }
        Mando("celular", "Sin apagarse", e.despierta, e.acento, Modifier.weight(1f)) { e.ponerDespierta(!e.despierta) }
        Mando("gota", "Video", e.video, e.acento, Modifier.weight(1f)) { e.ponerVideo(!e.video) } }
    Deslizador("sonido", "Volumen", e.volumen, e::ponerVolumen)
    Deslizador("sol", "Brillo en Onda", e.brillo, e::ponerBrillo)
    Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) { Boton("Ajustes", m = Modifier.weight(1f), f = irAjustes); Boton("Salir", m = Modifier.weight(1f), f = salir) }
}

/** Hasta dónde llega el campo en el que se está escribiendo. El escritorio sube lo justo para que el teclado no lo tape. */
object Escribiendo {
    var abajo by mutableFloatStateOf(0f); private set
    var sube = 0f   // lo que ya subió el escritorio, para medir cada campo como si estuviera quieto
    private var quien: Any? = null
    fun entra(q: Any, hasta: Float) { quien = q; abajo = hasta }
    // Al pasar de un campo a otro, el que pierde el foco puede avisar después del que lo gana: solo suelta si todavía es el suyo
    fun sale(q: Any) { if (quien === q) { quien = null; abajo = 0f } }
}

@Composable
fun CampoTexto(v: String, cambia: (String) -> Unit, pista: String, m: Modifier = Modifier, accion: ImeAction = ImeAction.Done, enlace: Boolean = false, puede: Boolean = true, listo: () -> Unit) { var reposo by remember { mutableFloatStateOf(0f) }; var aqui by remember { mutableStateOf(false) }; val yo = remember { Any() }
    DisposableEffect(Unit) { onDispose { Escribiendo.sale(yo) } }
    Box(m.height(40.dp).onGloballyPositioned { if (!aqui) reposo = it.boundsInRoot().bottom + Escribiendo.sube }.onFocusChanged { if (it.hasFocus != aqui) { aqui = it.hasFocus; if (aqui) Escribiendo.entra(yo, reposo) else Escribiendo.sale(yo) } }.vidrio(20.dp, CLARO).padding(horizontal = 15.dp), Alignment.CenterStart) {
    if (v.isEmpty()) Txt(pista, tam = 14.sp, color = SUAVE)
    BasicTextField(v, cambia, Modifier.fillMaxWidth().semantics { contentDescription = pista }, enabled = puede, singleLine = true, textStyle = TextStyle(Color.White, 14.sp, fontFamily = ONEST), cursorBrush = SolidColor(Color.White),
        keyboardOptions = KeyboardOptions(imeAction = accion, keyboardType = if (enlace) KeyboardType.Uri else KeyboardType.Text, autoCorrectEnabled = if (enlace) false else null), keyboardActions = KeyboardActions { listo() })
} }

/** Widget de pendientes: se tachan con un toque y se guardan en el celular. */
@Composable
fun Pendientes(e: Estado, m: Modifier, puede: Boolean = true) = Column(m.vidrio(24.dp, sombra = 8.dp).padding(16.dp, 12.dp)) {
    val foco = LocalFocusManager.current; var nuevo by remember { mutableStateOf("") }
    Row(Modifier.height(28.dp), verticalAlignment = Alignment.CenterVertically) { Txt("Pendientes", Modifier.weight(1f), peso = 600)
        if (e.pendientes.any { it.hecho }) Box(Modifier.toque { e.limpiarHechos() }.padding(6.dp, 4.dp)) { Txt("Limpiar", tam = 13.sp, peso = 500) } }
    if (e.pendientes.isEmpty()) Txt("Nada por hacer", Modifier.padding(vertical = 7.dp), 13.sp, color = SUAVE)
    e.pendientes.toList().sortedBy { it.hecho }.take(3).forEach { p ->
        Row(Modifier.fillMaxWidth().height(36.dp).toque { e.tachar(p) }.alpha(if (p.hecho) .72f else 1f).semantics(mergeDescendants = true) { stateDescription = if (p.hecho) "hecho" else "pendiente" }, Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            Box(Modifier.size(21.dp).then(if (p.hecho) Modifier.clip(RoundedCornerShape(7.dp)).background(e.acento) else Modifier.vidrio(7.dp, CLARO)), Alignment.Center) { if (p.hecho) Icono("ok", 14.dp) }; Txt(p.que, tam = 14.sp, peso = 500) } }
    Spacer(Modifier.height(5.dp))
    CampoTexto(nuevo, { nuevo = it.take(80) }, "Agregar algo", Modifier.fillMaxWidth(), puede = puede) { if (nuevo.isNotBlank()) e.anotar(nuevo.trim()); nuevo = ""; foco.clearFocus() }
}
