package org.frecuencia.onda

import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.*
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val SECCIONES = listOf(Triple("Apariencia", "gota", 0xFFA8407F), Triple("Barra", "barra", 0xFF2F73C4), Triple("Isla y Esparki", "isla", 0xFF4A4658), Triple("Apps", "apps", 0xFF1787A8), Triple("Modo PC", "celular", 0xFFC9661A), Triple("Acerca de", "info", 0xFF50505E))

@Composable
private fun Tarjeta(t: String, d: @Composable ColumnScope.() -> Unit) = Column(Modifier.fillMaxWidth().padding(bottom = 11.dp).vidrio(19.dp).padding(15.dp, 11.dp), Arrangement.spacedBy(4.dp)) { Txt(t, Modifier.padding(bottom = 4.dp), 15.sp, 600); d() }

@Composable
private fun Fila(t: String, s: String = "", d: @Composable () -> Unit) = Row(Modifier.fillMaxWidth().heightIn(min = 44.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
    Column(Modifier.weight(1f)) { Txt(t, lineas = 2); if (s.isNotEmpty()) Txt(s, tam = 13.sp, color = SUAVE, lineas = 3) }; d()
}

@Composable
private fun Llave(t: String, v: Boolean, e: Estado, s: String = "", f: (Boolean) -> Unit) = Fila(t, s) { Interruptor(v, e.acento, t, f) }

@Composable
fun Ajustes(e: Estado, alSalir: () -> Unit, inicial: Int = 0, irPc: () -> Unit = {}) {
    var i by remember { mutableIntStateOf(inicial) }
    Row(Modifier.fillMaxSize().padding(8.dp, 0.dp, 8.dp, 8.dp)) {
        Column(Modifier.width(188.dp).fillMaxHeight().vidrio(20.dp, Color(0x73201638)).padding(7.dp).verticalScroll(rememberScrollState())) {
            Box {
                val y by animateDpAsState(34.dp * i, spring(.74f, 480f), label = "seccion")
                Box(Modifier.offset { IntOffset(0, y.roundToPx()) }.fillMaxWidth().height(34.dp).vidrio(12.dp, ELEGIDO))
                Column { SECCIONES.forEachIndexed { n, (t, ic, c) ->
                    Row(Modifier.fillMaxWidth().height(34.dp).toque { i = n }.padding(horizontal = 8.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { Ficha(ic, Color(c), 23.dp); Txt(t, peso = if (n == i) 600 else 500) }
                } }
            }
        }
        AnimatedContent(i, Modifier.weight(1f).fillMaxHeight().clipToBounds(), transitionSpec = {
            val s = if (targetState > initialState) 1 else -1
            (slideInVertically(spring(.85f, 420f)) { it / 7 * s } + fadeIn(tween(190, 40))) togetherWith (slideOutVertically(tween(150)) { -it / 9 * s } + fadeOut(tween(110)))
        }, label = "secciones") { i ->
        Column(Modifier.fillMaxSize().padding(start = 12.dp, end = 4.dp).verticalScroll(rememberScrollState())) {
            when (i) {
                0 -> {
                    val elegir = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { u -> u?.let(e::ponerPropio) }
                    Tarjeta("Fondo") {
                        Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                            ESCENAS.forEach { s -> Column(Modifier.weight(1f).toque { e.ponerFondo(s.id) }, Arrangement.spacedBy(5.dp), Alignment.CenterHorizontally) {
                                Image(painterResource(s.foto), null, Modifier.fillMaxWidth().height(58.dp).clip(RoundedCornerShape(13.dp)).then(if (e.fondo == s.id) Modifier.border(2.dp, Color.White, RoundedCornerShape(13.dp)) else Modifier), contentScale = ContentScale.Crop); Txt(s.nombre, tam = 13.sp) } }
                            Column(Modifier.weight(1f).toque { if (e.fondo != "propio" && e.fondoPropio.isNotEmpty()) e.ponerFondo("propio") else elegir.launch(arrayOf("video/*", "image/*")) }, Arrangement.spacedBy(5.dp), Alignment.CenterHorizontally) {
                                Box(Modifier.fillMaxWidth().height(58.dp).vidrio(13.dp, if (e.fondo == "propio") ELEGIDO else CLARO), Alignment.Center) { Icono("mas") }; Txt("El mío", tam = 13.sp) }
                        }
                        Fila("Mi video o foto") { Boton("Elegir") { elegir.launch(arrayOf("video/*", "image/*")) } }
                        Llave("Fondo en video", e.video, e, f = e::ponerVideo); Llave("Pausar con poca batería", e.pausaBateria, e, "Desde el 20 % muestra una imagen fija", e::ponerPausa)
                    }
                    Tarjeta("Vidrio") { Elegir(listOf("Liviano", "Completo"), if (e.vidrioCompleto) 1 else 0) { e.ponerCompleto(it == 1) }
                        Txt(when { Build.VERSION.SDK_INT < 33 -> "La curva de los bordes necesita Android 13."; e.vidrioCompleto -> "Los paneles siguen el movimiento del video. Gasta más batería."; else -> "Curva el fondo en los bordes y sigue el video más despacio." }, Modifier.padding(top = 4.dp), 13.sp, color = SUAVE, lineas = 2) }
                    Tarjeta("Animaciones") { Elegir(listOf("Completas", "Ligeras"), if (e.ligeras) 1 else 0) { e.ponerLigeras(it == 1) }
                        Txt(if (e.ligeras) "Foto fija y menos movimiento. Más batería y fluidez." else "Video, vidrio vivo y dock que crece.", Modifier.padding(top = 4.dp), 13.sp, color = SUAVE, lineas = 2) }
                    Tarjeta("Pantalla de inicio") { Llave("Mostrar pendientes", e.verPendientes, e, f = e::ponerVerPendientes)
                        if (e.brilloPuesto) Fila("Brillo propio de Onda") { Boton("Usar el del celular") { e.brilloDelCelular() } } }
                    Tarjeta("Color principal") { Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) { COLORES.forEachIndexed { n, (t, c) -> Box(Modifier.size(44.dp).toque(t) { e.ponerColor(n) }, Alignment.Center) { Box(Modifier.size(32.dp).clip(CircleShape).background(c).then(if (n == e.color) Modifier.border(3.dp, Color.White, CircleShape) else Modifier)) } } } }
                }
                1 -> { Tarjeta("Tamaño de los íconos") { Elegir(listOf("Chico", "Mediano", "Grande"), e.tamBarra, e::ponerTam) }
                    Tarjeta("Movimiento") { Llave("Crecer al deslizar", e.crece, e, "Desliza el dedo por la barra y suelta para abrir", e::ponerCrece) }
                    Tarjeta("Apps en la barra") {
                        if (e.barra.isEmpty()) Txt("Todavía no hay ninguna.", color = SUAVE)
                        e.barra.toList().mapNotNull { id -> e.apps.find { it.id == id } }.forEach { a -> Row(Modifier.fillMaxWidth().height(48.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { Image(a.icono, null, Modifier.size(30.dp)); Txt(a.nombre, Modifier.weight(1f)); Boton("Quitar") { e.fijar(a) } } }
                        Txt("Para sumar una, mantenla apretada en el cajón. Entran hasta 8.", Modifier.padding(top = 4.dp), 13.sp, color = SUAVE, lineas = 2) } }
                2 -> { Tarjeta("Esparki") { Llave("Contestar con voz", e.habla, e, f = e::ponerHabla)
                        Fila("Micrófono", "Se usa solo cuando tocas el botón. Lo entiende el servicio de voz de tu celular, y Onda no guarda el audio.") {}
                        Txt("Prueba con: abre WhatsApp, sube el volumen, prende la linterna, conecta con mi PC, alarma a las 6 de la mañana, anota comprar pan, pon Gmail en la barra.", Modifier.padding(bottom = 4.dp), 13.sp, color = SUAVE, lineas = 4) }
                    Tarjeta("Música") { Llave("Mostrar lo que suena", e.islaMusica, e, f = e::ponerIslaMusica)
                        Fila("Permiso para ver la música", if (e.permisoMusica) "Listo" else "Android lo llama Acceso a notificaciones. Onda no lee tus avisos.") { if (!e.permisoMusica) Boton("Activar") { e.ajusteAndroid(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS) } }
                        if (!e.permisoMusica) Fila("¿Aparece bloqueado?", "Abre la información de Onda, toca los tres puntos y elige Permitir ajustes restringidos.") { Boton("Abrir") { e.ajusteAndroid(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, true) } } }
                    Tarjeta("Gestos") { Fila("Tocarla", "Abre a Esparki o la música") {}; Fila("Mantenerla apretada", "Pregunta si quieres salir de Onda") {} } }
                3 -> { Tarjeta("Al abrir una app") { Llave("Abrir en ventana (en prueba)", e.flotar, e, "Si HyperOS no lo permite, se abre completa", e::ponerFlotar) }
                    Tarjeta("Para volver a Onda") { Fila("Aviso para volver", "Queda arriba mientras usas otra app") { Boton("Permisos") { e.ajusteAndroid(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, true) } }; Txt("También puedes usar el gesto de atrás o abrir Onda de nuevo.", tam = 13.sp, color = SUAVE, lineas = 2) } }
                4 -> { Tarjeta("Mi PC") { Fila("Conectar con tu PC", "Verla, manejarla o pasarle archivos con un código") { Boton("Abrir") { irPc() } } }
                    Row(Modifier.fillMaxWidth().padding(bottom = 11.dp).vidrio(19.dp).padding(15.dp, 13.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Ficha("salir", Color(0xFFD9432F), 40.dp); Column(Modifier.weight(1f)) { Txt("Salir de Onda", tam = 16.sp, peso = 600); Txt("Tu celular vuelve a como estaba", tam = 13.sp, color = SUAVE) }; Boton("Salir", e.acento.copy(alpha = .85f), f = alSalir) }
                    Tarjeta("Uso") { Llave("Mantener la pantalla encendida", e.despierta, e, f = e::ponerDespierta); Llave("Mostrar los FPS", e.fps, e, "Sirve para medir si va fluido", e::ponerFps) } }
                else -> { Row(Modifier.fillMaxWidth().padding(bottom = 11.dp).vidrio(19.dp).padding(15.dp), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) { Logo(54.dp); Column { Txt("Onda ${e.version}", tam = 20.sp, peso = 600); Txt("Creado por Tomás Torres. Nombre y logo provisorios.", tam = 13.sp, color = SUAVE, lineas = 2) } }
                    Tarjeta("Lo nuevo de la 0.21") { listOf("La ola de Esparki se mueve con tu voz y con la suya", "Te escucha en la isla y va mostrando lo que entiende", "Mi PC: mira y maneja tu PC, y pásale archivos, leyendo su código").forEach { Txt(it, Modifier.padding(vertical = 3.dp), color = SUAVE, lineas = 2) } }
                    val (u, t) = remember { e.espacio() }
                    Tarjeta("Tu celular") { listOf("Modelo" to "${Build.MANUFACTURER} ${Build.MODEL}", "Android" to Build.VERSION.RELEASE, "Memoria RAM" to e.ram(), "Espacio usado" to "%.0f de %.0f GB".format(u, t), "Apps" to "${e.apps.size}").forEach { (a, b) -> Fila(a) { Txt(b, color = SUAVE) } } } }
            }
        }
        }
    }
}
