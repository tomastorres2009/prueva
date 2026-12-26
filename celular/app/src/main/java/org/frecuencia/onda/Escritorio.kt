package org.frecuencia.onda

import android.content.Intent
import android.speech.RecognizerIntent
import android.text.format.DateFormat
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.compose.BackHandler
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInParent
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.roundToInt

@Composable
fun Escritorio(e: Estado, arranque: Boolean = true, alSalir: () -> Unit, listo: () -> Unit = {}) {
    val c = LocalContext.current
    var inicio by remember { mutableStateOf(arranque) }
    var cajon by remember { mutableStateOf(false) }
    var ajustes by remember { mutableStateOf(false) }; var minimo by remember { mutableStateOf(false) }
    var control by remember { mutableStateOf(false) }; var pc by remember { mutableStateOf(false) }; var pcMinimo by remember { mutableStateOf(false) }
    var isla by remember { mutableStateOf(false) }; var preguntar by remember { mutableStateOf(false) }
    var hora by remember { mutableStateOf("") }; var fecha by remember { mutableStateOf("") }
    LaunchedEffect(e.enPantalla) {
        while (e.enPantalla) {
            val d = Date(); val es = Locale("es")
            hora = SimpleDateFormat(if (DateFormat.is24HourFormat(c)) "HH:mm" else "h:mm", es).format(d)
            fecha = SimpleDateFormat("EEEE d 'de' MMMM", es).format(d).replaceFirstChar { it.uppercase() }
            e.refrescar(); delay(5000)
        }
    }
    LaunchedEffect(e.cambioApps) { if (e.cambioApps > 0) { e.apps = withContext(Dispatchers.Default) { e.leerApps() }; e.barraInicial() } }
    LaunchedEffect(e.fps, e.enPantalla) {
        if (!e.fps || !e.enPantalla) return@LaunchedEffect
        var t0 = withFrameNanos { it }; var n = 0
        while (true) { val t = withFrameNanos { it }; n++; if (t - t0 >= 1_000_000_000L) { e.cuadros = n * 1e9f / (t - t0); n = 0; t0 = t } }
    }
    LaunchedEffect(Unit) { if (inicio) { delay(1700); inicio = false }; listo() }
    LaunchedEffect(e.responde) { e.responde?.let { delay(if (e.habla) 2000L else 2200L + it.length * 55); withTimeoutOrNull(20_000) { while (e.porHablar || e.ola == Ola.HABLA) delay(150) }; e.responde = null } }   // no se guarda a mitad de la frase
    // De a una ventana adelante: la otra baja a la barra
    val irAjustes = { cajon = false; control = false; isla = false; ajustes = true; minimo = false; if (pc) pcMinimo = true }
    val irPc = { cajon = false; control = false; isla = false; pc = true; pcMinimo = false; if (ajustes) minimo = true }
    val pedir = { t: String -> isla = false; when (e.pide(t)) { "ajustes" -> irAjustes(); "pc" -> irPc(); "inicio" -> cajon = true; "salir" -> preguntar = true } }
    // Primero oye la isla misma; si el celular no deja o la persona no da el micrófono, sale el dictado de siempre.
    val oido = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { r -> r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()?.let(pedir) }
    val dictado = { runCatching { oido.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM).putExtra(RecognizerIntent.EXTRA_LANGUAGE, "es-CO").putExtra(RecognizerIntent.EXTRA_PROMPT, "Dime")) }.onFailure { isla = true; e.decir("No encontré el dictado. Escríbeme") }; Unit }
    val micro = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { si -> if (si) e.oir(pedir, dictado) else dictado() }
    val escuchar = { control = false; cajon = false; isla = false; when { !e.puedeOir() -> dictado(); c.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED -> e.oir(pedir, dictado); else -> micro.launch(android.Manifest.permission.RECORD_AUDIO) } }
    BackHandler { when { e.enPc != null -> e.enPc = null; e.ola == Ola.OYE || e.ola == Ola.PIENSA -> e.dejarDeOir(); preguntar -> preguntar = false; control -> control = false; isla -> isla = false; cajon -> cajon = false; pc && !pcMinimo -> pc = false; ajustes && !minimo -> ajustes = false; else -> preguntar = true } }

    // Al salir, el escritorio se achica y se apaga antes de cerrar
    var yendose by remember { mutableStateOf(false) }
    val salida by animateFloatAsState(if (yendose) 0f else 1f, tween(320, easing = FastOutSlowInEasing), label = "salida") { if (yendose) alSalir() }
    val salirSuave = { preguntar = false; yendose = true }
    // El teclado, apaisado, se lleva más de media pantalla
    val alTeclado = WindowInsets.ime.getBottom(LocalDensity.current); val aire = with(LocalDensity.current) { 12.dp.toPx() }
    val sube by animateFloatAsState(if (alTeclado > 0 && Escribiendo.abajo > 0f) (Escribiendo.abajo + aire - (Trasfondo.pantalla.height - alTeclado)).coerceAtLeast(0f) else 0f, spring(.9f, 500f), label = "sube")
    val lejos by animateFloatAsState(if (cajon || preguntar) 1f else 0f, spring(.9f, 260f), label = "lejos")
    Box(Modifier.fillMaxSize().background(Color.Black).graphicsLayer { alpha = salida; scaleX = .9f + .1f * salida; scaleY = scaleX }) {
        Box(Modifier.fillMaxSize().graphicsLayer { scaleX = if (e.ligeras) 1f else 1f + .045f * lejos; scaleY = scaleX }) { FondoVivo(e) }
        // Tocar cualquier lugar vacío cierra lo que esté abierto: primero la isla o el cajón, después la ventana
        Box(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { if (isla || cajon || control) { isla = false; cajon = false; control = false } else { if (!minimo) ajustes = false; if (!pcMinimo) pc = false } } }
            .pointerInput(Unit) { var t = 0f; detectVerticalDragGestures(onDragStart = { t = 0f }, onDragEnd = { if (t < -60.dp.toPx()) cajon = true else if (t > 60.dp.toPx()) { cajon = false; if (!minimo) ajustes = false; if (!pcMinimo) pc = false } }) { _, d -> t += d } })
        val seguro = Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(horizontal = 16.dp)
        Box(seguro.graphicsLayer { translationY = -sube; Escribiendo.sube = sube }) {
            if (e.fps) Txt("${e.cuadros.roundToInt()} FPS", Modifier.padding(top = 13.dp).align(Alignment.TopEnd), peso = 600)
            val tapados by animateFloatAsState(if (isla || e.ola != Ola.QUIETA || e.responde != null) 1f else 0f, spring(.9f, 420f), label = "tapados")   // la isla grande les cae encima: se apartan en vez de quedar cortados
            if (e.verPendientes) Pendientes(e, Modifier.padding(start = 196.dp, top = 58.dp).width(236.dp).graphicsLayer { alpha = 1f - tapados; scaleX = 1f - .06f * tapados; scaleY = scaleX }, puede = !(isla || cajon || control || preguntar || ajustes && !minimo || pc && !pcMinimo))   // detrás de otra cosa no se lleva el teclado
            Column(Modifier.padding(top = 58.dp).width(184.dp), Arrangement.spacedBy(12.dp)) {
                Column(Modifier.fillMaxWidth().vidrio(24.dp, sombra = 8.dp).padding(18.dp, 14.dp)) { Txt(fecha.substringBefore(" de "), tam = 14.sp, color = SUAVE); Txt(hora, tam = 46.sp, peso = 600) }
                Column(Modifier.fillMaxWidth().vidrio(24.dp, sombra = 8.dp).padding(18.dp, 13.dp), Arrangement.spacedBy(8.dp)) {
                    val (u, t) = remember(e.enPantalla) { e.espacio() }
                    Txt("Tu celular", peso = 600); Medida("Batería", e.bateria / 100f, "${e.bateria} %", e.acento); Medida("Espacio", u / t, "${u.roundToInt()} GB", e.acento)
                }
            }
        }
        Box(Modifier.fillMaxSize().graphicsLayer { translationY = -sube }) {
        Ventana(ajustes, minimo, "Ajustes", "ajustes", Color(0xFF6C6A7C), { ajustes = false }, { minimo = true }) { Ajustes(e, salirSuave, irPc = irPc) }
        Ventana(pc, pcMinimo, "Mi PC", "pc", Color(0xFF2F73C4), { pc = false }, { pcMinimo = true }) { MiPc(e, { leerCodigo(c, e::abrirPc) { e.avisoPc = it } }, e::abrirPc) }
        }
        AnimatedVisibility(cajon, enter = fadeIn(tween(180)) + slideInVertically(spring(.78f, 380f)) { it / 3 } + scaleIn(spring(.78f, 380f), .9f, TransformOrigin(.5f, 1f)),
            exit = fadeOut(tween(170)) + slideOutVertically(tween(210, easing = FastOutLinearInEasing)) { it / 3 } + scaleOut(tween(210), .92f, TransformOrigin(.5f, 1f))) { Cajon(e, seguro, alTeclado) { cajon = false } }
        Barra(e, cajon, ajustes, !minimo, pc, !pcMinimo, Modifier.align(Alignment.BottomCenter), { isla = false; control = false; cajon = !cajon }, hora, { isla = false; cajon = false; control = !control },
            { if (ajustes && !minimo) minimo = true else irAjustes() }) { if (pc && !pcMinimo) pcMinimo = true else irPc() }
        AnimatedVisibility(control, Modifier.align(Alignment.BottomEnd).windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(end = 12.dp, bottom = 74.dp), enter = fadeIn(tween(150)) + scaleIn(spring(.74f, 460f), .8f, TransformOrigin(1f, 1f)), exit = fadeOut(tween(130)) + scaleOut(tween(170), .88f, TransformOrigin(1f, 1f))) {
            Control(e, Modifier, irAjustes) { control = false; preguntar = true }
        }
        if (!(cajon && alTeclado > 0)) Isla(e, isla, fecha, Modifier.align(Alignment.TopCenter), pedir, escuchar, { control = false; if (e.ola == Ola.OYE || e.ola == Ola.PIENSA) e.dejarDeOir() else if (e.responde != null) { e.callar(); e.responde = null } else isla = !isla }, { isla = false; preguntar = true }, irAjustes)
        AnimatedVisibility(preguntar, enter = fadeIn(tween(160)), exit = fadeOut(tween(160))) {
            Box(Modifier.fillMaxSize().background(Color(0x66000000)).toque(rebota = false) { preguntar = false }, Alignment.Center) {
                Column(Modifier.animateEnterExit(scaleIn(spring(.68f, 420f), .8f), scaleOut(tween(150), .9f)).width(360.dp).tapa().vidrio(28.dp, VENTANA, 16.dp).padding(22.dp), Arrangement.spacedBy(6.dp)) {
                    Txt("¿Salir de Onda?", tam = 21.sp, peso = 600); Txt("Tu celular vuelve a como estaba.", color = SUAVE, lineas = 2)
                    Row(Modifier.padding(top = 10.dp).fillMaxWidth(), Arrangement.spacedBy(10.dp)) { Boton("Seguir aquí", m = Modifier.weight(1f)) { preguntar = false }; Boton("Salir", e.acento.copy(alpha = .8f), Modifier.weight(1f), salirSuave) }
                }
            }
        }
        AnimatedContent(e.enPc, transitionSpec = { (fadeIn(tween(220)) + scaleIn(spring(.85f, 340f), .92f)) togetherWith (fadeOut(tween(180)) + scaleOut(tween(200), .94f)) }, label = "pc") { u -> if (u != null) PantallaPc(u, e) { e.enPc = null } else Spacer(Modifier) }
        AnimatedVisibility(inicio, enter = EnterTransition.None, exit = fadeOut(tween(520)) + scaleOut(tween(520, easing = FastOutSlowInEasing), 1.25f)) {
            val a = remember { Animatable(0f) }; LaunchedEffect(Unit) { a.animateTo(1f, tween(1500, easing = FastOutSlowInEasing)) }
            Column(Modifier.fillMaxSize().background(Color(0xFF1C0D17)).toque("Iniciando Onda", false) { inicio = false }, Arrangement.Center, Alignment.CenterHorizontally) {
                Logo(88.dp, if (e.ligeras) 0f else a.value * 2); Spacer(Modifier.height(18.dp)); Txt("Onda", tam = 28.sp, peso = 600); Spacer(Modifier.height(20.dp))
                Box(Modifier.size(150.dp, 5.dp).clip(CircleShape).background(Color(0x26FFFFFF))) { Box(Modifier.fillMaxHeight().fillMaxWidth(a.value).background(e.acento)) }
            }
        }
    }
}

@Composable
fun Medida(n: String, v: Float, t: String, color: Color) = Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
    Row { Txt(n, Modifier.weight(1f), 13.sp, color = SUAVE); Txt(t, tam = 13.sp, peso = 600) }
    Box(Modifier.fillMaxWidth().height(5.dp).clip(CircleShape).background(Color(0x40FFFFFF))) { Box(Modifier.fillMaxHeight().fillMaxWidth(v.coerceIn(0f, 1f)).clip(CircleShape).background(color)) }
}

/**
 * Ventana de Onda. Nace desde la barra, se arrastra con impulso, vuela a la barra al minimizar y se cierra achicándose.
 * Las animaciones van en graphicsLayer: mueven la capa ya dibujada, sin recalcular el contenido en cada cuadro.
 */
@Composable
fun Ventana(abierta: Boolean, minimo: Boolean, titulo: String, icono: String, color: Color, cerrar: () -> Unit, bajar: () -> Unit, dentro: @Composable () -> Unit) {
    val v = remember { Animatable(0f) } // 0 escondida, 1 a la vista
    var existe by remember { mutableStateOf(false) }; var volando by remember { mutableStateOf(true) }
    LaunchedEffect(abierta, minimo) {
        if (abierta && !minimo) { existe = true; volando = true; v.animateTo(1f, spring(.76f, 340f)) }
        else if (existe) { volando = minimo && abierta; v.animateTo(0f, tween(if (volando) 260 else 190, easing = FastOutSlowInEasing)); if (!abierta) existe = false }
    }
    if (!existe) return
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val d = LocalDensity.current; val tarea = rememberCoroutineScope()
        val w = minOf(maxWidth - 40.dp, 730.dp); val h = maxHeight - 122.dp
        var grande by remember { mutableStateOf(false) }
        val g by animateFloatAsState(if (grande) 1f else 0f, spring(.85f, 420f), label = "grande")
        val an = with(d) { maxWidth.toPx() }; val al = with(d) { maxHeight.toPx() }; val wp = with(d) { w.toPx() }; val hp = with(d) { h.toPx() }; val borde = with(d) { 90.dp.toPx() }
        val pos = remember { Animatable(Offset((an - wp) / 2, with(d) { 52.dp.toPx() }), Offset.VectorConverter) }
        pos.updateBounds(Offset(borde - wp, 0f), Offset(an - borde, al - borde * 1.2f))
        val margen = 44.dp * g
        Column(Modifier.offset { IntOffset((pos.value.x * (1 - g)).roundToInt(), (pos.value.y * (1 - g)).roundToInt()) }.size(w + (maxWidth - w) * g.coerceIn(0f, 1f), h + (maxHeight - h) * g.coerceIn(0f, 1f))
            .graphicsLayer {
                val t = v.value; alpha = (t * 1.6f).coerceIn(0f, 1f)
                if (volando) { scaleX = .22f + .78f * t; scaleY = .14f + .86f * t; transformOrigin = TransformOrigin(.5f, 1f); translationY = (1 - t) * (al - pos.value.y - hp - 20f) * (1 - g); translationX = (1 - t) * (an / 2 - pos.value.x - wp / 2) * (1 - g) }
                else { scaleX = .88f + .12f * t; scaleY = scaleX }
            }.then(if (minimo && v.value < .05f) Modifier.clearAndSetSemantics { } else Modifier).tapa().vidrio(26.dp * (1 - g).coerceIn(0f, 1f), VENTANA, 14.dp)) {
            Row(Modifier.fillMaxWidth().height(46.dp)
                .pointerInput(Unit) { detectTapGestures(onDoubleTap = { grande = !grande }) }
                .pointerInput(grande) {
                    if (!grande) { val vel = VelocityTracker()
                        detectDragGestures(onDragStart = { vel.resetTracking() }, onDragEnd = { val u = vel.calculateVelocity(); tarea.launch { pos.animateDecay(Offset(u.x, u.y) * .55f, exponentialDecay(2.6f)) } }) { p, k ->
                            p.consume(); vel.addPosition(p.uptimeMillis, pos.value + p.position); tarea.launch { pos.snapTo(pos.value + k) } } }
                }.padding(start = 14.dp + margen * .7f, end = 8.dp + margen * .5f), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
                Ficha(icono, color); Txt(titulo, Modifier.weight(1f), 15.sp, 600)
                Redondo("mini", "Minimizar", 30.dp, f = bajar); Redondo("grande", if (grande) "Achicar" else "Agrandar", 30.dp) { grande = !grande }; Redondo("cerrar", "Cerrar", 30.dp, f = cerrar)
            }
            Box(Modifier.weight(1f).padding(horizontal = margen * .75f).padding(bottom = 76.dp * g.coerceIn(0f, 1f))) { dentro() }
        }
    }
}

/** Barra completa, como la de la PC: apps al centro, internet y hora a la derecha. Al deslizar el dedo, los íconos crecen y al soltar se abre el elegido. */
@Composable
private fun Barra(e: Estado, cajon: Boolean, ajustes: Boolean, visible: Boolean, pc: Boolean, pcVisible: Boolean, m: Modifier, abrirCajon: () -> Unit, hora: String, abrirControl: () -> Unit, abrirAjustes: () -> Unit, abrirPc: () -> Unit) {
    val t = listOf(36, 42, 46)[e.tamBarra].dp; val vista = LocalView.current
    val fijas = e.barra.toList().mapNotNull { id -> e.apps.find { it.id == id } }
    var dedo by remember { mutableStateOf<Offset?>(null) }; var ultimo by remember { mutableFloatStateOf(0f) }; val centros = remember { mutableStateMapOf<String, Float>() }
    val fuerza by animateFloatAsState(if (dedo != null) 1f else 0f, spring(.7f, 600f), label = "crece")
    val paso = with(LocalDensity.current) { (t + 9.dp).toPx() }; val lejos = with(LocalDensity.current) { 70.dp.toPx() }
    fun elegida() = dedo?.takeIf { it.y > -lejos }?.let { d -> fijas.minByOrNull { kotlin.math.abs((centros[it.id] ?: -9999f) - d.x) }?.takeIf { kotlin.math.abs((centros[it.id] ?: -9999f) - d.x) < paso * .7f } }
    Box(m.windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(horizontal = 10.dp).padding(bottom = 8.dp).fillMaxWidth().height(58.dp).tapa()) {
        Box(Modifier.fillMaxSize().vidrio(25.dp, Color(0x4D3A2A58), 10.dp))
        Row(Modifier.align(if (fijas.size > 5) Alignment.CenterStart else Alignment.Center).padding(start = if (fijas.size > 5) 10.dp else 0.dp).pointerInput(fijas, e.crece, e.ligeras) {
            if (e.crece && !e.ligeras) detectHorizontalDragGestures(onDragStart = { dedo = it; ultimo = it.x }, onDragCancel = { dedo = null }, onDragEnd = { val a = elegida(); dedo = null; a?.let { e.abrir(it, vista = vista) } }) { p, _ -> p.consume(); dedo = p.position; ultimo = p.position.x }
        }, Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
            Box(Modifier.size(t).toque("Cajón de aplicaciones", f = abrirCajon).vidrio(t * .27f, if (cajon) ELEGIDO else CLARO), Alignment.Center) { Icono("cajon", t * .55f) }
            fijas.forEach { a -> Box(Modifier.size(t).onGloballyPositioned { centros[a.id] = it.positionInParent().x + it.size.width / 2f }.graphicsLayer {
                val d = ((centros[a.id] ?: 0f) - ultimo) / (paso * 1.5f); val k = 1f + .55f * fuerza * kotlin.math.exp(-d * d); scaleX = k; scaleY = k; transformOrigin = TransformOrigin(.5f, 1f) }) { IconoApp(a, e, Modifier.fillMaxSize()) } }
            EnBarra("Mi PC", "pc", Color(0xFF2F73C4), t, pc, pcVisible, abrirPc)
            EnBarra("Ajustes", "ajustes", Color(0xFF6C6A7C), t, ajustes, visible, abrirAjustes)
        }
        Row(Modifier.align(Alignment.CenterEnd).fillMaxHeight().toque("Centro de control", f = abrirControl).padding(horizontal = 14.dp), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
            Icono(when (e.red) { "Wifi" -> "wifi"; "Sin conexión" -> "sinred"; else -> "datos" }, 17.dp); Icono(if (e.cargando) "rayo" else "bateria", 17.dp)
            Column(horizontalAlignment = Alignment.End) { Txt(hora, tam = 13.sp, peso = 600); Txt("${e.bateria} %", tam = 11.sp, peso = 500) }
        }
        elegida()?.let { a -> val x = centros[a.id]; if (x != null) Box(Modifier.align(Alignment.TopCenter).offset(y = (-68).dp).vidrio(12.dp, Color(0xB3140C22)).padding(13.dp, 6.dp)) { Txt(a.nombre, tam = 13.sp, peso = 600) } }
    }
}

/** Lo propio de Onda en la barra, con la raya que dice si está abierto. */
@Composable
private fun EnBarra(n: String, icono: String, color: Color, t: androidx.compose.ui.unit.Dp, abierta: Boolean, visible: Boolean, f: () -> Unit) = Box(contentAlignment = Alignment.BottomCenter) {
    Box(Modifier.toque(n, f = f)) { Ficha(icono, color, t) }
    val raya by animateDpAsState(if (!abierta) 0.dp else if (visible) 14.dp else 6.dp, spring(.6f, 500f), label = "raya")
    if (raya > 0.dp) Box(Modifier.offset(y = 5.dp).size(raya, 3.dp).clip(CircleShape).background(Color.White))
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun IconoApp(a: App, e: Estado, m: Modifier, alAbrir: () -> Unit = {}, alMantener: (() -> Unit)? = null) {
    val i = remember { MutableInteractionSource() }; val vista = LocalView.current; var lugar by remember { mutableStateOf<Rect?>(null) }
    Image(a.icono, null, m.onGloballyPositioned { lugar = it.boundsInWindow() }.rebote(i, .84f)
        .combinedClickable(i, null, onLongClick = alMantener ?: { e.abrir(a, true) }) { e.abrir(a, vista = vista, desde = lugar); alAbrir() }.semantics { contentDescription = a.nombre })
}

@Composable
private fun Cajon(e: Estado, zona: Modifier, teclado: Int, cerrar: () -> Unit) {
    val apretado = teclado > 0; val bajo = with(LocalDensity.current) { teclado.toDp() }; val arriba by animateDpAsState(if (apretado) 6.dp else 50.dp, spring(.9f, 500f), label = "arriba")
    var q by remember { mutableStateOf("") }; var g by remember { mutableIntStateOf(0) }; var menu by remember { mutableStateOf<App?>(null) }
    val foco = LocalFocusManager.current
    val l = remember(q, g, e.apps) { val b = plano(q); val otro = comoEnLaPc(b, e.apps); e.apps.filter { if (q.isNotBlank()) plano(it.nombre).contains(b) || it === otro else g == 0 || it.grupo == GRUPOS[g] } }
    Box(zona, Alignment.TopCenter) {
        Column(Modifier.padding(top = arriba, bottom = if (apretado) bajo + 5.dp else 76.dp).widthIn(max = 740.dp).fillMaxSize().pointerInput(Unit) { detectTapGestures { menu = null; foco.clearFocus() } }.vidrio(if (apretado) 26.dp else 32.dp, if (apretado) VENTANA else Color(0x70141230), 14.dp).padding(if (apretado) 10.dp else 18.dp, if (apretado) 8.dp else 14.dp, if (apretado) 10.dp else 18.dp, 0.dp)) {
            Row(Modifier.fillMaxWidth().height(42.dp).vidrio(21.dp, CLARO).padding(horizontal = 14.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
                Icono("lupa", 19.dp)
                Box(Modifier.weight(1f), Alignment.CenterStart) {
                    if (q.isEmpty()) Txt("Buscar apps o en Google", tam = 15.sp, color = SUAVE)
                    BasicTextField(q, { q = it }, Modifier.fillMaxWidth().semantics { contentDescription = "Buscar apps o en Google" }, singleLine = true, textStyle = TextStyle(Color.White, 15.sp, fontFamily = ONEST), cursorBrush = SolidColor(Color.White),
                        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search), keyboardActions = KeyboardActions { foco.clearFocus(); if (q.isNotBlank()) { if (l.size == 1) e.abrir(l[0]) else e.buscarEnGoogle(q.trim()); cerrar() } })
                }
                if (q.isNotEmpty()) Redondo("cerrar", "Borrar búsqueda", 26.dp) { q = "" }
            }
            if (apretado) { Spacer(Modifier.height(7.dp)); Row(Modifier.fillMaxSize().horizontalScroll(rememberScrollState()), Arrangement.spacedBy(4.dp)) {   // con el teclado abierto, lo que se encontró va en una fila a la vista
                l.take(20).forEach { a -> Column(Modifier.width(78.dp).padding(top = 2.dp), Arrangement.spacedBy(3.dp), Alignment.CenterHorizontally) { IconoApp(a, e, Modifier.size(46.dp), cerrar) { foco.clearFocus(); menu = a }; Txt(a.nombre, tam = 12.sp, peso = 500, centro = true) } }
                if (q.isNotBlank()) Column(Modifier.width(78.dp).padding(top = 2.dp).toque("Buscar “${q.trim()}” en Google") { e.buscarEnGoogle(q.trim()); cerrar() }, Arrangement.spacedBy(3.dp), Alignment.CenterHorizontally) { Ficha("lupa", e.acento, 46.dp); Txt("En Google", tam = 12.sp, peso = 500, centro = true) }
            }; return@Column }
            Spacer(Modifier.height(10.dp))
            if (q.isBlank()) Row(Modifier.horizontalScroll(rememberScrollState()), Arrangement.spacedBy(7.dp)) {
                GRUPOS.forEachIndexed { i, n -> Box(Modifier.height(38.dp).toque { g = i; menu = null }.vidrio(12.dp, if (i == g) ELEGIDO else CLARO).padding(horizontal = 14.dp), Alignment.Center) { Txt(n, peso = if (i == g) 600 else 500) } }
            } else Boton("Buscar “${q.trim()}” en Google", e.acento.copy(alpha = .75f)) { e.buscarEnGoogle(q.trim()); cerrar() }
            Spacer(Modifier.height(8.dp))
            var ultimo by remember { mutableStateOf<App?>(null) }; menu?.let { ultimo = it }
            AnimatedVisibility(menu != null, enter = expandVertically(spring(.8f, 420f)) + fadeIn(), exit = shrinkVertically(tween(180)) + fadeOut(tween(120))) { ultimo?.let { a -> Column {
                Row(Modifier.fillMaxWidth().vidrio(18.dp, TARJETA).padding(12.dp, 7.dp), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
                    Image(a.icono, null, Modifier.size(32.dp)); Txt(a.nombre, Modifier.weight(1f), peso = 600)
                    Boton("Abrir en ventana") { e.abrir(a, true); cerrar() }; Boton(if (a.id in e.barra) "Quitar de la barra" else "Poner en la barra") { e.fijar(a); menu = null }
                }
                Spacer(Modifier.height(8.dp))
            } } }
            if (l.isEmpty()) Txt(if (e.apps.isEmpty()) "Buscando tus apps" else "No hay apps aquí.", Modifier.padding(6.dp, 14.dp), color = SUAVE)
            LazyVerticalGrid(GridCells.Adaptive(82.dp), Modifier.fillMaxSize(), contentPadding = PaddingValues(bottom = 14.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                items(l, key = { it.id }) { a ->
                    Column(Modifier.animateItem(tween(180), spring(.8f, 420f), tween(110)).fillMaxWidth().padding(top = 4.dp), Arrangement.spacedBy(6.dp), Alignment.CenterHorizontally) {
                        IconoApp(a, e, Modifier.size(52.dp), cerrar) { menu = a }; Txt(a.nombre, Modifier.padding(horizontal = 3.dp), 13.sp, 500, centro = true)
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun Isla(e: Estado, abierta: Boolean, fecha: String, m: Modifier, pedir: (String) -> Unit, escuchar: () -> Unit, tocar: () -> Unit, mantener: () -> Unit, irAjustes: () -> Unit) {
    val musica = e.islaMusica && e.cancion != null; val dice = e.responde
    var enchufe by remember { mutableStateOf(false) }; var antes by remember { mutableStateOf(e.cargando) }
    LaunchedEffect(e.cargando) { if (e.cargando && !antes) { enchufe = true; antes = true; delay(3000); enchufe = false }; antes = e.cargando }
    val poca = e.bateria in 1..15 && !e.cargando
    val oye = e.ola == Ola.OYE || e.ola == Ola.PIENSA
    val que = when { oye -> "oye"; abierta -> if (musica) "sonando" else "esparki"; dice != null -> "dice"; enchufe -> "carga"; poca -> "poca"; musica -> "musica"; else -> "quieta" }
    val (an, al) = when (que) { "sonando" -> 390 to 150; "esparki" -> 430 to 158; "oye" -> 400 to 172; "dice" -> 400 to 78; "quieta" -> 156 to 36; else -> 230 to 36 }
    val w by animateDpAsState(an.dp, spring(.72f, 420f), label = "ancho"); val h by animateDpAsState(al.dp, spring(.76f, 420f), label = "alto")
    Box(m.padding(top = 7.dp).size(w, h).combinedClickable(remember { MutableInteractionSource() }, null, onClickLabel = "Abrir la isla", onLongClickLabel = "Salir de Onda", onLongClick = mantener, onClick = tocar)
        .vidrio(if (h > 44.dp) 30.dp else 18.dp, if (h > 44.dp) Color(0x9E181230) else TARJETA, 10.dp)) {
        AnimatedContent(que, transitionSpec = { fadeIn(tween(160, 60)) togetherWith fadeOut(tween(90)) }, label = "isla") { q ->
            val chica = Modifier.fillMaxSize().padding(start = 7.dp, end = 14.dp)
            when (q) {
                "dice" -> { var ultimo by remember { mutableStateOf("") }; dice?.let { ultimo = it }
                    Row(Modifier.fillMaxSize().padding(start = 16.dp, end = 20.dp), Arrangement.spacedBy(16.dp), Alignment.CenterVertically) { Esfera(50.dp, ola = if (e.ola == Ola.HABLA) Ola.HABLA else Ola.QUIETA, ligera = e.ligeras, nivel = e::nivel); Txt(ultimo, Modifier.weight(1f), 15.sp, 500, lineas = 3) } }
                "oye" -> { var ultima by remember { mutableStateOf(Ola.OYE) }; if (oye) ultima = e.ola
                    Column(Modifier.fillMaxSize().padding(18.dp, 14.dp), Arrangement.SpaceBetween, Alignment.CenterHorizontally) { Esfera(74.dp, ola = ultima, ligera = e.ligeras, nivel = e::nivel)
                        Txt(e.dictado.replaceFirstChar { it.uppercase() }.ifEmpty { if (ultima == Ola.OYE) "Te escucho" else "Entendiendo" }, tam = 16.sp, peso = 600, centro = true, lineas = 2); Txt("Toca la isla para cancelar", tam = 12.sp, color = SUAVE) } }
                "carga" -> Row(chica, Arrangement.spacedBy(9.dp), Alignment.CenterVertically) { Ficha("rayo", Color(0xFF3F9A5B), 24.dp); Txt("Cargando", Modifier.weight(1f), 13.sp, 500); Txt("${e.bateria} %", tam = 13.sp, peso = 600) }
                "poca" -> Row(chica, Arrangement.spacedBy(9.dp), Alignment.CenterVertically) { Ficha("bateria", Color(0xFFC9302C), 24.dp); Txt("Queda poca batería", Modifier.weight(1f), 13.sp, 500); Txt("${e.bateria} %", tam = 13.sp, peso = 600) }
                "musica" -> Row(chica, Arrangement.spacedBy(9.dp), Alignment.CenterVertically) { Tapa(e, 24); Txt(e.cancion.orEmpty(), Modifier.weight(1f), 13.sp, 500); Onditas(e.sonando && !e.ligeras, e.acento) }
                "sonando" -> Column(Modifier.fillMaxSize().padding(18.dp, 14.dp), Arrangement.SpaceBetween) {
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) { Tapa(e, 50); Column(Modifier.weight(1f)) { Txt(e.cancion.orEmpty(), tam = 16.sp, peso = 600); Txt(e.artista, color = SUAVE) }; Onditas(e.sonando && !e.ligeras, e.acento) }
                    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(22.dp, Alignment.CenterHorizontally)) { Redondo("ant", "Anterior", 40.dp) { e.musica(-1) }; Redondo(if (e.sonando) "pausa" else "play", if (e.sonando) "Pausar" else "Reproducir", 40.dp) { e.musica(0) }; Redondo("sig", "Siguiente", 40.dp) { e.musica(1) }; Redondo("mic", "Hablar con Esparki", 40.dp, e.acento.copy(alpha = .85f), escuchar) }
                }
                "esparki" -> { var t by remember { mutableStateOf("") }; val foco = LocalFocusManager.current
                    Column(Modifier.fillMaxSize().padding(16.dp, 13.dp), Arrangement.SpaceBetween) {
                        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) { Esfera(44.dp, ola = if (e.ligeras) Ola.QUIETA else Ola.MECE); Column(Modifier.weight(1f)) { Txt("Dime qué necesitas", tam = 17.sp, peso = 600); Txt("Soy Esparki", tam = 13.sp, color = SUAVE) }; Redondo("mic", "Hablar con Esparki", 42.dp, e.acento.copy(alpha = .85f), escuchar) }
                        CampoTexto(t, { t = it.take(200) }, "Escríbeme: abre YouTube", Modifier.fillMaxWidth(), ImeAction.Send) { foco.clearFocus(); if (t.isNotBlank()) pedir(t); t = "" }
                        if (!e.permisoMusica) Box(Modifier.toque(f = irAjustes)) { Txt("Activar la música en la isla", tam = 13.sp, peso = 500) } else Txt("Mantén apretada la isla para salir", tam = 13.sp, color = SUAVE)
                    } }
                else -> Row(Modifier.fillMaxSize(), Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally), Alignment.CenterVertically) { Esfera(20.dp); Txt(fecha.substringBefore(" de ").replace(Regex("^(\\p{L}{3})\\p{L}*"), "$1") + " " + fecha.substringAfter(" de ").take(3), tam = 13.sp, peso = 500) }
            }
        }
    }
}

@Composable
private fun Tapa(e: Estado, t: Int) { val b = e.tapa; if (b != null) Image(b, null, Modifier.size(t.dp).clip(RoundedCornerShape(27))) else Ficha("musica", Color(0xFFC23A58), t.dp) }

@Composable
private fun Onditas(on: Boolean, color: Color) = Row(Modifier.height(20.dp), Arrangement.spacedBy(3.dp), Alignment.CenterVertically) {
    if (on) { val t = rememberInfiniteTransition(label = "ondas"); listOf(420, 560, 380, 500).forEach { d -> val v by t.animateFloat(.25f, 1f, infiniteRepeatable(tween(d), RepeatMode.Reverse), label = "o"); Box(Modifier.size(3.dp, 20.dp), Alignment.Center) { Box(Modifier.fillMaxWidth().fillMaxHeight(v).clip(CircleShape).background(color)) } } }
    else repeat(4) { Box(Modifier.size(3.dp, 5.dp).clip(CircleShape).background(SUAVE).alpha(.8f)) }
}
