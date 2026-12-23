package org.frecuencia.onda

import android.text.format.DateFormat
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalView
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
    BackHandler { when { preguntar -> preguntar = false; isla -> isla = false; cajon -> cajon = false; ajustes && !minimo -> ajustes = false; else -> preguntar = true } }

    // Al salir, el escritorio se achica y se apaga antes de cerrar
    var yendose by remember { mutableStateOf(false) }
    val salida by animateFloatAsState(if (yendose) 0f else 1f, tween(320, easing = FastOutSlowInEasing), label = "salida") { if (yendose) alSalir() }
    val salirSuave = { preguntar = false; yendose = true }
    val lejos by animateFloatAsState(if (cajon || preguntar) 1f else 0f, spring(.9f, 260f), label = "lejos")
    Box(Modifier.fillMaxSize().background(Color.Black).graphicsLayer { alpha = salida; scaleX = .9f + .1f * salida; scaleY = scaleX }) {
        Box(Modifier.fillMaxSize().graphicsLayer { scaleX = 1f + .045f * lejos; scaleY = scaleX }) { FondoVivo(e) }
        // Tocar cualquier lugar vacío cierra lo que esté abierto: primero la isla o el cajón, después la ventana
        Box(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { if (isla || cajon) { isla = false; cajon = false } else ajustes = false } }
            .pointerInput(Unit) { var t = 0f; detectVerticalDragGestures(onDragStart = { t = 0f }, onDragEnd = { if (t < -60.dp.toPx()) cajon = true else if (t > 60.dp.toPx()) { cajon = false; ajustes = false } }) { _, d -> t += d } })
        val seguro = Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(horizontal = 16.dp)
        Box(seguro) {
            Row(Modifier.padding(top = 13.dp).align(Alignment.TopStart), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) { Logo(20.dp); Txt("Onda", peso = 600) }
            Row(Modifier.padding(top = 13.dp).align(Alignment.TopEnd).semantics(mergeDescendants = true) {}, Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
                if (e.fps) Txt("${e.cuadros.roundToInt()} FPS", peso = 600)
                Icono(when (e.red) { "Wifi" -> "wifi"; "Sin conexión" -> "sinred"; else -> "datos" }, 18.dp); Icono(if (e.cargando) "rayo" else "bateria", 18.dp); Txt("${e.bateria} %", peso = 600); Txt(hora, peso = 600)
            }
            Column(Modifier.padding(top = 58.dp).width(184.dp), Arrangement.spacedBy(12.dp)) {
                Column(Modifier.fillMaxWidth().vidrio(24.dp, sombra = 8.dp).padding(18.dp, 14.dp)) { Txt(fecha.substringBefore(" de "), tam = 14.sp, color = SUAVE); Txt(hora, tam = 46.sp, peso = 600) }
                Column(Modifier.fillMaxWidth().vidrio(24.dp, sombra = 8.dp).padding(18.dp, 13.dp), Arrangement.spacedBy(8.dp)) {
                    val (u, t) = remember(e.enPantalla) { e.espacio() }
                    Txt("Tu celular", peso = 600); Medida("Batería", e.bateria / 100f, "${e.bateria} %", e.acento); Medida("Espacio", u / t, "${u.roundToInt()} GB", e.acento)
                }
            }
        }
        Ventana(ajustes, minimo, "Ajustes", "ajustes", Color(0xFF6C6A7C), { ajustes = false }, { minimo = true }) { Ajustes(e, salirSuave) }
        AnimatedVisibility(cajon, enter = fadeIn(tween(180)) + slideInVertically(spring(.78f, 380f)) { it / 3 } + scaleIn(spring(.78f, 380f), .9f, TransformOrigin(.5f, 1f)),
            exit = fadeOut(tween(170)) + slideOutVertically(tween(210, easing = FastOutLinearInEasing)) { it / 3 } + scaleOut(tween(210), .92f, TransformOrigin(.5f, 1f))) { Cajon(e, seguro) { cajon = false } }
        Barra(e, cajon, ajustes, !minimo, Modifier.align(Alignment.BottomCenter), { isla = false; cajon = !cajon }) {
            cajon = false; if (!ajustes) { ajustes = true; minimo = false } else minimo = !minimo
        }
        Isla(e, isla, hora, fecha, Modifier.align(Alignment.TopCenter), { isla = !isla }, { isla = false; preguntar = true }, { isla = false; cajon = false; ajustes = true; minimo = false })
        AnimatedVisibility(preguntar, enter = fadeIn(tween(160)), exit = fadeOut(tween(160))) {
            Box(Modifier.fillMaxSize().background(Color(0x66000000)).toque(rebota = false) { preguntar = false }, Alignment.Center) {
                Column(Modifier.animateEnterExit(scaleIn(spring(.68f, 420f), .8f), scaleOut(tween(150), .9f)).width(360.dp).tapa().vidrio(28.dp, VENTANA, 16.dp).padding(22.dp), Arrangement.spacedBy(6.dp)) {
                    Txt("¿Salir de Onda?", tam = 21.sp, peso = 600); Txt("Tu celular vuelve a como estaba.", color = SUAVE, lineas = 2)
                    Row(Modifier.padding(top = 10.dp).fillMaxWidth(), Arrangement.spacedBy(10.dp)) { Boton("Seguir acá", m = Modifier.weight(1f)) { preguntar = false }; Boton("Salir", e.acento.copy(alpha = .8f), Modifier.weight(1f), salirSuave) }
                }
            }
        }
        AnimatedVisibility(inicio, enter = EnterTransition.None, exit = fadeOut(tween(520)) + scaleOut(tween(520, easing = FastOutSlowInEasing), 1.25f)) {
            val a = remember { Animatable(0f) }; LaunchedEffect(Unit) { a.animateTo(1f, tween(1500, easing = FastOutSlowInEasing)) }
            Column(Modifier.fillMaxSize().background(Color(0xFF1C0D17)).toque("Iniciando Onda", false) { inicio = false }, Arrangement.Center, Alignment.CenterHorizontally) {
                Logo(88.dp); Spacer(Modifier.height(18.dp)); Txt("Onda", tam = 28.sp, peso = 600); Spacer(Modifier.height(20.dp))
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
            }.tapa().vidrio(26.dp * (1 - g).coerceIn(0f, 1f), VENTANA, 14.dp)) {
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

@Composable
private fun Barra(e: Estado, cajon: Boolean, ajustes: Boolean, visible: Boolean, m: Modifier, abrirCajon: () -> Unit, abrirAjustes: () -> Unit) {
    val t = listOf(38, 44, 50)[e.tamBarra].dp
    Row(m.padding(bottom = 9.dp).tapa().animateContentSize(spring(.75f, 420f)).vidrio(25.dp, Color(0x4D3A2A58), 10.dp).padding(10.dp, 7.dp), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
        Box(Modifier.size(t).toque("Cajón de aplicaciones", f = abrirCajon).vidrio(t * .27f, if (cajon) ELEGIDO else CLARO), Alignment.Center) { Icono("cajon", t * .55f) }
        e.barra.toList().mapNotNull { id -> e.apps.find { it.id == id } }.forEach { a -> IconoApp(a, e, Modifier.size(t)) }
        Box(contentAlignment = Alignment.BottomCenter) {
            Box(Modifier.toque("Ajustes", f = abrirAjustes)) { Ficha("ajustes", Color(0xFF6C6A7C), t) }
            val raya by animateDpAsState(if (!ajustes) 0.dp else if (visible) 14.dp else 6.dp, spring(.6f, 500f), label = "raya")
            if (raya > 0.dp) Box(Modifier.offset(y = 5.dp).size(raya, 3.dp).clip(CircleShape).background(Color.White))
        }
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun IconoApp(a: App, e: Estado, m: Modifier, alAbrir: () -> Unit = {}, alMantener: (() -> Unit)? = null) {
    val i = remember { MutableInteractionSource() }; val vista = LocalView.current; var lugar by remember { mutableStateOf<Rect?>(null) }
    Image(a.icono, null, m.onGloballyPositioned { lugar = it.boundsInWindow() }.rebote(i, .84f)
        .combinedClickable(i, null, onLongClick = alMantener ?: { e.abrir(a, true) }) { e.abrir(a, vista = vista, desde = lugar); alAbrir() }.semantics { contentDescription = a.nombre })
}

@Composable
private fun Cajon(e: Estado, zona: Modifier, cerrar: () -> Unit) {
    var q by remember { mutableStateOf("") }; var g by remember { mutableIntStateOf(0) }; var menu by remember { mutableStateOf<App?>(null) }
    val foco = LocalFocusManager.current
    val l = remember(q, g, e.apps) { e.apps.filter { if (q.isNotBlank()) it.nombre.contains(q.trim(), true) else g == 0 || it.grupo == GRUPOS[g] } }
    Box(zona, Alignment.TopCenter) {
        Column(Modifier.padding(top = 50.dp, bottom = 76.dp).widthIn(max = 740.dp).fillMaxSize().pointerInput(Unit) { detectTapGestures { menu = null; foco.clearFocus() } }.vidrio(32.dp, Color(0x70141230), 14.dp).padding(18.dp, 14.dp, 18.dp, 0.dp)) {
            Row(Modifier.fillMaxWidth().height(42.dp).vidrio(21.dp, CLARO).padding(horizontal = 14.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
                Icono("lupa", 19.dp)
                Box(Modifier.weight(1f), Alignment.CenterStart) {
                    if (q.isEmpty()) Txt("Buscar apps o en Google", tam = 15.sp, color = SUAVE)
                    BasicTextField(q, { q = it }, Modifier.fillMaxWidth().semantics { contentDescription = "Buscar apps o en Google" }, singleLine = true, textStyle = TextStyle(Color.White, 15.sp, fontFamily = ONEST), cursorBrush = SolidColor(Color.White),
                        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search), keyboardActions = KeyboardActions { foco.clearFocus(); if (q.isNotBlank()) { if (l.size == 1) e.abrir(l[0]) else e.buscarEnGoogle(q.trim()); cerrar() } })
                }
                if (q.isNotEmpty()) Redondo("cerrar", "Borrar búsqueda", 26.dp) { q = "" }
            }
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
            if (l.isEmpty()) Txt(if (e.apps.isEmpty()) "Buscando tus apps" else "No hay apps acá.", Modifier.padding(6.dp, 14.dp), color = SUAVE)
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
private fun Isla(e: Estado, abierta: Boolean, hora: String, fecha: String, m: Modifier, tocar: () -> Unit, mantener: () -> Unit, irAjustes: () -> Unit) {
    val musica = e.islaMusica && e.cancion != null
    var enchufe by remember { mutableStateOf(false) }; var antes by remember { mutableStateOf(e.cargando) }
    LaunchedEffect(e.cargando) { if (e.cargando && !antes) { enchufe = true; antes = true; delay(3000); enchufe = false }; antes = e.cargando }
    val w by animateDpAsState(if (abierta) 390.dp else 230.dp, spring(.72f, 420f), label = "ancho")
    val h by animateDpAsState(if (abierta) (if (musica) 196.dp else 128.dp) else 36.dp, spring(.76f, 420f), label = "alto")
    Box(m.padding(top = 7.dp).size(w, h).combinedClickable(remember { MutableInteractionSource() }, null, onClickLabel = "Abrir la isla", onLongClickLabel = "Salir de Onda", onLongClick = mantener, onClick = tocar)
        .vidrio(if (abierta) 32.dp else 18.dp, Color(0x9E0A0818), 10.dp)) {
        AnimatedContent(Triple(abierta, enchufe, musica), transitionSpec = { fadeIn(tween(160, 60)) togetherWith fadeOut(tween(90)) }, label = "isla") { (ab, en, mu) ->
            if (!ab) Row(Modifier.fillMaxSize().padding(start = 7.dp, end = 14.dp), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
                when {
                    en -> { Ficha("rayo", Color(0xFF3F9A5B), 24.dp); Txt("Cargando", Modifier.weight(1f), 13.sp, 500); Txt("${e.bateria} %", tam = 13.sp, peso = 600) }
                    mu -> { Tapa(e, 24); Txt(e.cancion.orEmpty(), Modifier.weight(1f), 13.sp, 500); Onditas(e.sonando, e.acento) }
                    else -> { Ficha(if (e.cargando) "rayo" else "bateria", if (e.bateria in 1..20 && !e.cargando) Color(0xFFC9302C) else Color(0xFF3F9A5B), 24.dp); Txt(if (e.cargando) "Cargando" else "Batería", Modifier.weight(1f), 13.sp, 500); Txt("${e.bateria} %", tam = 13.sp, peso = 600) }
                }
            } else Column(Modifier.fillMaxSize().padding(18.dp, 14.dp), Arrangement.SpaceBetween) {
                if (mu) {
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) { Tapa(e, 50); Column(Modifier.weight(1f)) { Txt(e.cancion.orEmpty(), tam = 16.sp, peso = 600); Txt(e.artista, color = SUAVE) }; Onditas(e.sonando, e.acento) }
                    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(22.dp, Alignment.CenterHorizontally)) { Redondo("ant", "Anterior", 40.dp) { e.musica(-1) }; Redondo(if (e.sonando) "pausa" else "play", if (e.sonando) "Pausar" else "Reproducir", 40.dp) { e.musica(0) }; Redondo("sig", "Siguiente", 40.dp) { e.musica(1) } }
                } else Row(verticalAlignment = Alignment.CenterVertically) { Column(Modifier.weight(1f)) { Txt(hora, tam = 24.sp, peso = 600); Txt(fecha, color = SUAVE) }; Txt("${e.bateria} % ${if (e.cargando) "cargando" else ""}", peso = 600) }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { if (!e.permisoMusica && !mu) Boton("Activar música", m = Modifier.weight(1f), f = irAjustes) else Boton("Ajustes", m = Modifier.weight(1f), f = irAjustes); Boton("Salir de Onda", m = Modifier.weight(1f), f = mantener) }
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
