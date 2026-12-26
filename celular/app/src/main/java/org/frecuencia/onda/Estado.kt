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

class Pendiente(val que: String, val hecho: Boolean)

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
    var ligeras by mutableStateOf(p.getBoolean("ligeras", false)); private set
    var crece by mutableStateOf(p.getBoolean("crece", true)); private set
    var habla by mutableStateOf(p.getBoolean("habla", true)); private set
    var verPendientes by mutableStateOf(p.getBoolean("verPendientes", true)); private set
    val pendientes = mutableStateListOf<Pendiente>().apply { addAll(p.getString("pendientes", "")!!.split("\n").filter { it.length > 1 }.map { Pendiente(it.drop(1), it[0] == '1') }) }
    var linterna by mutableStateOf(false); private set
    var calla by mutableStateOf(false); private set
    var volumen by mutableFloatStateOf(0f); private set
    var brillo by mutableFloatStateOf(p.getFloat("brillo", .6f)); private set
    var brilloPuesto by mutableStateOf(p.contains("brillo")); private set
    val acento get() = COLORES[color].second

    var apps by mutableStateOf<List<App>>(emptyList())
    var bateria by mutableIntStateOf(0); var cargando by mutableStateOf(false)
    var red by mutableStateOf("Sin conexión")
    var cancion by mutableStateOf<String?>(null); var artista by mutableStateOf(""); var tapa by mutableStateOf<ImageBitmap?>(null); var sonando by mutableStateOf(false)
    var permisoMusica by mutableStateOf(false); var enPantalla by mutableStateOf(false)
    var cuadros by mutableFloatStateOf(0f)
    /** La PC que se está viendo. No se guarda: la llave cambia cada vez y vence sola. */
    var enPc by mutableStateOf<String?>(null); var avisoPc by mutableStateOf("")
    fun abrirPc(t: String) { val u = enlaceDePc(t); if (u == null) avisoPc = "Ese código no es de una PC con Onda en tu wifi." else { avisoPc = ""; enPc = u } }
    fun bajarDePc(u: String, nombre: String, tipo: String?) = runCatching { bajar(c, u, nombre, tipo) }.fold({ aviso("Bajando $nombre a Descargas") }, { aviso("No se pudo bajar $nombre") })
    val version: String get() = runCatching { c.packageManager.getPackageInfo(c.packageName, 0).versionName }.getOrNull().orEmpty()
    val videoActivo get() = video && !ligeras && !(pausaBateria && !cargando && bateria in 1..20)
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
    fun ponerLigeras(v: Boolean) { ligeras = v; g("ligeras", v) }
    fun ponerCrece(v: Boolean) { crece = v; g("crece", v) }
    fun ponerHabla(v: Boolean) { habla = v; g("habla", v); if (!v) voz?.stop() }
    fun ponerVerPendientes(v: Boolean) { verPendientes = v; g("verPendientes", v) }
    private fun guardarPendientes() = p.edit().putString("pendientes", pendientes.joinToString("\n") { (if (it.hecho) "1" else "0") + it.que }).apply()
    fun anotar(t: String) { pendientes.add(0, Pendiente(t.replace('\n', ' '), false)); while (pendientes.size > 50) pendientes.removeAt(pendientes.lastIndex); guardarPendientes() }
    fun tachar(x: Pendiente) { val i = pendientes.indexOf(x); if (i >= 0) { pendientes[i] = Pendiente(x.que, !x.hecho); guardarPendientes() } }
    fun limpiarHechos() { pendientes.removeAll { it.hecho }; guardarPendientes() }

    // --- Centro de control ---
    private val audio = c.getSystemService(android.media.AudioManager::class.java)
    private val avisos = c.getSystemService(NotificationManager::class.java)
    private val camaras = c.getSystemService(android.hardware.camera2.CameraManager::class.java)
    private val alPrender = object : android.hardware.camera2.CameraManager.TorchCallback() { override fun onTorchModeChanged(id: String, on: Boolean) { if (id == camara) linterna = on } }
    private val camara by lazy { runCatching { camaras.cameraIdList.find { camaras.getCameraCharacteristics(it).get(android.hardware.camera2.CameraCharacteristics.FLASH_INFO_AVAILABLE) == true } }.getOrNull() }
    fun ponerLinterna(v: Boolean): Boolean { val q = camara ?: run { aviso("Este celular no tiene linterna"); return false }; return runCatching { camaras.setTorchMode(q, v); linterna = v }.onFailure { aviso("La cámara está ocupada") }.isSuccess }
    fun ponerVolumen(v: Float) { val t = audio.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC); volumen = v; runCatching { audio.setStreamVolume(android.media.AudioManager.STREAM_MUSIC, Math.round(v * t), 0) } }
    fun ponerBrillo(v: Float) { brillo = v.coerceAtLeast(.02f); brilloPuesto = true; p.edit().putFloat("brillo", brillo).apply() }
    fun brilloDelCelular() { brilloPuesto = false; p.edit().remove("brillo").apply() }
    fun ponerCalla(v: Boolean) {
        if (!avisos.isNotificationPolicyAccessGranted) { aviso("Dale permiso a Onda en la lista"); ajusteAndroid(Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS); return }
        runCatching { avisos.setInterruptionFilter(if (v) NotificationManager.INTERRUPTION_FILTER_PRIORITY else NotificationManager.INTERRUPTION_FILTER_ALL); calla = v }
    }

    // --- Esparki ---
    var responde by mutableStateOf<String?>(null)
    var ola by mutableStateOf(Ola.QUIETA); private set
    var dictado by mutableStateOf(""); private set      // lo que se le va entendiendo a la persona
    var porHablar by mutableStateOf(false); private set
    private val sobre = Sobre(); @Volatile private var microfono = 0f
    /** Qué tan fuerte suena ahora la voz, de 0 a 1: la de la persona mientras oye y la de Esparki mientras habla. */
    fun nivel() = if (ola == Ola.OYE) microfono else if (ola == Ola.HABLA) sobre.en(android.os.SystemClock.uptimeMillis()) else 0f
    private val mano = android.os.Handler(android.os.Looper.getMainLooper())
    private var voz: android.speech.tts.TextToSpeech? = null; private var vozLista = false
    private val alHablar = object : android.speech.tts.UtteranceProgressListener() {
        override fun onBeginSynthesis(id: String?, hz: Int, formato: Int, canales: Int) = sobre.formato(hz, if (formato == android.media.AudioFormat.ENCODING_PCM_16BIT) 2 else 0, canales)
        override fun onAudioAvailable(id: String?, b: ByteArray?) { b?.let(sobre::llega) }
        override fun onStart(id: String?) { mano.post { sobre.suena(android.os.SystemClock.uptimeMillis() + 60); porHablar = false; if (ola != Ola.OYE) ola = Ola.HABLA } }
        override fun onDone(id: String?) = acaba()
        @Deprecated("Lo pide Android") override fun onError(id: String?) = acaba()
        override fun onStop(id: String?, cortada: Boolean) = acaba()
        private fun acaba() { mano.post { porHablar = false; if (ola == Ola.HABLA) ola = Ola.QUIETA } }
    }
    fun decir(t: String) {
        responde = t
        if (!habla) return
        val v = voz; porHablar = v == null || vozLista
        if (v == null) voz = runCatching { android.speech.tts.TextToSpeech(c) { ok -> vozLista = ok == android.speech.tts.TextToSpeech.SUCCESS; if (vozLista) { voz?.language = Locale("es", "CO"); voz?.setOnUtteranceProgressListener(alHablar); responde?.let(::suena) } else porHablar = false } }.getOrNull().also { if (it == null) porHablar = false }
        else if (vozLista) suena(t)
    }
    private fun suena(t: String) { if (voz?.speak(t, android.speech.tts.TextToSpeech.QUEUE_FLUSH, null, "e") != android.speech.tts.TextToSpeech.SUCCESS) porHablar = false }
    fun callar() { voz?.stop(); porHablar = false; if (ola == Ola.HABLA) ola = Ola.QUIETA }
    fun cerrarVoz() { dejarDeOir(); oido?.destroy(); oido = null; voz?.shutdown(); voz = null; vozLista = false }

    // Oír aquí mismo. Lo entiende el servicio de voz del celular; Onda recibe solo el texto y no guarda el audio.
    private var oido: android.speech.SpeechRecognizer? = null; private var alOir: ((String) -> Unit)? = null; private var sinOido: (() -> Unit)? = null
    private val tarda = Runnable { otroOido() }
    fun puedeOir() = runCatching { android.speech.SpeechRecognizer.isRecognitionAvailable(c) }.getOrDefault(false)
    /** [sinOido] abre el dictado de siempre, con su propia ventana, si el del celular no deja usarse desde aquí. */
    fun oir(alOir: (String) -> Unit, sinOido: () -> Unit) {
        callar(); responde = null; dictado = ""; microfono = 0f; this.alOir = alOir; this.sinOido = sinOido; ola = Ola.OYE
        val bien = runCatching {
            val o = oido ?: android.speech.SpeechRecognizer.createSpeechRecognizer(c).also { oido = it; it.setRecognitionListener(alEscuchar) }
            o.startListening(Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH).putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL, android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE, "es-CO").putExtra(android.speech.RecognizerIntent.EXTRA_PARTIAL_RESULTS, true).putExtra(android.speech.RecognizerIntent.EXTRA_CALLING_PACKAGE, c.packageName))
        }.isSuccess
        if (bien) mano.postDelayed(tarda, 5000) else otroOido()
    }
    fun dejarDeOir() { mano.removeCallbacks(tarda); alOir = null; sinOido = null; microfono = 0f; if (ola == Ola.OYE || ola == Ola.PIENSA) { ola = Ola.QUIETA; runCatching { oido?.cancel() } } }
    private fun otroOido() { val f = sinOido; dejarDeOir(); runCatching { oido?.destroy() }; oido = null; f?.invoke() }
    private val alEscuchar = object : android.speech.RecognitionListener {
        override fun onReadyForSpeech(b: android.os.Bundle?) = mano.removeCallbacks(tarda)
        override fun onBeginningOfSpeech() = mano.removeCallbacks(tarda)
        override fun onRmsChanged(db: Float) { mano.removeCallbacks(tarda); microfono = ((db + 1.5f) / 11f).coerceIn(0f, 1f) }   // los servicios de voz mandan entre -2 y 10
        override fun onBufferReceived(b: ByteArray?) {}
        override fun onEndOfSpeech() { microfono = 0f; if (ola == Ola.OYE && alOir != null) ola = Ola.PIENSA }
        override fun onPartialResults(b: android.os.Bundle?) { texto(b)?.let { if (alOir != null) dictado = it } }
        override fun onEvent(q: Int, b: android.os.Bundle?) {}
        override fun onResults(b: android.os.Bundle?) { val f = alOir ?: return; val t = texto(b) ?: dictado; dejarDeOir(); if (t.isBlank()) decir("No te entendí. ¿Me lo repites?") else f(t) }
        override fun onError(q: Int) {
            if (alOir == null) return
            when (q) {
                android.speech.SpeechRecognizer.ERROR_NO_MATCH, android.speech.SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> { val t = dictado; val f = alOir; dejarDeOir(); if (t.isNotBlank()) f?.invoke(t) else decir("No te oí. Toca el micrófono y háblame") }
                android.speech.SpeechRecognizer.ERROR_NETWORK, android.speech.SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> { dejarDeOir(); decir("Sin internet no te entiendo. Escríbeme") }
                else -> otroOido()
            }
        }
        private fun texto(b: android.os.Bundle?) = b?.getStringArrayList(android.speech.SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()?.trim()?.takeIf { it.isNotEmpty() }
    }
    private fun intento(i: Intent, bien: String) = decir(if (runCatching { c.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }.isSuccess) bien else "Este celular no tiene con qué hacerlo")

    /** Hace lo pedido y contesta. Devuelve lo que tiene que hacer la pantalla: "ajustes", "pc", "inicio", "salir" o nada. */
    fun pide(dicho: String): String? {
        when (val o = entiende(dicho)) {
            is Orden.Abrir -> buscarApp(o.app, apps)?.let { responde = "Abriendo ${it.nombre}"; abrir(it) } ?: decir("No tienes una app llamada ${o.app}")
            is Orden.Fijar -> buscarApp(o.app, apps)?.let { if (it.id in barra) decir("${it.nombre} ya está en la barra") else { fijar(it); if (it.id in barra) decir("Puse ${it.nombre} en la barra") } } ?: decir("No tienes una app llamada ${o.app}")
            is Orden.Buscar -> { responde = "Buscando ${o.que}"; buscarEnGoogle(o.que) }
            is Orden.Volumen -> { val v = o.a?.div(100f) ?: (volumen + o.mas / 100f).coerceIn(0f, 1f); ponerVolumen(v); decir("Volumen al ${Math.round(v * 100)}") }
            is Orden.Linterna -> if (ponerLinterna(o.si)) decir(if (o.si) "Linterna prendida" else "Linterna apagada")
            is Orden.Temporizador -> intento(Intent(android.provider.AlarmClock.ACTION_SET_TIMER).putExtra(android.provider.AlarmClock.EXTRA_LENGTH, o.segundos).putExtra(android.provider.AlarmClock.EXTRA_SKIP_UI, true), "Temporizador de " + when { o.segundos % 3600 == 0 -> "${o.segundos / 3600} h"; o.segundos % 60 == 0 -> "${o.segundos / 60} min"; else -> "${o.segundos} s" })
            is Orden.Alarma -> intento(Intent(android.provider.AlarmClock.ACTION_SET_ALARM).putExtra(android.provider.AlarmClock.EXTRA_HOUR, o.h).putExtra(android.provider.AlarmClock.EXTRA_MINUTES, o.m).putExtra(android.provider.AlarmClock.EXTRA_SKIP_UI, true), "Alarma a las %d:%02d".format(o.h, o.m))
            is Orden.Musica -> if (cancion == null) decir("No hay nada sonando") else { musica(o.q); responde = "Listo" }
            is Orden.Fondo -> { ponerFondo(o.id); decir("Fondo cambiado") }
            is Orden.Anotar -> { anotar(o.que); decir("Anotado") }
            is Orden.Ir -> intento(Intent(Intent.ACTION_VIEW, Uri.parse("geo:0,0?q=" + Uri.encode(o.a))), "Buscando ${o.a} en el mapa")
            is Orden.Llamar -> intento(Intent(Intent.ACTION_DIAL, Uri.parse("tel:" + Uri.encode(o.numero))), "Toca el botón para llamar") // marcar lo decide la persona
            Orden.Hora -> decir("Son las " + java.text.SimpleDateFormat(if (android.text.format.DateFormat.is24HourFormat(c)) "HH:mm" else "h:mm", Locale("es")).format(java.util.Date()))
            Orden.Bateria -> decir("Tienes $bateria por ciento" + if (cargando) " y está cargando" else "")
            Orden.Ayuda -> decir("Puedo abrir apps, buscar, anotar, poner alarmas, y manejar la música, el volumen y la linterna")
            Orden.Pc -> { responde = null; return "pc" }
            Orden.Ajustes -> { responde = null; return "ajustes" }
            Orden.Inicio -> { responde = null; return "inicio" }
            Orden.Salir -> { responde = null; return "salir" }
            null -> decir("Eso todavía no lo sé hacer. Di «busca» y lo miro en Google")
        }
        return null
    }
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
        volumen = audio.getStreamVolume(android.media.AudioManager.STREAM_MUSIC).toFloat() / audio.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC).coerceAtLeast(1)
        calla = avisos.currentInterruptionFilter.let { it != NotificationManager.INTERRUPTION_FILTER_ALL && it != NotificationManager.INTERRUPTION_FILTER_UNKNOWN }
        runCatching { camaras.registerTorchCallback(alPrender, null) }
        c.registerReceiver(receptor, IntentFilter(Intent.ACTION_BATTERY_CHANGED))?.let(::leerBateria)
        c.registerReceiver(receptorApps, IntentFilter().apply { addAction(Intent.ACTION_PACKAGE_ADDED); addAction(Intent.ACTION_PACKAGE_REMOVED); addDataScheme("package") })
        cambioApps++
        permisoMusica = Settings.Secure.getString(c.contentResolver, "enabled_notification_listeners").orEmpty().split(":").any { ComponentName.unflattenFromString(it) == oyente }
        if (permisoMusica) runCatching { sesiones.addOnActiveSessionsChangedListener(alCambiar, oyente); elegir(sesiones.getActiveSessions(oyente)) } else elegir(emptyList())
        c.getSystemService(NotificationManager::class.java).cancel(1)
    }
    fun pausar() {
        enPantalla = false; dejarDeOir(); callar(); responde = null; runCatching { camaras.unregisterTorchCallback(alPrender) }
        runCatching { c.unregisterReceiver(receptor) }; runCatching { c.unregisterReceiver(receptorApps) }
        runCatching { sesiones.removeOnActiveSessionsChangedListener(alCambiar) }; control?.unregisterCallback(rc); control = null
    }
    /** Aviso fijo para volver a Onda con un toque mientras hay otra app adelante. */
    fun avisoVolver() {
        val m = c.getSystemService(NotificationManager::class.java)
        m.createNotificationChannel(NotificationChannel("volver", "Volver a Onda", NotificationManager.IMPORTANCE_LOW))
        val i = PendingIntent.getActivity(c, 0, Intent(c, Principal::class.java), PendingIntent.FLAG_IMMUTABLE)
        val s = PendingIntent.getActivity(c, 1, Intent(c, Principal::class.java).setAction("salir"), PendingIntent.FLAG_IMMUTABLE)
        runCatching { m.notify(1, Notification.Builder(c, "volver").setSmallIcon(R.drawable.ic_onda_frente).setContentTitle("Onda sigue abierta").setContentText("Toca para volver a tu escritorio").setContentIntent(i).setOngoing(true).addAction(Notification.Action.Builder(null, "Salir", s).build()).build()) }
    }
    fun quitarAviso() = c.getSystemService(NotificationManager::class.java).cancel(1)
}
