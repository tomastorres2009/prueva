// La pagina larga: una pagina inventada se desplaza a saltos, con menu fijo arriba y barra fija abajo, y tiene que quedar pegada igual a la original.
//   g++ -std=c++20 -O2 -fPIC -I../fuentes/isla captura_larga.cpp $(pkg-config --cflags --libs Qt6Gui) && ./a.out
#include "larga.h"
#include <QElapsedTimer>
#include <QGuiApplication>
#include <QPainter>
#include <QRandomGenerator>
#include <cstdio>
int main(int c, char **v)
{
    qputenv("QT_QPA_PLATFORM", "offscreen"); QGuiApplication a(c, v); int malos = 0;
    for (int caso = 0; caso < 6; ++caso) {
        QRandomGenerator r(caso + 1); const int W = 900, H = 640, arriba = caso % 2 ? 56 : 0, abajo = caso > 2 ? 40 : 0, P = 5200;
        QImage pag(W, P, QImage::Format_RGB32); pag.fill(caso == 5 ? QColor(24, 24, 28) : Qt::white); QPainter p(&pag); p.setPen(caso == 5 ? Qt::lightGray : Qt::black);
        for (int y = 20, n = 0; y < P - 20; y += r.bounded(17, 30), ++n) { QString t; for (int k = r.bounded(3, 90); k > 0; --k) t += QChar('a' + r.bounded(26)); if (n % 23 == 7) { p.fillRect(40, y, r.bounded(200, 800), 120, QColor::fromHsv(r.bounded(360), 160, 200)); y += 120; } else p.drawText(40, y, t); }
        p.end();
        auto foto = [&](int y) { QImage i = pag.copy(0, y, W, H); QPainter q(&i); if (arriba) { q.fillRect(0, 0, W, arriba, QColor(60, 90, 200)); q.setPen(Qt::white); q.drawText(20, 34, "Menu fijo de la pagina"); } if (abajo) { q.fillRect(0, H - abajo, W, abajo, QColor(30, 30, 30)); q.setPen(Qt::white); q.drawText(20, H - 14, "Barra fija"); }
            q.fillRect(W - 12, y * H / P, 10, 60, Qt::gray); return i; };      // la barra de desplazamiento tambien se mueve
        Larga l; l.empieza(foto(0)); int y = 0, n = 0; QElapsedTimer t; qint64 peor = 0;
        while (y < P - H) { const int d = r.bounded(4) ? r.bounded(3, 260) : 0; y = qMin(P - H, y + d); t.start(); const int s = l.suma(foto(y)); peor = qMax(peor, t.elapsed()); ++n; if (s != 0 && s != d && y < P - H) { std::printf("  caso %d: movi %d y entendio %d\n", caso, d, s); ++malos; break; } }
        // De mas: un salto mas grande que la pantalla no se inventa nada
        QImage salto(W, H, QImage::Format_RGB32); salto.fill(QColor(200, 40, 90)); const bool honesto = l.suma(salto) == -1;
        const QImage q = l.todo; double dif = 0; const int hasta = q.height() - abajo;
        for (int f = arriba; f < hasta; ++f) for (int x = 0; x < W - 14; x += 7) dif += qAbs(qGray(q.pixel(x, f)) - qGray(pag.pixel(x, f)));
        dif /= double(hasta - arriba) * (W / 7); const bool bien = q.height() == P && dif < 0.5 && honesto; malos += !bien;
        std::printf("%s caso %d: %d fotos, alto %d de %d, diferencia %.2f, la mas lenta %lld ms\n", bien ? "BIEN" : "MAL ", caso, n, q.height(), P, dif, peor);
    }
    std::printf("MALOS: %d\n", malos); return malos != 0;
}
