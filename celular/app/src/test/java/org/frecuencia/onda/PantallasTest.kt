package org.frecuencia.onda

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Bitmap
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.activity.ComponentActivity
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.*
import androidx.compose.ui.semantics.getOrNull
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "es-w870dp-h393dp-land-440dpi")
class PantallasTest {
    @get:Rule val r = createAndroidComposeRule<ComponentActivity>()
    private val c = ApplicationProvider.getApplicationContext<Context>()
    private var salio = 0

    private fun preparar(): Estado {
        val pm = shadowOf(c.packageManager)
        listOf("com.android.chrome" to "Chrome", "com.whatsapp" to "WhatsApp", "com.instagram.android" to "Instagram", "com.google.android.youtube" to "YouTube", "com.google.android.gm" to "Gmail", "com.a" to "Calculadora", "com.b" to "Cámara", "com.d" to "Notas", "com.e" to "Reloj", "com.f" to "Un nombre de aplicación muy largo").forEach { (p, n) ->
            val k = ComponentName(p, "$p.Uno"); pm.addActivityIfNotPresent(k); pm.addIntentFilterForActivity(k, IntentFilter(Intent.ACTION_MAIN).apply { addCategory(Intent.CATEGORY_LAUNCHER) })
            pm.getInternalMutablePackageInfo(p).apply { applicationInfo!!.nonLocalizedLabel = n; applicationInfo!!.icon = 0; activities!![0].nonLocalizedLabel = n }
        }
        val e = Estado(c); e.ponerVideo(false); e.entrar(); e.bateria = 44
        r.setContent { Escritorio(e, arranque = false, alSalir = { salio++ }) }
        val fin = System.currentTimeMillis() + 60000
        while ((Trasfondo.mapa == null || e.apps.isEmpty()) && System.currentTimeMillis() < fin) { r.mainClock.advanceTimeBy(100); Thread.sleep(50); shadowOf(android.os.Looper.getMainLooper()).idle() }
        return e
    }
    private fun paso(ms: Long = 600) { repeat(6) { shadowOf(android.os.Looper.getMainLooper()).idle(); androidx.compose.runtime.snapshots.Snapshot.sendApplyNotifications(); r.mainClock.advanceTimeBy(ms / 6) }; r.waitForIdle() }
    private fun foto(n: String) { paso(900); foto0(n) }
    private fun foto0(n: String) {
        r.runOnUiThread {
            val v = r.activity.window.decorView; val nodo = android.graphics.RenderNode("x").apply { setPosition(0, 0, v.width, v.height) }
            v.draw(nodo.beginRecording()); nodo.endRecording()
            android.media.ImageReader.newInstance(v.width, v.height, android.graphics.PixelFormat.RGBA_8888, 1).use { l ->
                android.graphics.HardwareRenderer().apply { setSurface(l.surface); setContentRoot(nodo); createRenderRequest().setWaitForPresent(true).syncAndDraw(); }
                l.acquireNextImage().use { m -> val pl = m.planes[0]; val w = pl.rowStride / pl.pixelStride
                    val b = Bitmap.createBitmap(w, v.height, Bitmap.Config.ARGB_8888).apply { copyPixelsFromBuffer(pl.buffer) }
                    File("/tmp/cap/$n.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }
            }
        }
    }

    @Test fun recorrido() {
        r.mainClock.autoAdvance = false
        val e = preparar(); foto("1"); val antes = Trasfondo.mapa; e.ponerFondo("lago"); paso(); Thread.sleep(4000); foto("1b"); assertNotSame("el vidrio usa el fondo nuevo", antes, Trasfondo.mapa); e.ponerFondo("atardecer"); paso(); Thread.sleep(4000); paso()
        assertEquals("la barra arranca con las apps conocidas", 5, e.barra.size)
        r.onNodeWithContentDescription("Cajón de aplicaciones").performClick(); foto("2")
        r.onNodeWithContentDescription("Buscar apps o en Google").performTextInput("rel"); foto("3")
        r.onNodeWithContentDescription("Reloj").assertExists(); r.onNodeWithContentDescription("Cámara").assertDoesNotExist()
        r.onNodeWithContentDescription("Reloj").performTouchInput { longClick() }; foto("4")
        r.onNodeWithText("Poner en la barra").performClick(); paso(); assertEquals(6, e.barra.size)
        r.onAllNodesWithContentDescription("Reloj")[0].performClick(); paso()
        assertEquals("com.e", shadowOf(c as android.app.Application).nextStartedActivity.component!!.packageName)
        r.onNodeWithContentDescription("Ajustes").performClick(); foto("5")
        listOf("Barra", "Isla y Esparki", "Apps", "Acerca de", "Modo PC").forEachIndexed { i, s -> r.onAllNodesWithText(s)[0].performClick(); foto("6$i") }
        e.cancion = "Marea alta"; e.artista = "Banda de ejemplo"; e.sonando = false; foto("7")
        r.onAllNodesWithText("Salir").onFirst().performClick(); paso(1200); assertEquals(1, salio)
    }
    @Test fun islaYSalir() {
        r.mainClock.autoAdvance = false
        val e = preparar(); e.cancion = "Marea alta"; e.artista = "Banda de ejemplo"; paso()
        r.onNodeWithText("Marea alta").performClick(); foto("8"); r.onNodeWithText("Banda de ejemplo").performClick(); paso()
        r.onNodeWithContentDescription("Centro de control").performClick(); foto("8b"); r.onNodeWithText("Salir").performClick(); foto("9")
        r.onNodeWithText("Seguir aquí").performClick(); paso(); assertEquals(0, salio)
    }
    @Test fun esparki() {
        r.mainClock.autoAdvance = false
        val e = preparar(); e.ponerHabla(false); e.anotar("Terminar la tarea"); e.anotar("Llamar a mamá"); e.tachar(e.pendientes[0]); foto("10")
        r.onNodeWithText("Llamar a mamá").performClick(); paso(); assertFalse(e.pendientes.any { it.hecho })
        r.onNode(hasClickAction() and SemanticsMatcher("isla") { it.config.getOrNull(androidx.compose.ui.semantics.SemanticsActions.OnClick)?.label == "Abrir la isla" }).performClick(); foto("11")
        r.onNodeWithContentDescription("Escríbeme: abre YouTube").performTextInput("abre wasap"); r.onNodeWithContentDescription("Escríbeme: abre YouTube").performImeAction(); paso()
        assertTrue(e.responde!!, e.responde!!.contains("No tienes") || e.responde!!.contains("WhatsApp"))
        e.pide("Oye Esparki, abre YouTube"); assertEquals("com.google.android.youtube", shadowOf(c as android.app.Application).nextStartedActivity.component!!.packageName)
        e.pide("pon la calculadora en la barra"); assertTrue("com.a/com.a.Uno" in e.barra)
        e.pide("recuérdame comprar pan"); assertEquals("Comprar pan", e.pendientes[0].que); foto("12")
        e.pide("volumen al 50"); assertEquals(.5f, e.volumen, .01f); assertEquals("ajustes", e.pide("abre los ajustes")); assertEquals("salir", e.pide("salir de onda"))
        e.ponerLigeras(true); assertFalse(e.videoActivo)
    }
    @Test fun soloSeAbreUnaPcDeLaCasa() {
        val k = "Ab3_-xY9kLmN0pQr"
        assertEquals("http://192.168.1.20:47801/$k/", enlaceDePc(" http://192.168.1.20:47801/$k/ ")); assertEquals("http://10.0.0.5:47801/$k/", enlaceDePc("http://10.0.0.5:47801/$k")); assertEquals("http://172.20.10.3:47800/$k", enlaceDePc("http://172.20.10.3:47800/$k"))
        listOf("https://www.google.com", "http://8.8.8.8:47801/$k/", "http://192.168.1.20:80/$k/", "http://192.168.1.20:47801/", "http://192.168.1.20:47801/$k/../x", "http://192.168.1.999:47801/$k/", "http://172.40.0.1:47801/$k/", "http://192.168.1.20:47801@malo.com/$k/", "javascript:alert(1)", "http://192.168.1.20:47801/$k/?x=1", "").forEach { assertNull(it, enlaceDePc(it)) }
        val b = "http://192.168.1.20:47801/$k/"; assertTrue(mismaPc(b, b + "v?123")); assertTrue(mismaPc(b, b)); assertFalse(mismaPc(b, "http://192.168.1.20:47801/otra/")); assertFalse(mismaPc(b, "http://192.168.1.20:47801/${k}x/")); assertFalse(mismaPc(b, "https://google.com/"))
        assertEquals("Canción de mañana.mp3", nombreDeBajada("attachment; filename*=UTF-8''Canci%C3%B3n%20de%20ma%C3%B1ana.mp3", b, null)); assertEquals("_.._x", nombreDeBajada("attachment; filename*=UTF-8''%2F..%2Fx", b, null)); assertEquals("apk", nombreDeBajada("attachment; filename*=UTF-8''.apk", b, null))
    }
    @Test fun miPc() {
        r.mainClock.autoAdvance = false; val e = preparar()
        r.onNodeWithContentDescription("Mi PC").performClick(); foto("20"); r.onNodeWithText("Leer el código de la PC").assertExists(); r.onNodeWithContentDescription("Agregar algo").assertIsNotEnabled()   // lo de atrás no recibe el teclado
        val x = Any(); val y = Any(); Escribiendo.entra(x, 500f); Escribiendo.entra(y, 700f); Escribiendo.sale(x); assertEquals(700f, Escribiendo.abajo, 0f); Escribiendo.sale(y); assertEquals(0f, Escribiendo.abajo, 0f)
        r.onNodeWithContentDescription("O pega aquí el enlace").performTextInput("https://www.google.com"); r.onNodeWithContentDescription("O pega aquí el enlace").performImeAction(); foto("21"); assertNull(e.enPc); r.onNodeWithText("Ese código no es de una PC con Onda en tu wifi.").assertExists()
        r.onNodeWithContentDescription("Ajustes").performClick(); paso(1200); r.onNodeWithText("Apariencia").assertExists(); r.onNodeWithText("Leer el código de la PC").assertDoesNotExist()   // de a una ventana
        assertEquals("pc", e.pide("conéctame a mi PC")); r.onNodeWithContentDescription("Mi PC").performClick(); paso(1200); r.onNodeWithText("Leer el código de la PC").assertExists()
        r.onNodeWithContentDescription("O pega aquí el enlace").performTextInput("http://192.168.1.20:47801/Ab3_-xY9kLmN0pQr/"); r.onNodeWithContentDescription("O pega aquí el enlace").performImeAction(); paso(1200); foto("22")
        assertEquals("http://192.168.1.20:47801/Ab3_-xY9kLmN0pQr/", e.enPc); r.onNodeWithContentDescription("Volver a Onda").performClick(); paso(1200); assertNull(e.enPc)
    }
    @Test fun buscaSinTildesYComoEnLaPc() {
        r.mainClock.autoAdvance = false; val e = preparar(); r.onNodeWithContentDescription("Cajón de aplicaciones").performClick(); paso()
        r.onNodeWithContentDescription("Buscar apps o en Google").performTextInput("camara"); paso(); r.onNodeWithContentDescription("Cámara").assertExists()
        r.onNodeWithContentDescription("Buscar apps o en Google").performTextReplacement("bloc de notas"); foto("23"); r.onNodeWithContentDescription("Notas").assertExists()
        assertEquals("Chrome", buscarApp("internet explorer", e.apps)!!.nombre); assertEquals("Gmail", buscarApp("el correo", e.apps)!!.nombre)
        r.onNodeWithContentDescription("Cajón de aplicaciones").performClick(); paso(); r.onNodeWithContentDescription("Centro de control").performClick(); foto("24"); r.onNodeWithText("Salir").assertExists()
    }
    @Test fun dockAlDeslizar() {
        r.mainClock.autoAdvance = false; val e = preparar(); paso()
        val n = r.onNodeWithContentDescription("Instagram"); n.performTouchInput { down(center); moveBy(androidx.compose.ui.geometry.Offset(60f, 0f)); moveBy(androidx.compose.ui.geometry.Offset(30f, 0f)) }; foto("13")
        n.performTouchInput { up() }; paso(); assertNotNull(shadowOf(c as android.app.Application).nextStartedActivity)
    }
    @Test fun ordenes() {
        mapOf("sube el volumen" to Orden.Volumen(null, 20), "Pon el volumen al 30 por ciento" to Orden.Volumen(30, 0), "prende la linterna" to Orden.Linterna(true), "apaga la linterna por favor" to Orden.Linterna(false),
            "pon un temporizador de diez minutos" to Orden.Temporizador(600), "temporizador de 30 segundos" to Orden.Temporizador(30), "pon una alarma a las 6 y media de la mañana" to Orden.Alarma(6, 30), "alarma para las 7 de la noche" to Orden.Alarma(19, 0),
            "¿Qué hora es?" to Orden.Hora, "cuánta batería tengo" to Orden.Bateria, "pausa la música" to Orden.Musica(0), "siguiente canción" to Orden.Musica(1), "pon el fondo de la aurora" to Orden.Fondo("aurora"),
            "busca recetas de Ñoquis" to Orden.Buscar("recetas de Ñoquis"), "llévame al Parque Simón Bolívar" to Orden.Ir("Parque Simón Bolívar"), "llama al 300 123 4567" to Orden.Llamar("3001234567"), "ábreme la cámara" to Orden.Abrir("la camara"), "muéstrame mis apps" to Orden.Inicio, "conecta con mi PC" to Orden.Pc, "Oye Esparki, muéstrame la pantalla de la computadora" to Orden.Pc, "pásale una foto a la PC" to Orden.Pc, "abre el panel de control" to Orden.Ajustes, "abre pcsx2" to Orden.Abrir("pcsx2"), "cuéntame algo" to null, "mata a todos" to null
        ).forEach { (t, o) -> assertEquals(t, o, entiende(t)) }
    }
    @Test fun tocarAfueraCierraLaVentana() {
        r.mainClock.autoAdvance = false; preparar()
        r.onNodeWithContentDescription("Ajustes").performClick(); paso(1200); r.onNodeWithText("Apariencia").assertExists()
        r.onNodeWithText("Fondo").performTouchInput { click() }; paso(1200); r.onNodeWithText("Apariencia").assertExists()
        r.onAllNodes(isRoot())[0].performTouchInput { click(androidx.compose.ui.geometry.Offset(width - 20f, height / 2f)) }; paso(120); foto0("cierre"); paso(1200)
        r.onNodeWithText("Apariencia").assertDoesNotExist()
        r.onNodeWithContentDescription("Ajustes").performClick(); paso(1200); r.onNodeWithContentDescription("Minimizar").performClick(); paso(1200)
        r.onNodeWithContentDescription("Ajustes").performClick(); paso(1200); r.onNodeWithContentDescription("Agrandar").performClick(); paso(1500); foto0("grande")
    }
    @Test fun actividadRealAbreYCierra() {
        val a = org.robolectric.Robolectric.buildActivity(Principal::class.java).setup(); assertFalse(a.get().isFinishing)
        a.newIntent(Intent(c, Principal::class.java).setAction("salir")); assertTrue(a.get().isFinishing); a.pause().stop().destroy()
    }
}
