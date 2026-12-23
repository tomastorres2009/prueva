package org.frecuencia.onda

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.SurfaceTexture
import android.media.MediaMetadataRetriever
import android.media.MediaPlayer
import android.net.Uri
import android.view.Surface
import android.view.TextureView
import androidx.compose.animation.Crossfade
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.viewinterop.AndroidView
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

class Escena(val id: String, val nombre: String, val foto: Int, val video: Int)

val ESCENAS = listOf(
    Escena("atardecer", "Atardecer", R.drawable.fondo_atardecer, R.raw.atardecer),
    Escena("aurora", "Aurora", R.drawable.fondo_aurora, R.raw.aurora),
    Escena("lago", "Lago", R.drawable.fondo_lago, R.raw.lago),
)

/** Copia chica y desenfocada del fondo: el vidrio la usa en vez de capturar la pantalla, que sería mucho más lento. */
object Trasfondo {
    var mapa by mutableStateOf<Bitmap?>(null)
    var pantalla by mutableStateOf(IntSize(1, 1))
}

/** Recorta al centro para que la copia calce con lo que se ve en pantalla. */
fun achicar(b: Bitmap, ancho: Int, proporcion: Float): Bitmap {
    val alto = (ancho / proporcion).toInt().coerceAtLeast(2)
    val e = maxOf(ancho.toFloat() / b.width, alto.toFloat() / b.height)
    val m = Matrix().apply { setScale(e, e); postTranslate((ancho - b.width * e) / 2, (alto - b.height * e) / 2) }
    return Bitmap.createBitmap(ancho, alto, Bitmap.Config.ARGB_8888).also { Canvas(it).drawBitmap(b, m, Paint(Paint.FILTER_BITMAP_FLAG)) }
}

/** Desenfoque de caja en dos pasadas por eje; el costo no depende del radio. */
fun desenfocar(b: Bitmap, r: Int): Bitmap {
    val w = b.width; val h = b.height
    var a = IntArray(w * h).also { b.getPixels(it, 0, w, 0, 0, w, h) }
    var t = IntArray(w * h)
    fun pasada(o: IntArray, d: IntArray, largo: Int, lineas: Int) {
        val n = 2 * r + 1
        for (y in 0 until lineas) {
            var sr = 0; var sg = 0; var sb = 0
            for (i in -r..r) { val p = o[y * largo + i.coerceIn(0, largo - 1)]; sr += p shr 16 and 255; sg += p shr 8 and 255; sb += p and 255 }
            for (x in 0 until largo) {
                d[x * lineas + y] = (255 shl 24) or (sr / n shl 16) or (sg / n shl 8) or (sb / n) // sale traspuesto
                val e = o[y * largo + (x + r + 1).coerceAtMost(largo - 1)]; val s = o[y * largo + (x - r).coerceAtLeast(0)]
                sr += (e shr 16 and 255) - (s shr 16 and 255); sg += (e shr 8 and 255) - (s shr 8 and 255); sb += (e and 255) - (s and 255)
            }
        }
    }
    repeat(2) { pasada(a, t, w, h); val x = a; a = t; t = x; pasada(a, t, h, w); val z = a; a = t; t = z }
    return Bitmap.createBitmap(a, w, h, Bitmap.Config.ARGB_8888)
}

private fun leerPropio(c: Context, uri: Uri, video: Boolean): Bitmap? = runCatching {
    if (video) MediaMetadataRetriever().run { try { setDataSource(c, uri); getScaledFrameAtTime(0, MediaMetadataRetriever.OPTION_CLOSEST_SYNC, 1600, 1600) } finally { release() } }
    else {
        val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        c.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, o) }
        o.inSampleSize = Integer.highestOneBit((maxOf(o.outWidth, o.outHeight) / 2400).coerceAtLeast(1)); o.inJustDecodeBounds = false
        c.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, o) }
    }
}.getOrNull()

@Composable
fun FondoVivo(e: Estado) {
    val c = LocalContext.current
    val tam = Trasfondo.pantalla
    var foto by remember { mutableStateOf<Bitmap?>(null) }
    val escena = ESCENAS.find { it.id == e.fondo } ?: ESCENAS[0]
    val propio = if (e.fondo == "propio") e.fondoPropio else ""
    LaunchedEffect(e.fondo, propio, tam) {
        if (tam.width < 2) return@LaunchedEffect
        val (b, v) = withContext(Dispatchers.Default) {
            val b = (if (propio.isNotEmpty()) leerPropio(c, Uri.parse(propio), e.propioEsVideo) else null) ?: BitmapFactory.decodeResource(c.resources, escena.foto)
            b to desenfocar(achicar(b, 480, tam.width.toFloat() / tam.height), 4)
        }
        foto = b; Trasfondo.mapa = v
    }
    Box(Modifier.fillMaxSize().onSizeChanged { Trasfondo.pantalla = it }) {
        Crossfade(foto, animationSpec = tween(600), label = "fondo") { f -> f?.let { Image(remember(it) { it.asImageBitmap() }, null, Modifier.fillMaxSize(), contentScale = ContentScale.Crop) } }
        val uri = if (propio.isNotEmpty()) (if (e.propioEsVideo) Uri.parse(propio) else null) else Uri.parse("android.resource://${c.packageName}/${escena.video}")
        if (e.videoActivo && e.enPantalla && uri != null) key(uri) { Video(uri, e) }
    }
}

@Composable
private fun Video(uri: Uri, e: Estado) {
    val c = LocalContext.current
    var vista by remember { mutableStateOf<TextureView?>(null) }
    var andando by remember { mutableStateOf(false) }
    AndroidView(factory = {
        TextureView(it).apply {
            alpha = 0f
            var mp: MediaPlayer? = null
            surfaceTextureListener = object : TextureView.SurfaceTextureListener {
                override fun onSurfaceTextureAvailable(s: SurfaceTexture, w: Int, h: Int) {
                    mp = MediaPlayer().apply {
                        runCatching {
                            setDataSource(c, uri); setSurface(Surface(s)); isLooping = true; setVolume(0f, 0f)
                            setOnVideoSizeChangedListener { _, vw, vh ->
                                if (vw > 0 && vh > 0) { val k = maxOf(w.toFloat() / vw, h.toFloat() / vh); setTransform(Matrix().apply { setScale(vw * k / w, vh * k / h, w / 2f, h / 2f) }) }
                            }
                            setOnInfoListener { _, q, _ -> if (q == MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START) { animate().alpha(1f).setDuration(400).start(); andando = true }; false }
                            setOnErrorListener { _, _, _ -> andando = false; true } // queda la foto de atrás
                            setOnPreparedListener { it.start() }; prepareAsync()
                        }
                    }
                }
                override fun onSurfaceTextureSizeChanged(s: SurfaceTexture, w: Int, h: Int) {}
                override fun onSurfaceTextureDestroyed(s: SurfaceTexture): Boolean { mp?.release(); mp = null; andando = false; return true }
                override fun onSurfaceTextureUpdated(s: SurfaceTexture) {}
            }
        }.also { v -> vista = v }
    }, modifier = Modifier.fillMaxSize())
    // Los paneles siguen al video: 8 veces por segundo en completo y una en liviano, para que nunca muestren un cuadro viejo
    LaunchedEffect(andando, e.vidrioCompleto) {
        while (andando) {
            val t = Trasfondo.pantalla
            val b = vista?.takeIf { it.isAvailable }?.getBitmap(240, (240f * t.height / t.width).toInt().coerceAtLeast(2))
            if (b != null) Trasfondo.mapa = withContext(Dispatchers.Default) { desenfocar(b, 2) }
            delay(if (e.vidrioCompleto) 120 else 1000)
        }
    }
}
