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
        listOf("Barra", "Isla flotante", "Apps", "Acerca de", "Modo PC").forEachIndexed { i, s -> r.onAllNodesWithText(s)[0].performClick(); foto("6$i") }
        e.cancion = "Marea alta"; e.artista = "Banda de ejemplo"; e.sonando = false; foto("7")
        r.onAllNodesWithText("Salir").onFirst().performClick(); paso(1200); assertEquals(1, salio)
    }
    @Test fun islaYSalir() {
        r.mainClock.autoAdvance = false
        val e = preparar(); e.cancion = "Marea alta"; e.artista = "Banda de ejemplo"; paso()
        r.onNodeWithText("Marea alta").performClick(); foto("8")
        r.onNodeWithText("Salir de Onda").performClick(); foto("9")
        r.onNodeWithText("Seguir acá").performClick(); paso(); assertEquals(0, salio)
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
