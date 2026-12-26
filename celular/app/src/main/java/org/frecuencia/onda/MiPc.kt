package org.frecuencia.onda

import android.annotation.SuppressLint
import android.app.DownloadManager
import android.content.Context
import android.content.Intent
import android.graphics.Color as Tinta
import android.net.Uri
import android.os.Environment
import android.view.ViewGroup
import android.webkit.URLUtil
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.codescanner.GmsBarcodeScannerOptions
import com.google.mlkit.vision.codescanner.GmsBarcodeScanning

const val PUERTO_ARCHIVOS = 47800
const val PUERTO_PANTALLA = 47801

/**
 * Los dos únicos enlaces que Onda abre adentro: los que muestra una PC con Onda en la red de la casa.
 * Cualquier otra cosa (una página de internet, otra dirección, otro puerto) devuelve null, aunque venga en un código.
 */
fun enlaceDePc(t: String): String? {
    val m = Regex("http://(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3}):($PUERTO_ARCHIVOS|$PUERTO_PANTALLA)/([A-Za-z0-9_-]{8,64})/?").matchEntire(t.trim()) ?: return null
    val (a, b, c, d) = m.groupValues.slice(1..4).map { it.toInt() }
    if (listOf(a, b, c, d).any { it > 255 }) return null
    if (!(a == 10 || (a == 192 && b == 168) || (a == 172 && b in 16..31))) return null
    return "http://$a.$b.$c.$d:${m.groupValues[5]}/${m.groupValues[6]}" + if (m.groupValues[5].toInt() == PUERTO_PANTALLA) "/" else ""
}
/** Dentro de la página solo se puede ir a la misma PC y con la misma llave. */
fun mismaPc(base: String, otra: String): Boolean { val b = base.trimEnd('/'); return otra == b || otra.startsWith("$b/") }

/** El nombre que manda la PC, con tildes. Las carpetas y los puntos del comienzo se quitan. */
fun nombreDeBajada(cabecera: String?, url: String, tipo: String?): String {
    val n = Regex("filename\\*=UTF-8''([^;]+)", RegexOption.IGNORE_CASE).find(cabecera.orEmpty())?.let { runCatching { Uri.decode(it.groupValues[1]) }.getOrNull() }
    return (n ?: URLUtil.guessFileName(url, cabecera, tipo)).replace(Regex("[\\u0000-\\u001f/\\\\:*?\"<>|]"), "_").trimStart('.').take(120).ifBlank { "archivo" }
}

/** Lee el código con la cámara de los Servicios de Google: Onda no pide el permiso de cámara ni ve la imagen. */
fun leerCodigo(c: Context, bien: (String) -> Unit, mal: (String) -> Unit) = runCatching {
    GmsBarcodeScanning.getClient(c, GmsBarcodeScannerOptions.Builder().setBarcodeFormats(Barcode.FORMAT_QR_CODE).enableAutoZoom().build()).startScan()
        .addOnSuccessListener { it.rawValue?.let(bien) }.addOnFailureListener { mal("El lector se está preparando. Prueba otra vez en un minuto, o pega el enlace") }
}.onFailure { mal("Este celular no tiene el lector. Pega el enlace") }.let { }

/** La ventana «Mi PC»: cómo conectarse, y el código o el enlace. */
@Composable
fun MiPc(e: Estado, leer: () -> Unit, abrir: (String) -> Unit) = Row(Modifier.fillMaxSize().padding(12.dp, 0.dp, 12.dp, 12.dp), Arrangement.spacedBy(12.dp)) {
    val foco = LocalFocusManager.current; var enlace by remember { mutableStateOf("") }
    Column(Modifier.weight(1f).fillMaxHeight().vidrio(20.dp).padding(17.dp, 13.dp).verticalScroll(rememberScrollState()), Arrangement.spacedBy(9.dp)) {
        Txt("En tu PC con Onda", tam = 15.sp, peso = 600)
        Paso("pc", "Verla y manejarla", "Ajustes, Red y Bluetooth, Ver esta PC desde el celular.", e.acento)
        Paso("archivo", "Pasar archivos", "Abre Compartir y toca Código QR.", e.acento)
        Txt("Los dos tienen que estar en el mismo wifi. Necesita Onda 0.19 o más nueva en la PC.", tam = 13.sp, color = SUAVE, lineas = 3)
    }
    Column(Modifier.weight(1f).fillMaxHeight().vidrio(20.dp).padding(17.dp, 13.dp).verticalScroll(rememberScrollState()), Arrangement.spacedBy(10.dp)) {
        Txt("Conectar", tam = 15.sp, peso = 600)
        Row(Modifier.fillMaxWidth().heightIn(min = 58.dp).toque(f = leer).vidrio(18.dp, e.acento.copy(alpha = .8f)).padding(15.dp, 10.dp), Arrangement.spacedBy(13.dp), Alignment.CenterVertically) { Icono("qr", 26.dp); Txt("Leer el código de la PC", tam = 15.sp, peso = 600, lineas = 2) }
        CampoTexto(enlace, { enlace = it.take(160) }, "O pega aquí el enlace", Modifier.fillMaxWidth(), ImeAction.Go, enlace = true) { foco.clearFocus(); if (enlace.isNotBlank()) { abrir(enlace); enlace = "" } }
        if (e.avisoPc.isNotEmpty()) Txt(e.avisoPc, tam = 13.sp, peso = 500, lineas = 4)
    }
}
@Composable
private fun Paso(n: String, t: String, s: String, color: Color) = Row(horizontalArrangement = Arrangement.spacedBy(11.dp)) {
    Ficha(n, color, 30.dp)
    Column(Modifier.weight(1f)) { Txt(t, peso = 600); Txt(s, tam = 13.sp, color = SUAVE, lineas = 3) }
}

/** La PC a pantalla completa. Es la misma página que la PC le da a cualquier navegador, pero sin barras y sin salir de Onda. */
@SuppressLint("SetJavaScriptEnabled")
@Composable
fun PantallaPc(enlace: String, e: Estado, cerrar: () -> Unit) {
    var carga by remember(enlace) { mutableStateOf(true) }; var falla by remember(enlace) { mutableStateOf("") }; var hoja by remember { mutableStateOf<WebView?>(null) }
    var espera by remember { mutableStateOf<ValueCallback<Array<Uri>>?>(null) }
    val elegir = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { r -> espera?.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(r.resultCode, r.data)); espera = null }
    val pantalla = enlace.contains(":$PUERTO_PANTALLA/")
    Box(Modifier.fillMaxSize().background(Color(0xFF120A1E)).tapa()) {
        AndroidView({ c -> WebView(c).apply {
            layoutParams = ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT); setBackgroundColor(Tinta.rgb(18, 10, 30)); keepScreenOn = pantalla; overScrollMode = WebView.OVER_SCROLL_NEVER
            settings.run { javaScriptEnabled = true; cacheMode = android.webkit.WebSettings.LOAD_NO_CACHE; allowFileAccess = false; allowContentAccess = false; setGeolocationEnabled(false); setSupportZoom(false); mediaPlaybackRequiresUserGesture = true }
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(v: WebView, r: WebResourceRequest) = !mismaPc(enlace, r.url.toString())   // true = no se sigue
                override fun shouldInterceptRequest(v: WebView, r: WebResourceRequest) = if (mismaPc(enlace, r.url.toString()) || r.url.scheme in listOf("blob", "data")) null else WebResourceResponse("text/plain", "utf-8", 403, "No", emptyMap(), null)
                override fun onPageFinished(v: WebView, u: String) { carga = false; if (pantalla) { v.evaluateJavascript("(()=>{const p=document.getElementById('p');if(p)p.style.display='none'})()", null); v.requestFocus() } }   // ya está a pantalla completa
                override fun onReceivedError(v: WebView, r: WebResourceRequest, x: WebResourceError) { if (r.isForMainFrame) { carga = false; falla = "No encuentro tu PC. Mira que esté prendida, en el mismo wifi, y con el código todavía a la vista." } }
                override fun onReceivedHttpError(v: WebView, r: WebResourceRequest, x: WebResourceResponse) { if (r.isForMainFrame) { carga = false; falla = if (x.statusCode == 403) "Ya hay otro aparato conectado a tu PC." else "Ese código ya no sirve. Pide uno nuevo en la PC." } }
            }
            webChromeClient = object : WebChromeClient() {
                override fun onShowFileChooser(v: WebView, f: ValueCallback<Array<Uri>>, p: FileChooserParams): Boolean {
                    espera?.onReceiveValue(null); espera = f
                    return runCatching { elegir.launch(p.createIntent().apply { type = "*/*"; if (p.mode == FileChooserParams.MODE_OPEN_MULTIPLE) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true) }) }.onFailure { espera = null }.isSuccess
                }
            }
            setDownloadListener { u, _, cabecera, tipo, _ -> if (mismaPc(enlace, u)) e.bajarDePc(u, nombreDeBajada(cabecera, u, tipo), tipo) }
            loadUrl(enlace); hoja = this
        } }, Modifier.fillMaxSize().then(if (pantalla) Modifier else Modifier.windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(top = 52.dp)), onRelease = { it.stopLoading(); it.loadUrl("about:blank"); it.destroy() })
        AnimatedVisibility(carga || falla.isNotEmpty(), enter = fadeIn(), exit = fadeOut()) {
            Column(Modifier.fillMaxSize().background(Color(0xFF1B0F2C)).padding(40.dp), Arrangement.spacedBy(12.dp, Alignment.CenterVertically), Alignment.CenterHorizontally) {
                Esfera(58.dp, ola = if (falla.isEmpty()) Ola.PIENSA else Ola.QUIETA); Txt(if (falla.isEmpty()) "Buscando tu PC" else "No se pudo conectar", tam = 20.sp, peso = 600)
                if (falla.isNotEmpty()) { Txt(falla, Modifier.widthIn(max = 440.dp), color = SUAVE, lineas = 3, centro = true)
                    Row(Modifier.padding(top = 6.dp), Arrangement.spacedBy(10.dp)) { Boton("Volver") { cerrar() }; Boton("Probar otra vez", e.acento.copy(alpha = .85f)) { falla = ""; carga = true; hoja?.loadUrl(enlace) } } }
            }
        }
        Row(Modifier.align(Alignment.TopStart).windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)).padding(10.dp).toque("Volver a Onda", f = cerrar).vidrio(18.dp, Color(0x99140C22)).padding(12.dp, 8.dp), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) { Icono("volver", 18.dp); if (!pantalla) Txt("Onda", peso = 600) }
    }
}

fun bajar(c: Context, url: String, nombre: String, tipo: String?) = c.getSystemService(DownloadManager::class.java).enqueue(DownloadManager.Request(Uri.parse(url)).setTitle(nombre).setDescription("Desde tu PC")
    .setMimeType(tipo?.takeIf { it != "application/octet-stream" } ?: android.webkit.MimeTypeMap.getSingleton().getMimeTypeFromExtension(nombre.substringAfterLast('.', "").lowercase()))
    .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED).setAllowedOverRoaming(false).setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, nombre))
