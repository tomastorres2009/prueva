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
                val h = android.graphics.HardwareRenderer().apply { setSurface(l.surface); setContentRoot(nodo); createRenderRequest().setWaitForPresent(true).syncAndDraw() }
                l.acquireNextImage().use { m -> val pl = m.planes[0]; val w = pl.rowStride / pl.pixelStride
                    val b = Bitmap.createBitmap(w, v.height, Bitmap.Config.ARGB_8888).apply { copyPixelsFromBuffer(pl.buffer) }
                    File("/tmp/cap/$n.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }; b.recycle() }; h.destroy(); nodo.discardDisplayList()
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
    @Test fun laOlaSigueLaVoz() {
        val m = Movimiento()
        fun van(seg: Float, o: Ola, n: (Float) -> Float) { var t = 0f; while (t < seg) { m.paso(.016f, o, n(t)); t += .016f; assertTrue(m.alto in 0f..1f && m.viva in 0f..1f) } }
        assertTrue(m.quieta); assertEquals("quieta es la ola del logo", 23.8f, ola(20f, 0f, 0f, 0f), .1f); assertEquals(40.2f, ola(44f, 0f, 0f, 0f), .1f)
        van(1f, Ola.OYE) { 0f }; assertTrue("sin voz casi no se levanta", m.alto < .01f); val f = m.fase; van(.3f, Ola.OYE) { .9f }; assertTrue("con voz sube rápido", m.alto > .85f); assertNotEquals(f, m.fase)
        van(1.2f, Ola.HABLA) { .9f }; assertTrue(m.aros.isNotEmpty()); van(4f, Ola.QUIETA) { 1f }; assertTrue("vuelve a ser el logo y deja de gastar", m.quieta)
        for (x in 4..60) for (k in 0..12) assertTrue(ola(x.toFloat(), k * .52f, 1f, 1f) in 6f..58f)   // no se sale de la esfera
        // La voz sale en pedazos cortados en cualquier parte, y la ola va con lo que suena, no con lo que llega
        val s = Sobre(); s.formato(16000, 2, 1); val pcm = ByteArray(32000 * 2) { i -> val n = i / 2; val v = if (n in 16000..23999) (kotlin.math.sin(n * .3) * 12000).toInt() else 0; val b = if (i % 2 == 0) v else v shr 8; b.toByte() }
        var i = 0; for (k in generateSequence(1) { it * 7 % 997 + 1 }) { if (i >= pcm.size) break; val h = minOf(pcm.size, i + k); s.llega(pcm.copyOfRange(i, h)); i = h }
        assertEquals("antes de sonar no se mueve", 0f, s.en(5000), 0f); s.suena(5000); assertEquals(0f, s.en(5500), .02f); assertTrue(s.en(6250) > .9f); assertEquals(0f, s.en(6700), .02f); assertEquals(0f, s.en(99999), 0f)
        val sin = Sobre(); sin.formato(22050, 0, 1); sin.llega(ByteArray(9000)); sin.suena(100); assertTrue("si el motor no entrega el sonido, igual se mueve", (1..40).map { sin.en(100L + it * 50) }.let { it.max() - it.min() > .15f })
    }
    @Test fun oyeEnLaIsla() {
        r.mainClock.autoAdvance = false; val e = preparar(); val app = c as android.app.Application
        val pm = shadowOf(c.packageManager); val k = ComponentName("com.voz", "com.voz.Oye"); pm.addServiceIfNotPresent(k); pm.addIntentFilterForService(k, IntentFilter("android.speech.RecognitionService")); assertTrue(e.puedeOir())
        shadowOf(app).grantPermissions(android.Manifest.permission.RECORD_AUDIO)
        fun toca() { r.onNode(hasClickAction() and SemanticsMatcher("isla") { it.config.getOrNull(androidx.compose.ui.semantics.SemanticsActions.OnClick)?.label == "Abrir la isla" }).performClick(); paso() }
        toca(); foto("40"); r.onNodeWithContentDescription("Hablar con Esparki").performClick(); paso(); assertEquals(Ola.OYE, e.ola)
        fun oye() = shadowOf(org.robolectric.shadows.ShadowSpeechRecognizer.getLatestSpeechRecognizer())
        fun b(t: String) = android.os.Bundle().apply { putStringArrayList(android.speech.SpeechRecognizer.RESULTS_RECOGNITION, arrayListOf(t)) }
        oye().triggerOnReadyForSpeech(android.os.Bundle()); r.onNodeWithText("Te escucho").assertExists(); foto("41")
        oye().triggerOnRmsChanged(9f); oye().triggerOnPartialResults(b("abre el reloj")); paso(500); foto0("42"); assertTrue(e.nivel() > .8f); r.onNodeWithText("Abre el reloj").assertExists()
        oye().triggerOnEndOfSpeech(); paso(300); assertEquals(Ola.PIENSA, e.ola); foto0("43")
        oye().triggerOnResults(b("abre el reloj")); paso(); assertEquals(Ola.QUIETA, e.ola); assertEquals("com.e", shadowOf(app).nextStartedActivity.component!!.packageName)
        // Se cancela tocándola, y si el servicio de voz no se deja usar, sale el dictado de siempre
        paso(4000); e.oir({ fail() }, { fail() }); paso(); toca(); assertEquals(Ola.QUIETA, e.ola); var otro = 0; e.oir({ fail() }, { otro++ }); oye().triggerOnError(android.speech.SpeechRecognizer.ERROR_CLIENT); paso(); assertEquals(1, otro); assertEquals(Ola.QUIETA, e.ola)
        e.oir({ fail() }, { fail() }); oye().triggerOnError(android.speech.SpeechRecognizer.ERROR_NO_MATCH); paso(); assertTrue(e.responde!!.startsWith("No te oí"))
    }
    /** Graba la isla cuadro por cuadro. Solo cuando se pide: ONDA_PELICULA=carpeta. */
    @Test fun pelicula() {
        val d = File(System.getenv("ONDA_PELICULA") ?: return).apply { mkdirs() }; r.mainClock.autoAdvance = false; val e = preparar(); e.anotar("Comprar pan"); e.ponerFondo("aurora"); paso(); Thread.sleep(4000); paso(3000); var n = 0
        fun corre(seg: Double, cada: (Double) -> Unit = {}) { repeat((seg * 30).toInt()) { i -> cada(i / 30.0); shadowOf(android.os.Looper.getMainLooper()).idle(); android.os.SystemClock.setCurrentTimeMillis(android.os.SystemClock.uptimeMillis() + 33); r.mainClock.advanceTimeBy(33); foto0("p"); File("/tmp/cap/p.png").renameTo(File(d, "%04d.png".format(n++))) } }
        val oyente = Estado::class.java.getDeclaredField("alEscuchar").apply { isAccessible = true }.get(e) as android.speech.RecognitionListener; val hablante = Estado::class.java.getDeclaredField("alHablar").apply { isAccessible = true }.get(e) as android.speech.tts.UtteranceProgressListener
        fun silabas(t: Double) = (kotlin.math.abs(kotlin.math.sin(t * 9.5)) * (.55 + .45 * kotlin.math.sin(t * 2.3 + .6))).coerceAtLeast(.0)
        fun b(t: String) = android.os.Bundle().apply { putStringArrayList(android.speech.SpeechRecognizer.RESULTS_RECOGNITION, arrayListOf(t)) }
        corre(.5); e.oir({ corre(0.0); e.decir("Tienes 30 por ciento de batería") }, {}); shadowOf(android.os.Looper.getMainLooper()).idle(); oyente.onReadyForSpeech(null); corre(.9) { oyente.onRmsChanged(-2f) }
        val dicho = listOf("cuánta", "cuánta batería", "cuánta batería me", "cuánta batería me queda"); corre(2.4) { t -> oyente.onRmsChanged((silabas(t) * 11).toFloat()); oyente.onPartialResults(b(dicho[(t / .6).toInt().coerceAtMost(3)])) }
        oyente.onEndOfSpeech(); corre(.9); oyente.onResults(b("cuánta batería me queda"))
        shadowOf(org.robolectric.shadows.ShadowTextToSpeech.getLastTextToSpeechInstance()).onInitListener.onInit(android.speech.tts.TextToSpeech.SUCCESS); corre(.3)
        hablante.onBeginSynthesis("e", 16000, android.media.AudioFormat.ENCODING_PCM_16BIT, 1); hablante.onAudioAvailable("e", ByteArray(16000 * 2 * 26 / 10) { i -> val k = i / 2; val v = (kotlin.math.sin(k * .3) * 14000 * silabas(k / 16000.0)).toInt(); val x = if (i % 2 == 0) v else v shr 8; x.toByte() })
        hablante.onStart("e"); corre(2.7); hablante.onDone("e"); corre(1.8)
    }
    @Test fun hablaConLaOla() {
        r.mainClock.autoAdvance = false; val e = preparar(); e.decir("Son las 5 y 24. Tienes 30 por ciento de batería"); paso()
        val t = shadowOf(org.robolectric.shadows.ShadowTextToSpeech.getLastTextToSpeechInstance()); t.onInitListener.onInit(android.speech.tts.TextToSpeech.SUCCESS); paso(200); assertEquals("Son las 5 y 24. Tienes 30 por ciento de batería", t.lastSpokenText)
        val l = Estado::class.java.getDeclaredField("alHablar").apply { isAccessible = true }.get(e) as android.speech.tts.UtteranceProgressListener
        l.onBeginSynthesis("e", 16000, android.media.AudioFormat.ENCODING_PCM_16BIT, 1); l.onAudioAvailable("e", ByteArray(320000) { i -> val n = i / 2; val v = (kotlin.math.sin(n * .3) * 9000 * (.6 + .4 * kotlin.math.sin(n * .002))).toInt(); val b = if (i % 2 == 0) v else v shr 8; b.toByte() })
        l.onStart("e"); paso(300); assertEquals(Ola.HABLA, e.ola); repeat(8) { android.os.SystemClock.setCurrentTimeMillis(android.os.SystemClock.uptimeMillis() + 90); paso(90) }; assertTrue(e.nivel() > .3f); foto0("44")
        paso(5000); assertNotNull("no se guarda mientras habla", e.responde); l.onDone("e"); paso(); assertEquals(Ola.QUIETA, e.ola); paso(3000); assertNull(e.responde)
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
