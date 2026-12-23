package org.frecuencia.onda

import android.Manifest
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.LaunchedEffect
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

class Principal : ComponentActivity() {
    private lateinit var e: Estado
    private var saliendo = false
    private val permiso = registerForActivityResult(ActivityResultContracts.RequestPermission()) {}

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        if (intent?.action == "salir") { salir(); return }
        WindowCompat.setDecorFitsSystemWindows(window, false); pantallaLlena()
        e = Estado(applicationContext)
        setContent {
            LaunchedEffect(e.despierta) { if (e.despierta) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
            LaunchedEffect(e.brillo, e.brilloPuesto) { window.attributes = window.attributes.apply { screenBrightness = if (e.brilloPuesto) e.brillo else WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_NONE } }
            Escritorio(e, arranque = b == null, alSalir = ::salir) {
                val p = getPreferences(MODE_PRIVATE)
                if (Build.VERSION.SDK_INT >= 33 && !p.getBoolean("pedido", false)) { p.edit().putBoolean("pedido", true).apply(); permiso.launch(Manifest.permission.POST_NOTIFICATIONS) }
            }
        }
    }
    private fun pantallaLlena() = WindowInsetsControllerCompat(window, window.decorView).run { hide(WindowInsetsCompat.Type.systemBars()); systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE }
    override fun onWindowFocusChanged(f: Boolean) { super.onWindowFocusChanged(f); if (f) pantallaLlena() }
    override fun onNewIntent(i: Intent) { super.onNewIntent(i); if (i.action == "salir") salir() }
    override fun onStart() { super.onStart(); if (::e.isInitialized) e.entrar() }
    override fun onStop() { super.onStop(); if (::e.isInitialized) { e.pausar(); if (!saliendo && !isChangingConfigurations) e.avisoVolver() } }

    override fun onDestroy() { super.onDestroy(); if (::e.isInitialized) e.cerrarVoz() }

    /** Cierra Onda por completo: el teléfono queda como estaba, porque nunca se cambió nada de Android. */
    private fun salir() { saliendo = true; getSystemService(android.app.NotificationManager::class.java).cancel(1); finishAndRemoveTask() }
}
