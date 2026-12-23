package org.frecuencia.onda

import android.app.ActivityOptions
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.SearchManager
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.ApplicationInfo
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Rect
import android.graphics.drawable.AdaptiveIconDrawable
import android.graphics.drawable.Drawable
import android.media.MediaMetadata
import android.media.session.MediaController
import android.media.session.MediaSessionManager
import android.media.session.PlaybackState
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.os.BatteryManager
import android.os.Environment
import android.os.StatFs
import android.provider.Settings
import android.service.notification.NotificationListenerService
import android.view.View
import android.widget.Toast
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import java.text.Collator
import java.util.Locale

class App(val paquete: String, val clase: String, val nombre: String, val icono: ImageBitmap, val grupo: String) { val id get() = "$paquete/$clase" }

/** Android pide este servicio para saber qué música suena. Onda no lee el contenido de los avisos. */
class Avisos : NotificationListenerService()

val COLORES = listOf("Coral" to Color(0xFFE2503A), "Frambuesa" to Color(0xFFC23A78), "Mar" to Color(0xFF2B86C5), "Violeta" to Color(0xFF7A55C0), "Ámbar" to Color(0xFFB87514))
val GRUPOS = listOf("Todo", "Social", "Juegos", "Multimedia", "Trabajo", "Google")

class Estado(private val c: Context) {
    private val p = c.getSharedPreferences("onda", Context.MODE_PRIVATE)
    var fondo by mutableStateOf(p.getString("fondo", "atardecer")!!); private set
    var fondoPropio by mutableStateOf(p.getString("propio", "")!!); private set
    var propioEsVideo by mutableStateOf(p.getBoolean("propioVideo", false)); private set
    var video by mutableStateOf(p.getBoolean("video", true)); private set
    var pausaBateria by mutableStateOf(p.getBoolean("pausaBateria", true)); private set
    var vidrioCompleto by mutableStateOf(p.getBoolean("completo", false)); private set
    var color by mutableIntStateOf(p.getInt("color", 0).coerceIn(COLORES.indices)); private set
    var tamBarra by mutableIntStateOf(p.getInt("barra", 1).coerceIn(0, 2)); private set
    var fps by mutableStateOf(p.getBoolean("fps", false)); private set
    var islaMusica by mutableStateOf(p.getBoolean("islaMusica", true)); private set
    var flotar by mutableStateOf(p.getBoolean("flotar", false)); private set
    var despierta by mutableStateOf(p.getBoolean("despierta", false)); private set
    val barra = mutableStateListOf<String>().apply { addAll(p.getString("fijas", "")!!.split("\n").filter { it.isNotEmpty() }) }
    val acento get() = COLORES[color].second

    var apps by mutableStateOf<List<App>>(emptyList())
    var bateria by mutableIntStateOf(0); var cargando by mutableStateOf(false)
    var red by mutableStateOf("Sin conexión")
    var cancion by mutableStateOf<String?>(null); var artista by mutableStateOf(""); var tapa by mutableStateOf<ImageBitmap?>(null); var sonando by mutableStateOf(false)
    var permisoMusica by mutableStateOf(false); var enPantalla by mutableStateOf(false)
    var cuadros by mutableFloatStateOf(0f)
    val videoActivo get() = video && !(pausaBateria && !cargando && bateria in 1..20)
    private var control: MediaController? = null
    private val sesiones = c.getSystemService(MediaSessionManager::class.java)
    private val oyente = ComponentName(c, Avisos::class.java)

    fun ponerFondo(v: String) { fondo = v; p.edit().putString("fondo", v).apply() }
    fun ponerPropio(u: Uri) {
        val esVideo = c.contentResolver.getType(u)?.startsWith("video") == true
        val r = c.contentResolver
        runCatching { r.takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION) }
        if (fondoPropio.isNotEmpty() && fondoPropio != u.toString()) runCatching { r.releasePersistableUriPermission(Uri.parse(fondoPropio), Intent.FLAG_GRANT_READ_URI_PERMISSION) }
        propioEsVideo = esVideo; fondoPropio = u.toString(); p.edit().putString("propio", fondoPropio).putBoolean("propioVideo", esVideo).apply(); ponerFondo("propio")
    }
    private fun g(k: String, v: Boolean) = p.edit().putBoolean(k, v).apply()
    fun ponerVideo(v: Boolean) { video = v; g("video", v) }
    fun ponerPausa(v: Boolean) { pausaBateria = v; g("pausaBateria", v) }
    fun ponerCompleto(v: Boolean) { vidrioCompleto = v; g("completo", v) }
    fun ponerFps(v: Boolean) { fps = v; g("fps", v) }
    fun ponerIslaMusica(v: Boolean) { islaMusica = v; g("islaMusica", v) }
    fun ponerFlotar(v: Boolean) { flotar = v; g("flotar", v) }
    fun ponerDespierta(v: Boolean) { despierta = v; g("despierta", v) }
    fun ponerColor(v: Int) { color = v; p.edit().putInt("color", v).apply() }
    fun ponerTam(v: Int) { tamBarra = v; p.edit().putInt("barra", v).apply() }
    fun fijar(a: App) { if (a.id in barra) barra.remove(a.id) else if (barra.size < 8) barra.add(a.id) else { aviso("La barra admite hasta 8 apps"); return }; guardarBarra() }
    private fun guardarBarra() = p.edit().putString("fijas", barra.joinToString("\n")).putBoolean("barraLista", true).apply()
    private fun aviso(t: String) = Toast.makeText(c, t, Toast.LENGTH_SHORT).show()

    // --- Apps instaladas ---
    fun leerApps(): List<App> {
        val pm = c.packageManager; val orden = Collator.getInstance(Locale("es"))
        return pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0).filter { it.activityInfo.packageName != c.packageName }.mapNotNull {
            runCatching {
                val i = it.activityInfo
                App(i.packageName, i.name, it.loadLabel(pm).toString(), icono(it.loadIcon(pm)), grupo(i.packageName, i.applicationInfo))
            }.getOrNull()
        }.sortedWith { a, b -> orden.compare(a.nombre, b.nombre) }
    }
    private fun grupo(q: String, a: ApplicationInfo) = when {
        a.category == ApplicationInfo.CATEGORY_GAME -> "Juegos"
        a.category == ApplicationInfo.CATEGORY_SOCIAL || listOf("whatsapp", "telegram", "facebook", "instagram", "discord", "musically").any { it in q } -> "Social"
        q == "com.android.chrome" || q == "com.android.vending" || q.startsWith("com.google.android") -> "Google"
        a.category in listOf(ApplicationInfo.CATEGORY_AUDIO, ApplicationInfo.CATEGORY_VIDEO, ApplicationInfo.CATEGORY_IMAGE) -> "Multimedia"
        a.category == ApplicationInfo.CATEGORY_PRODUCTIVITY -> "Trabajo"
        else -> "Otras"
    }
    private fun icono(d: Drawable): ImageBitmap {
        val n = 144; val b = Bitmap.createBitmap(n, n, Bitmap.Config.ARGB_8888); val l = Canvas(b)
        l.clipPath(Path().apply { addRoundRect(RectF(0f, 0f, n.toFloat(), n.toFloat()), n * .27f, n * .27f, Path.Direction.CW) })
        if (d is AdaptiveIconDrawable) { val m = n / 4; listOfNotNull(d.background, d.foreground).forEach { it.setBounds(-m, -m, n + m, n + m); it.draw(l) } }
        else { l.drawColor(0x33FFFFFF); val m = n / 9; d.setBounds(m, m, n - m, n - m); d.draw(l) }
        return b.asImageBitmap()
    }
    fun barraInicial() {
        if (p.getBoolean("barraLista", false) || apps.isEmpty()) return
        listOf("com.android.chrome", "com.whatsapp", "com.instagram.android", "com.facebook.katana", "com.google.android.youtube", "com.google.android.gm", "com.anthropic.claude")
            .mapNotNull { q -> apps.find { it.paquete == q } }.take(6).forEach { barra.add(it.id) }
        guardarBarra()
    }

    // --- Abrir cosas ---
    fun abrir(a: App, ventana: Boolean = flotar, vista: View? = null, desde: androidx.compose.ui.geometry.Rect? = null) {
        val i = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).setComponent(ComponentName(a.paquete, a.clase)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED)
        runCatching {
            if (ventana) {
                val t = Trasfondo.pantalla; val alto = (t.height * .84f).toInt(); val ancho = (alto * .62f).toInt(); val x = (t.width - ancho) / 2
                val o = ActivityOptions.makeBasic().setLaunchBounds(Rect(x, (t.height * .1f).toInt(), x + ancho, (t.height * .1f).toInt() + alto)).toBundle()
                o.putInt("android.activity.windowingMode", 5) // 5 = ventana libre; si el sistema no la permite, abre completa
                c.startActivity(i, o)
            } else c.startActivity(i, if (vista != null && desde != null) ActivityOptions.makeScaleUpAnimation(vista, desde.left.toInt(), desde.top.toInt(), desde.width.toInt(), desde.height.toInt()).toBundle() else null)
        }.onFailure { aviso("No se pudo abrir ${a.nombre}") }
    }
    fun buscarEnGoogle(t: String) {
        val u = Uri.parse("https://www.google.com/search?q=" + Uri.encode(t))
        val chrome = Intent(Intent.ACTION_VIEW, u).setPackage("com.android.chrome").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        runCatching { c.startActivity(chrome) }.recoverCatching { c.startActivity(chrome.setPackage(null)) }
            .recoverCatching { c.startActivity(Intent(Intent.ACTION_WEB_SEARCH).putExtra(SearchManager.QUERY, t).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }.onFailure { aviso("No encontré un navegador") }
    }
    fun ajusteAndroid(accion: String, deLaApp: Boolean = false) {
        val i = Intent(accion).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); if (deLaApp) i.data = Uri.parse("package:${c.packageName}")
        runCatching { c.startActivity(i) }.onFailure { runCatching { c.startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } }
    }

    // --- Batería, red, espacio ---
    private val receptor = object : BroadcastReceiver() { override fun onReceive(x: Context?, i: Intent) = leerBateria(i) }
    private fun leerBateria(i: Intent) {
        bateria = i.getIntExtra(BatteryManager.EXTRA_LEVEL, 0) * 100 / i.getIntExtra(BatteryManager.EXTRA_SCALE, 100).coerceAtLeast(1)
        cargando = i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0
    }
    private val receptorApps = object : BroadcastReceiver() { override fun onReceive(x: Context?, i: Intent) { cambioApps++ } }
    var cambioApps by mutableIntStateOf(0)
    fun refrescar() {
        val m = c.getSystemService(ConnectivityManager::class.java); val n = m.getNetworkCapabilities(m.activeNetwork)
        red = when { n == null -> "Sin conexión"; n.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "Wifi"; n.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "Datos"; else -> "Conectado" }
    }
    fun espacio(): Pair<Float, Float> = StatFs(Environment.getDataDirectory().path).run { val t = totalBytes / 1e9f; (t - availableBytes / 1e9f) to t }

    fun ram(): String { val m = android.app.ActivityManager.MemoryInfo(); c.getSystemService(android.app.ActivityManager::class.java).getMemoryInfo(m); return "%.1f GB".format(m.totalMem / 1073741824f) }

    // --- Música ---
    private val alCambiar = MediaSessionManager.OnActiveSessionsChangedListener { elegir(it.orEmpty()) }
    private val rc = object : MediaController.Callback() {
        override fun onMetadataChanged(m: MediaMetadata?) = tomar()
        override fun onPlaybackStateChanged(s: PlaybackState?) = tomar()
        override fun onSessionDestroyed() { elegir(emptyList()) }
    }
    private fun elegir(l: List<MediaController>) {
        control?.unregisterCallback(rc)
        control = l.find { it.playbackState?.state == PlaybackState.STATE_PLAYING } ?: l.firstOrNull()
        control?.registerCallback(rc); tomar()
    }
    private fun tomar() {
        val m = control?.metadata
        cancion = m?.getString(MediaMetadata.METADATA_KEY_TITLE)?.takeIf { it.isNotBlank() }
        artista = m?.getString(MediaMetadata.METADATA_KEY_ARTIST).orEmpty()
        tapa = (m?.getBitmap(MediaMetadata.METADATA_KEY_ALBUM_ART) ?: m?.getBitmap(MediaMetadata.METADATA_KEY_ART))?.let { b -> runCatching { Bitmap.createScaledBitmap(b, 160, 160, true).asImageBitmap() }.getOrNull() }
        sonando = control?.playbackState?.state == PlaybackState.STATE_PLAYING
    }
    fun musica(q: Int) { control?.transportControls?.run { when (q) { -1 -> skipToPrevious(); 1 -> skipToNext(); else -> if (sonando) pause() else play() } } }

    fun entrar() {
        enPantalla = true; refrescar()
        c.registerReceiver(receptor, IntentFilter(Intent.ACTION_BATTERY_CHANGED))?.let(::leerBateria)
        c.registerReceiver(receptorApps, IntentFilter().apply { addAction(Intent.ACTION_PACKAGE_ADDED); addAction(Intent.ACTION_PACKAGE_REMOVED); addDataScheme("package") })
        cambioApps++
        permisoMusica = Settings.Secure.getString(c.contentResolver, "enabled_notification_listeners").orEmpty().split(":").any { ComponentName.unflattenFromString(it) == oyente }
        if (permisoMusica) runCatching { sesiones.addOnActiveSessionsChangedListener(alCambiar, oyente); elegir(sesiones.getActiveSessions(oyente)) } else elegir(emptyList())
        c.getSystemService(NotificationManager::class.java).cancel(1)
    }
    fun pausar() {
        enPantalla = false
        runCatching { c.unregisterReceiver(receptor) }; runCatching { c.unregisterReceiver(receptorApps) }
        runCatching { sesiones.removeOnActiveSessionsChangedListener(alCambiar) }; control?.unregisterCallback(rc); control = null
    }
    /** Aviso fijo para volver a Onda con un toque mientras hay otra app adelante. */
    fun avisoVolver() {
        val m = c.getSystemService(NotificationManager::class.java)
        m.createNotificationChannel(NotificationChannel("volver", "Volver a Onda", NotificationManager.IMPORTANCE_LOW))
        val i = PendingIntent.getActivity(c, 0, Intent(c, Principal::class.java), PendingIntent.FLAG_IMMUTABLE)
        val s = PendingIntent.getActivity(c, 1, Intent(c, Principal::class.java).setAction("salir"), PendingIntent.FLAG_IMMUTABLE)
        runCatching { m.notify(1, Notification.Builder(c, "volver").setSmallIcon(R.drawable.ic_onda_frente).setContentTitle("Onda sigue abierta").setContentText("Tocá para volver a tu escritorio").setContentIntent(i).setOngoing(true).addAction(Notification.Action.Builder(null, "Salir", s).build()).build()) }
    }
    fun quitarAviso() = c.getSystemService(NotificationManager::class.java).cancel(1)
}
