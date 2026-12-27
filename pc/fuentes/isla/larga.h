#pragma once
#include <QImage>
#include <QList>
#include <cstring>
// Pega una pagina mientras se desplaza: busca cuanto se movio cada foto nueva respecto de la anterior y agrega solo lo que falta.
class Larga
{
public:
    void empieza(const QImage &i) { antes = firma(i); w = i.width(); h = i.height(); todo = i.convertToFormat(QImage::Format_RGB32); alto = h; pie = 0; cabeza = 0; quietas = false; }
    // Devuelve cuantas filas agrego; -1 si no reconocio la foto (se desplazo de mas o cambio la pagina).
    int suma(const QImage &n)
    {
        if (n.width() != w || n.height() != h || alto > 30000) return -1;
        const QList<quint8> s = firma(n);
        if (dif(antes, 0, s, 0, h) < 0.6) return 0;
        if (!quietas) {     // lo que no se mueve arriba y abajo (menus, barras) va una sola vez
            const int tope = h * 2 / 5;
            while (cabeza < tope && dif(antes, cabeza, s, cabeza, 1) < 1.2) ++cabeza;
            while (pie < tope && dif(antes, h - 1 - pie, s, h - 1 - pie, 1) < 1.2) ++pie;
            quietas = true;
        }
        const int m = h - cabeza - pie; double mejor = 1e9; int d = -1;
        for (int k = 1; k <= m - qMax(24, m / 12); ++k) {
            // Primero una muestra; solo si promete, la comparacion completa
            const int c = m - k; double x = 0; const int salto = qMax(1, c / 40); int q = 0;
            for (int f = 0; f < c; f += salto, ++q) x += dif(antes, cabeza + k + f, s, cabeza + f, 1);
            if (x / q > qMin(9.0, mejor + 3)) continue;
            if (const double y = dif(antes, cabeza + k, s, cabeza, c); y < mejor) { mejor = y; d = k; }
        }
        if (d < 1 || mejor > 6) return -1;
        QImage otra(w, alto + d, QImage::Format_RGB32); const QImage r = n.convertToFormat(QImage::Format_RGB32);
        const int hasta = alto - pie;
        for (int f = 0; f < hasta; ++f) memcpy(otra.scanLine(f), todo.constScanLine(f), size_t(w) * 4);
        for (int f = 0; f < d + pie; ++f) memcpy(otra.scanLine(hasta + f), r.constScanLine(h - pie - d + f), size_t(w) * 4);
        todo = otra; alto += d; antes = s; return d;
    }
    QImage todo;
private:
    // Cada fila, resumida en 48 promedios de gris. El borde derecho no cuenta: ahi se mueve la barra de desplazamiento.
    static constexpr int N = 48;
    static QList<quint8> firma(const QImage &i)
    {
        const QImage g = i.convertToFormat(QImage::Format_Grayscale8); const int w = qMax(N, g.width() - 24); QList<quint8> r(qsizetype(g.height()) * N);
        for (int y = 0; y < g.height(); ++y) { const uchar *p = g.constScanLine(y);
            for (int c = 0; c < N; ++c) { const int a = c * w / N, b = qMin(g.width(), qMax(a + 1, (c + 1) * w / N)); int s = 0; for (int x = a; x < b; ++x) s += p[x]; r[qsizetype(y) * N + c] = quint8(b > a ? s / (b - a) : 0); } }
        return r;
    }
    static double dif(const QList<quint8> &a, int fa, const QList<quint8> &b, int fb, int filas)
    {
        const quint8 *p = a.constData() + qsizetype(fa) * N, *q = b.constData() + qsizetype(fb) * N; const qsizetype n = qsizetype(filas) * N; qint64 s = 0;
        for (qsizetype i = 0; i < n; ++i) s += qAbs(int(p[i]) - int(q[i]));
        return n ? double(s) / double(n) : 1e9;
    }
    QList<quint8> antes; int w = 0, h = 0, alto = 0, cabeza = 0, pie = 0; bool quietas = false;
};
