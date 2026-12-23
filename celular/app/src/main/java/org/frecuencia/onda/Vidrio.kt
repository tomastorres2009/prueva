package org.frecuencia.onda

import android.graphics.BitmapShader
import android.graphics.Paint
import android.graphics.RuntimeShader
import android.graphics.Shader
import android.os.Build
import androidx.annotation.RequiresApi
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

private const val LENTE = """
uniform shader img; uniform float2 tam; uniform float2 org; uniform float2 esc;
uniform float rad; uniform float bis; uniform float des; uniform float px; uniform float4 tinte;
float sd(float2 p, float2 b){ float2 q = abs(p) - b + rad; return min(max(q.x, q.y), 0.0) + length(max(q, float2(0.0))) - rad; }
half4 main(float2 c){
  float2 b = tam * 0.5; float2 p = c - b; float d = sd(p, b);
  if (d > 1.0) return half4(0.0);
  float2 g = float2(sd(p + float2(1.0, 0.0), b) - sd(p - float2(1.0, 0.0), b), sd(p + float2(0.0, 1.0), b) - sd(p - float2(0.0, 1.0), b));
  float2 n = g / max(length(g), 0.001);
  float k = clamp(1.0 + d / bis, 0.0, 1.0); k = k * k;
  float3 f = float3(img.eval((org + c - n * k * des) * esc).rgb);
  float l = dot(f, float3(0.3, 0.59, 0.11));
  f = clamp(mix(float3(l), f, 1.3), 0.0, 1.0);
  f = mix(f, tinte.rgb, tinte.a);
  float luz = 0.22 + 0.78 * pow(abs(dot(n, float2(-0.6, -0.8))), 2.0);
  f += k * 0.07 + smoothstep(-1.8 * px, -0.3 * px, d) * luz * 0.55;
  float a = clamp(0.5 - d, 0.0, 1.0);
  return half4(half3(clamp(f, 0.0, 1.0) * a), half(a));
}"""

@RequiresApi(33)
private class Lente {
    val s = RuntimeShader(LENTE); val p = Paint()
    private var de: android.graphics.Bitmap? = null
    fun mapa(b: android.graphics.Bitmap) { if (de !== b) { de = b; s.setInputShader("img", BitmapShader(b, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP).apply { filterMode = BitmapShader.FILTER_MODE_LINEAR }) } }
}

val VENTANA = Color(0x80181230)
val TARJETA = Color(0x66281A42)
val ELEGIDO = Color(0xA38877B0)
val CLARO = Color(0x8059467C)

/** Panel de vidrio: curva el fondo en los bordes como una lente. Sin Android 13 usa un color translúcido. */
@Composable
fun Modifier.vidrio(radio: Dp = 22.dp, tinte: Color = TARJETA, sombra: Dp = 0.dp): Modifier {
    var org by remember { mutableStateOf(Offset.Zero) }
    val lente = remember { if (Build.VERSION.SDK_INT >= 33) Lente() else null }
    val forma = RoundedCornerShape(radio)
    return this.then(if (sombra > 0.dp) Modifier.shadow(sombra, forma, clip = false) else Modifier)
        .onGloballyPositioned { org = it.positionInRoot() }
        .drawBehind {
            val m = Trasfondo.mapa; val r = radio.toPx().coerceAtMost(size.minDimension / 2)
            if (Build.VERSION.SDK_INT >= 33 && lente != null && m != null) {
                val t = Trasfondo.pantalla; val bis = minOf(22.dp.toPx(), size.minDimension * .42f)
                lente.mapa(m)
                lente.s.setFloatUniform("tam", size.width, size.height); lente.s.setFloatUniform("org", org.x, org.y)
                lente.s.setFloatUniform("esc", m.width.toFloat() / t.width, m.height.toFloat() / t.height)
                lente.s.setFloatUniform("rad", r); lente.s.setFloatUniform("bis", bis); lente.s.setFloatUniform("des", bis * 1.5f)
                lente.s.setFloatUniform("px", 1.dp.toPx()); lente.s.setFloatUniform("tinte", tinte.red, tinte.green, tinte.blue, tinte.alpha)
                lente.p.shader = lente.s
                drawIntoCanvas { it.nativeCanvas.drawRect(0f, 0f, size.width, size.height, lente.p) }
            } else {
                drawRoundRect(if (tinte == VENTANA) Color(0xE62A1C38) else tinte, cornerRadius = CornerRadius(r))
                drawRoundRect(Brush.linearGradient(listOf(Color(0xAAFFFFFF), Color(0x22FFFFFF), Color(0x66FFFFFF))), cornerRadius = CornerRadius(r), style = Stroke(1.dp.toPx()))
            }
        }.clip(forma)
}
