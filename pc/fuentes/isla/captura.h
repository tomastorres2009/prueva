// Capturas de la pantalla. La foto se toma primero y se elige despues, sobre la imagen quieta: lo que se ve es lo que queda.
//   org.onda.Isla /org/onda/Captura org.onda.Captura
//     Toma(modo)   entera | elige | ventana | texto | traduce | graba | callada
//     Recorta()    deja elegir una zona y contesta con la ruta del recorte, o vacio si se arrepintio
#pragma once
#include "larga.h"
#include <KWindowEffects>
#include <LayerShellQt/Window>
#include <QtDBus>
#include <QClipboard>
#include <QDateTime>
#include <QDesktopServices>
#include <QDir>
#include <QElapsedTimer>
#include <QFileInfo>
#include <QFontMetricsF>
#include <QGuiApplication>
#include <QImageWriter>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QMutex>
#include <QPainter>
#include <QPainterPath>
#include <QPointer>
#include <QQmlContext>
#include <QQmlEngine>
#include <QProcess>
#include <QQuickImageProvider>
#include <QQuickItem>
#include <QQuickPaintedItem>
#include <QQuickView>
#include <QScreen>
#include <QSettings>
#include <QStandardPaths>
#include <QThreadPool>
#include <QTimer>
#include <fcntl.h>
#include <unistd.h>
using namespace Qt::StringLiterals;

// Las dos imagenes en juego: la pantalla congelada y el recorte terminado, que es el que vuela hacia la isla.
class ProveedorCaptura : public QQuickImageProvider
{
public:
    ProveedorCaptura() : QQuickImageProvider(Image) {}
    QImage requestImage(const QString &id, QSize *t, const QSize &) override
    {
        QMutexLocker k(&llave);
        QImage i = id.startsWith(u'r') ? hecha : foto;
        if (i.isNull()) { i = QImage(1, 1, QImage::Format_ARGB32_Premultiplied); i.fill(Qt::transparent); }
        if (t) *t = i.size();
        return i;
    }
    static inline QMutex llave;
    static inline QImage foto, hecha;
};

struct Trazo { QString que; QColor c; qreal g = 5; QList<QPointF> p; QString t; };

// Lo que se dibuja encima. La misma funcion pinta en la pantalla y en el archivo: salen iguales.
class Marcas : public QQuickPaintedItem
{
    Q_OBJECT
    Q_PROPERTY(QString que MEMBER que)
    Q_PROPERTY(QColor tinta MEMBER tinta)
    Q_PROPERTY(qreal grosor MEMBER grosor)
    Q_PROPERTY(int cuantas READ cuantas NOTIFY cambio)
public:
    explicit Marcas(QQuickItem *p = nullptr) : QQuickPaintedItem(p) { setAntialiasing(true); }
    int cuantas() const { return int(l.size()); }
    Q_INVOKABLE void empieza(qreal x, qreal y) { l << Trazo{que, tinta, grosor, {{x, y}, {x, y}}, {}}; Q_EMIT cambio(); update(); }
    Q_INVOKABLE void sigue(qreal x, qreal y, bool recto = false)
    {
        if (l.isEmpty()) return;
        Trazo &t = l.last(); const QPointF a = t.p.first(); QPointF b(x, y);
        if (t.que == "lapiz"_L1 || (t.que == "marcador"_L1 && !recto)) { if (QLineF(t.p.last(), b).length() > 1.5) t.p << b; }
        else {
            if (recto && (t.que == "flecha"_L1 || t.que == "marcador"_L1)) { QLineF f(a, b); f.setAngle(qRound(f.angle() / 45) * 45); b = f.p2(); }
            else if (recto) { const qreal m = qMax(qAbs(b.x() - a.x()), qAbs(b.y() - a.y())); b = a + QPointF(b.x() < a.x() ? -m : m, b.y() < a.y() ? -m : m); }
            t.p = {a, b};
        }
        update();
    }
    // Un toque sin mover no deja una marca invisible.
    Q_INVOKABLE void suelta()
    {
        if (l.isEmpty()) return;
        const Trazo &t = l.last();
        if (t.que != "numero"_L1 && t.que != "lapiz"_L1 && QLineF(t.p.first(), t.p.last()).length() < 5) { l.removeLast(); Q_EMIT cambio(); update(); }
    }
    Q_INVOKABLE void escribe(qreal x, qreal y, const QString &t) { if (t.trimmed().isEmpty()) return; l << Trazo{u"letra"_s, tinta, grosor, {{x, y}}, t.left(400)}; Q_EMIT cambio(); update(); }
    Q_INVOKABLE void deshace() { if (!l.isEmpty()) { l.removeLast(); Q_EMIT cambio(); update(); } }
    Q_INVOKABLE void limpia() { l.clear(); Q_EMIT cambio(); update(); }
    static int letra(qreal g) { return qRound(12 + g * 2.4); }
    void paint(QPainter *q) override { QMutexLocker k(&ProveedorCaptura::llave); pinta(q, ProveedorCaptura::foto, width()); }
    void pinta(QPainter *q, const QImage &foto, qreal ancho) const
    {
        q->setRenderHint(QPainter::Antialiasing); int n = 0; const qreal e = ancho > 0 ? foto.width() / ancho : 1;
        for (const Trazo &t : l) {
            QPen lap(t.c, t.g, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin); q->setPen(lap); q->setBrush(Qt::NoBrush);
            const QRectF caja = QRectF(t.p.first(), t.p.last()).normalized();
            if (t.que == "lapiz"_L1 || t.que == "marcador"_L1) {
                if (t.que == "marcador"_L1) { QColor c = t.c; c.setAlphaF(0.42f); lap.setColor(c); lap.setWidthF(t.g * 4 + 4); lap.setCapStyle(Qt::FlatCap); q->setPen(lap); }
                QPainterPath r(t.p.first());
                // Por los puntos medios: la linea queda suave aunque la mano vaya rapido
                for (int i = 1; i < t.p.size() - 1; ++i) r.quadTo(t.p[i], (t.p[i] + t.p[i + 1]) / 2);
                r.lineTo(t.p.last() + QPointF(0.01, 0)); q->drawPath(r);
            } else if (t.que == "caja"_L1) q->drawRoundedRect(caja, 4, 4);
            else if (t.que == "aro"_L1) q->drawEllipse(caja);
            else if (t.que == "flecha"_L1) {
                const QLineF f(t.p.first(), t.p.last()); const qreal c = qMin(f.length(), 8 + t.g * 3.2);
                if (f.length() < 1) continue;
                QLineF a = f; a.setLength(qMax<qreal>(0.1, f.length() - c * 0.7)); q->drawLine(a);
                QLineF u(f.p2(), f.p1()), v = u; u.setAngle(u.angle() + 27); u.setLength(c); v.setAngle(v.angle() - 27); v.setLength(c);
                q->setBrush(t.c); q->setPen(QPen(t.c, qMax<qreal>(1, t.g * 0.4), Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin)); q->drawPolygon(QPolygonF{f.p2(), u.p2(), v.p2()});
            } else if (t.que == "tapar"_L1) {
                // Se promedia en cuadros grandes: lo de abajo ya no esta en la imagen y no se puede sacar
                const QRect o = QRectF(caja.x() * e, caja.y() * e, caja.width() * e, caja.height() * e).toAlignedRect() & foto.rect();
                if (o.isEmpty()) continue;
                const int k = qMax(12, qRound(16 * e));
                const QImage chica = foto.copy(o).scaled(qMax(1, o.width() / k), qMax(1, o.height() / k), Qt::IgnoreAspectRatio, Qt::SmoothTransformation);
                q->setRenderHint(QPainter::SmoothPixmapTransform, false); q->drawImage(caja, chica); q->setRenderHint(QPainter::SmoothPixmapTransform);
            } else if (t.que == "numero"_L1) {
                const qreal r = 12 + t.g * 1.3; QFont l(u"Onest"_s); l.setPixelSize(qRound(r * 1.15)); l.setWeight(QFont::DemiBold); q->setFont(l);
                q->setPen(QPen(Qt::white, 2)); q->setBrush(t.c); q->drawEllipse(t.p.first(), r, r);
                q->setPen(claro(t.c) ? Qt::black : Qt::white); q->drawText(QRectF(t.p.first().x() - r, t.p.first().y() - r, 2 * r, 2 * r), Qt::AlignCenter, QString::number(++n));
            } else if (t.que == "letra"_L1) {
                QFont l(u"Onest"_s); l.setPixelSize(letra(t.g)); l.setWeight(QFont::DemiBold); q->setFont(l);
                const QRectF d = QFontMetricsF(l).boundingRect(QRectF(0, 0, 4000, 4000), Qt::AlignLeft | Qt::TextExpandTabs, t.t);
                const QRectF z(t.p.first(), d.size() + QSizeF(16, 10));
                q->setPen(Qt::NoPen); q->setBrush(t.c); q->drawRoundedRect(z, 8, 8); q->setPen(claro(t.c) ? Qt::black : Qt::white); q->drawText(z.adjusted(8, 5, 8, 5), Qt::AlignLeft, t.t);
            }
        }
    }
Q_SIGNALS:
    void cambio();
private:
    static bool claro(const QColor &c) { return 0.299 * c.redF() + 0.587 * c.greenF() + 0.114 * c.blueF() > 0.62; }
    QString que = u"lapiz"_s;
    QColor tinta = QColor(0xff, 0x3b, 0x30);
    qreal grosor = 5;
    QList<Trazo> l;
};

// Pide una foto a KWin. La imagen llega por un tubo; se lee en otro hilo para no trabar la animacion.
class Camara : public QObject
{
    Q_OBJECT
public:
    using QObject::QObject;
    using Listo = std::function<void(const QImage &, const QVariantMap &)>;
    void toma(const QString &metodo, const QVariantList &args, Listo listo)
    {
        int t[2];
        if (pipe2(t, O_CLOEXEC)) { listo({}, {}); return; }
        auto m = QDBusMessage::createMethodCall(u"org.kde.KWin"_s, u"/org/kde/KWin/ScreenShot2"_s, u"org.kde.KWin.ScreenShot2"_s, metodo);
        for (const QVariant &a : args) m << a;
        m << QVariantMap{{u"include-cursor"_s, false}, {u"native-resolution"_s, true}} << QVariant::fromValue(QDBusUnixFileDescriptor(t[1]));
        auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(m, 8000), this);
        ::close(t[1]);
        connect(w, &QDBusPendingCallWatcher::finished, this, [this, listo, sale = t[0]](QDBusPendingCallWatcher *w) {
            w->deleteLater();
            if (w->isError()) { qWarning() << "KWin no dio la foto:" << w->error().message(); ::close(sale); listo({}, {}); return; }
            const QVariantMap d = qdbus_cast<QVariantMap>(w->reply().arguments().value(0));
            QPointer<Camara> yo(this);
            QThreadPool::globalInstance()->start([yo, listo, sale, d] {
                const int an = d.value(u"width"_s).toInt(), al = d.value(u"height"_s).toInt(), paso = d.value(u"stride"_s).toInt();
                QByteArray b; b.resize(qMax<qsizetype>(0, qsizetype(paso) * al)); qsizetype n = 0;
                while (n < b.size()) { const ssize_t k = ::read(sale, b.data() + n, size_t(b.size() - n)); if (k <= 0) { if (k < 0 && errno == EINTR) continue; break; } n += k; }
                ::close(sale);
                QImage i; if (n == b.size() && n > 0) i = QImage(reinterpret_cast<const uchar *>(b.constData()), an, al, paso, QImage::Format(d.value(u"format"_s).toInt())).copy();
                i.setDevicePixelRatio(1);
                QMetaObject::invokeMethod(qApp, [yo, listo, i, d] { if (yo) listo(i, d); });
            });
        });
    }
};

class Captura : public QQuickView
{
    Q_OBJECT
    Q_PROPERTY(QString modo READ modo NOTIFY cambio)
    Q_PROPERTY(QString foto READ foto NOTIFY cambio)
    Q_PROPERTY(QString hecha READ hecha NOTIFY termino)
    Q_PROPERTY(QVariantList ventanas READ ventanas NOTIFY miraron)
    Q_PROPERTY(bool quieto MEMBER quieto NOTIFY cambio)
    Q_PROPERTY(bool sonido MEMBER sonido NOTIFY cambio)
    Q_PROPERTY(bool micro MEMBER micro NOTIFY cambio)
    Q_PROPERTY(int filas READ filas NOTIFY crecio)
    Q_PROPERTY(int ancho READ ancho NOTIFY cambio)        // el de la foto tomada: con escala de 105 % no es el de la ventana ni el que Qt cree
public:
    Captura() : camara(this)
    {
        qmlRegisterType<Marcas>("Onda.Captura", 1, 0, "Marcas");
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowStaysOnTopHint | Qt::BypassWindowManagerHint);
        setTitle(u"Captura"_s);
        setResizeMode(SizeRootObjectToView);
        engine()->addImageProvider(u"captura"_s, new ProveedorCaptura);
        rootContext()->setContextProperty(u"cap"_s, this);
        reloj.setInterval(130); connect(&reloj, &QTimer::timeout, this, &Captura::otra);
    }
    QString modo() const { return modo_; }
    QString foto() const { return u"image://captura/f%1"_s.arg(vez); }
    QString hecha() const { return u"image://captura/r%1"_s.arg(vez); }
    QVariantList ventanas() const { return ventanas_; }
    int filas() const { return larga.todo.height(); }
    int ancho() const { QMutexLocker k(&ProveedorCaptura::llave); return ProveedorCaptura::foto.width(); }
    bool ocupada() const { return isVisible() || tomando || reloj.isActive(); }

    Q_INVOKABLE void pide(const QString &m)
    {
        static const QStringList v{u"entera"_s, u"elige"_s, u"ventana"_s, u"texto"_s, u"traduce"_s, u"graba"_s, u"callada"_s, u"recorta"_s};
        if (!v.contains(m)) return;
        if (reloj.isActive()) { acabaLarga(); return; }
        if (isVisible() && !volando && m == "entera"_L1) { QMetaObject::invokeMethod(rootObject(), "toda"); return; }   // con el recuadro abierto, el mismo gesto es «toda la pantalla»
        if (ocupada()) return;
        tomando = true;
        // Las ventanas, para que el recuadro se pegue a la que este debajo del puntero
        ventanas_.clear();
        auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(QDBusMessage::createMethodCall(u"org.kde.KWin"_s, u"/org/onda/Dedos"_s, u"org.onda.Dedos"_s, u"Ventanas"_s), 700), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) { w->deleteLater(); if (!w->isError()) { ventanas_ = QJsonDocument::fromJson(w->reply().arguments().value(0).toString().toUtf8()).array().toVariantList(); Q_EMIT miraron(); } });
        const bool sola = m == "ventana"_L1;
        camara.toma(sola ? u"CaptureActiveWindow"_s : u"CaptureActiveScreen"_s, {}, [this, m, sola](const QImage &i, const QVariantMap &d) {
            if (!i.isNull()) { abre(m, i, d.value(u"screen"_s).toString()); return; }
            // KWin no la dio directo: la toma Spectacle y seguimos igual
            const QString f = QDir::tempPath() + u"/onda-captura-%1.png"_s.arg(QCoreApplication::applicationPid());
            auto *p = new QProcess(this);
            connect(p, &QProcess::finished, this, [this, p, f, m] { p->deleteLater(); const QImage i(f); QFile::remove(f); if (i.isNull()) { tomando = false; Q_EMIT fallo(u"No pude tomar la captura"_s); contesta({}); } else abre(m, i, {}); });
            connect(p, &QProcess::errorOccurred, this, [this, p](QProcess::ProcessError e) { if (e == QProcess::FailedToStart) { p->deleteLater(); tomando = false; Q_EMIT fallo(u"No pude tomar la captura"_s); contesta({}); } });
            p->start(u"spectacle"_s, {u"-b"_s, u"-n"_s, sola ? u"-a"_s : u"-m"_s, u"-o"_s, f});
        });
    }
    // Lo elegido, en puntos de la pantalla: {x, y, w, h, forma: caja|aro|lazo, puntos: [x, y, x, y...]}
    Q_INVOKABLE void termina(const QVariantMap &d, const QString &que, QObject *marcas)
    {
        QImage s;
        { QMutexLocker k(&ProveedorCaptura::llave);
          const QImage &f = ProveedorCaptura::foto; const qreal e = f.width() / qreal(width()); const QRectF z(d.value(u"x"_s).toReal(), d.value(u"y"_s).toReal(), d.value(u"w"_s).toReal(), d.value(u"h"_s).toReal());
          const QRect r = QRect(qRound(z.x() * e), qRound(z.y() * e), qRound(z.width() * e), qRound(z.height() * e)) & f.rect();
          if (r.width() < 2 || r.height() < 2) return;
          s = f.copy(r).convertToFormat(QImage::Format_ARGB32_Premultiplied);
          QPainter p(&s); p.setRenderHints(QPainter::Antialiasing | QPainter::TextAntialiasing); p.translate(-r.topLeft()); p.scale(e, e);
          if (auto *m = qobject_cast<Marcas *>(marcas)) m->pinta(&p, f, width());
          const QString forma = d.value(u"forma"_s).toString();
          if (forma == "aro"_L1 || forma == "lazo"_L1) {
              QPainterPath c;
              if (forma == "aro"_L1) c.addEllipse(z); else { QPolygonF g; const QVariantList l = d.value(u"puntos"_s).toList(); for (int i = 0; i + 1 < l.size(); i += 2) g << QPointF(l[i].toReal(), l[i + 1].toReal()); c.addPolygon(g); c.closeSubpath(); }
              QPainterPath t; t.addRect(QRectF(r.x() / e - 2, r.y() / e - 2, r.width() / e + 4, r.height() / e + 4));
              p.setCompositionMode(QPainter::CompositionMode_DestinationOut); p.setPen(Qt::NoPen); p.setBrush(Qt::black); p.drawPath(t.subtracted(c));
          } }
        entrega(s, que);
    }
    // Hacia donde vuela: el centro de la isla
    Q_INVOKABLE void vuela() { volando = true; teclea(false); }
    Q_INVOKABLE void cierra()
    {
        hide(); volando = false; modo_ = u"nada"_s; ventanas_.clear(); Q_EMIT cambio();
        // 8 MB por foto a 1080p: no se quedan en la memoria
        QTimer::singleShot(400, this, [this] { if (!isVisible() && !tomando) { QMutexLocker k(&ProveedorCaptura::llave); ProveedorCaptura::foto = ProveedorCaptura::hecha = QImage(); } });
    }
    Q_INVOKABLE void cancela() { cierra(); contesta({}); }
    Q_INVOKABLE void graba(const QVariantMap &d)
    {
        const QRect g = screen() ? screen()->geometry() : QGuiApplication::primaryScreen()->geometry();
        QRect z(g.x() + qRound(d.value(u"x"_s).toReal()), g.y() + qRound(d.value(u"y"_s).toReal()), qRound(d.value(u"w"_s).toReal()), qRound(d.value(u"h"_s).toReal()));
        cierra(); Q_EMIT grabar(z & g, sonido, micro);
    }
    // Pagina larga: se quita de en medio y va pegando lo que aparece mientras la persona se desplaza
    Q_INVOKABLE void empiezaLarga(const QVariantMap &d)
    {
        const QRect g = screen() ? screen()->geometry() : QGuiApplication::primaryScreen()->geometry();
        zona = QRect(g.x() + qRound(d.value(u"x"_s).toReal()), g.y() + qRound(d.value(u"y"_s).toReal()), qRound(d.value(u"w"_s).toReal()), qRound(d.value(u"h"_s).toReal())) & g;
        cierra(); perdidas = 0; primera = true; Q_EMIT larguea(true); QTimer::singleShot(350, this, [this] { reloj.start(); });
    }
    Q_INVOKABLE void acabaLarga()
    {
        if (!reloj.isActive()) return;
        reloj.stop(); Q_EMIT larguea(false);
        if (!larga.todo.isNull()) { const QImage i = larga.todo; larga.todo = QImage(); entrega(i, u"guarda"_s); }
    }
    Q_INVOKABLE void mira(const QString &r) const { if (QFileInfo::exists(r)) QDesktopServices::openUrl(QUrl::fromLocalFile(r)); }
    Q_INVOKABLE void carpeta(const QString &r) const { auto m = QDBusMessage::createMethodCall(u"org.freedesktop.FileManager1"_s, u"/org/freedesktop/FileManager1"_s, u"org.freedesktop.FileManager1"_s, u"ShowItems"_s); m << QStringList{QUrl::fromLocalFile(r).toString(QUrl::FullyEncoded)} << QString(); QDBusConnection::sessionBus().asyncCall(m); }
    Q_INVOKABLE void tira(const QString &r) const { QFile::moveToTrash(r); }
    std::function<void(const QString &)> espera;    // quien pidio Recorta()
    void contesta(const QString &r) { if (espera) { auto f = espera; espera = nullptr; f(r); } }
Q_SIGNALS:
    void cambio();
    void miraron();
    void termino();
    void crecio();
    void larguea(bool si);
    void fallo(const QString &t);
    void grabar(const QRect &z, bool sonido, bool micro);
    void quedo(const QString &ruta, int w, int h, const QString &que);
private:
    void abre(const QString &m, const QImage &i, const QString &pantalla)
    {
        tomando = false;
        { QMutexLocker k(&ProveedorCaptura::llave); ProveedorCaptura::foto = i; }
        ++vez;
        if (m == "callada"_L1 || m == "ventana"_L1) { suena(); entrega(i, m == "callada"_L1 ? u"callada"_s : u"guarda"_s); return; }
        QScreen *s = QGuiApplication::primaryScreen();
        for (QScreen *x : QGuiApplication::screens()) if (x->name() == pantalla) s = x;
        setScreen(s); setGeometry(s->geometry());
        const QSettings k(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/kdeglobals"_s, QSettings::IniFormat);
        quieto = k.value(u"KDE/AnimationDurationFactor"_s, 1).toDouble() == 0;
        modo_ = m; Q_EMIT cambio();
        if (source().isEmpty()) setSource(QUrl(u"qrc:/Recorte.qml"_s));
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerOverlay);
            l->setAnchors({LayerShellQt::Window::AnchorTop, LayerShellQt::Window::AnchorBottom, LayerShellQt::Window::AnchorLeft, LayerShellQt::Window::AnchorRight});
            l->setExclusiveZone(-1);
            l->setScope(u"onda-captura"_s);
        }
        teclea(m != "entera"_L1);
        if (!rootObject()) { cierra(); entrega(i, u"guarda"_s); return; }
        QMetaObject::invokeMethod(rootObject(), "empieza");
        show(); KWindowEffects::enableBlurBehind(this, true, QRegion(0, 0, 1, 1));
        if (m == "entera"_L1) { suena(); entrega(i, u"guarda"_s); } else { raise(); requestActivate(); }
    }
    void teclea(bool si)
    {
        setFlag(Qt::WindowDoesNotAcceptFocus, !si);
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) { LayerShellQt::Window::get(this)->setKeyboardInteractivity(si ? LayerShellQt::Window::KeyboardInteractivityExclusive : LayerShellQt::Window::KeyboardInteractivityNone); requestUpdate(); }
        else if (si) QTimer::singleShot(60, this, [this] { setKeyboardGrabEnabled(true); });
    }
    void otra()
    {
        if (espero) return;
        espero = true;
        camara.toma(u"CaptureArea"_s, {zona.x(), zona.y(), uint(zona.width()), uint(zona.height())}, [this](const QImage &i, const QVariantMap &) {
            espero = false;
            if (i.isNull() || !reloj.isActive()) return;
            if (primera) { primera = false; larga.empieza(i); Q_EMIT crecio(); return; }
            const int n = larga.suma(i);
            if (n > 0) { perdidas = 0; Q_EMIT crecio(); } else if (n < 0 && ++perdidas == 12) Q_EMIT fallo(u"Vuelve un poco hacia arriba y baja más despacio"_s);
        });
    }
    static void suena() { static const QString s = u"/usr/share/sounds/Onda/stereo/screen-capture.oga"_s; if (QFile::exists(s)) QProcess::startDetached(u"pw-play"_s, {s}); }
    void entrega(const QImage &i, const QString &que)
    {
        { QMutexLocker k(&ProveedorCaptura::llave); ProveedorCaptura::hecha = i; }
        Q_EMIT termino();
        const bool suelta = que == "recorta"_L1 || que == "texto"_L1 || que == "traduce"_L1;   // de estas solo importa lo que sale
        const QString d = suelta ? QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation) : QStandardPaths::writableLocation(QStandardPaths::PicturesLocation) + u"/Capturas"_s;
        QDir().mkpath(d); const QString base = d + u"/Captura "_s + QDateTime::currentDateTime().toString(u"yyyy-MM-dd HH.mm.ss"_s); QString r = base + u".png"_s;
        for (int n = 2; QFile::exists(r); ++n) r = base + u" (%1).png"_s.arg(n);
        QThreadPool::globalInstance()->start([this, i, r, que, suelta] {
            QImageWriter w(r, "png"); w.setCompression(2); const bool si = w.write(i);
            QMetaObject::invokeMethod(this, [this, i, r, que, suelta, si] {
                if (!si) { Q_EMIT fallo(u"No pude guardar la captura. ¿Queda espacio?"_s); contesta({}); return; }
                if (que == "recorta"_L1) { contesta(r); return; }
                if (!suelta) alPortapapeles(i, r);
                Q_EMIT quedo(r, i.width(), i.height(), que);
            });
        });
    }
    static void alPortapapeles(const QImage &i, const QString &r)
    {
        if (!QGuiApplication::platformName().startsWith("wayland"_L1)) { QGuiApplication::clipboard()->setImage(i); return; }
        // La isla nunca tiene el teclado, y sin eso Wayland no deja copiar: lo hace wl-copy
        QProcess p; p.setProgram(u"wl-copy"_s); p.setArguments({u"--type"_s, u"image/png"_s}); p.setStandardInputFile(r); p.setStandardOutputFile(QProcess::nullDevice()); p.setStandardErrorFile(QProcess::nullDevice()); p.startDetached();
    }
    Camara camara;
    Larga larga;
    QTimer reloj;
    QRect zona;
    int perdidas = 0;
    bool primera = false, espero = false, tomando = false, volando = false, quieto = false, sonido = true, micro = false;
    int vez = 0;
    QString modo_ = u"nada"_s;
    QVariantList ventanas_;
};

// La puerta por D-Bus: gestos, atajos, Esparki, el comando «onda» y las otras apps entran por aca.
class PuertaCaptura : public QObject, protected QDBusContext
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.onda.Captura")
public:
    PuertaCaptura(Captura *c, QObject *p) : QObject(p), c(c) { QDBusConnection::sessionBus().registerObject(u"/org/onda/Captura"_s, this, QDBusConnection::ExportScriptableSlots); }
    std::function<bool()> para;      // si hay una grabacion en marcha, la termina
public Q_SLOTS:
    Q_SCRIPTABLE void Toma(const QString &modo) { if (modo == "recorta"_L1 || (modo == "graba"_L1 && para && para())) return; c->pide(modo); }
    Q_SCRIPTABLE QString Recorta()
    {
        if (!calledFromDBus()) return {};
        if (c->ocupada() || c->espera) return {};
        setDelayedReply(true); const QDBusMessage m = message();
        c->espera = [m](const QString &r) { QDBusConnection::sessionBus().send(m.createReply(r)); };
        c->pide(u"recorta"_s); return {};
    }
private:
    Captura *c;
};

// Lo que se esta grabando, sea con onda-graba o con el grabador de los juegos. Aca solo se cuenta el tiempo y se manda parar.
class Grabacion : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString fase MEMBER fase NOTIFY cambio)       // nada | empieza | graba | pausa | arma
    Q_PROPERTY(int seg READ seg NOTIFY cambio)
    Q_PROPERTY(bool juego MEMBER juego NOTIFY cambio)
    Q_PROPERTY(bool micro MEMBER micro NOTIFY cambio)
public:
    explicit Grabacion(QObject *p) : QObject(p)
    {
        auto b = QDBusConnection::sessionBus();
        b.connect(QString(), R, S, u"Cambio"_s, {}, u"s"_s, this, SLOT(llego(QString)));      // con la forma exacta: otra cosa se ignora
        auto *w = new QDBusServiceWatcher(S, b, QDBusServiceWatcher::WatchForUnregistration, this);
        connect(w, &QDBusServiceWatcher::serviceUnregistered, this, [this] { if (!juego && fase != "nada"_L1) llego(u"{\"fase\":\"nada\"}"_s); });
        tic.setInterval(1000); connect(&tic, &QTimer::timeout, this, &Grabacion::cambio);
        // Si la isla se reinicio con una grabacion en marcha, la vuelve a mostrar
        auto m = QDBusMessage::createMethodCall(S, R, S, u"Estado"_s); m.setAutoStartService(false);
        auto *e = new QDBusPendingCallWatcher(b.asyncCall(m, 2000), this);
        connect(e, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *e) { e->deleteLater(); if (!e->isError()) llego(e->reply().arguments().value(0).toString()); });
    }
    int seg() const { return base + (fase == "graba"_L1 && va.isValid() ? int(va.elapsed() / 1000) : 0); }
    void empieza(const QRect &z, bool sonido, bool mic)
    {
        if (fase != "nada"_L1) return;
        QStringList a{u"--zona"_s, u"%1,%2,%3,%4"_s.arg(z.x()).arg(z.y()).arg(z.width()).arg(z.height())};
        if (sonido) a << u"--sonido"_s;
        if (mic) a << u"--micro"_s;
        juego = false; micro = mic; base = 0; fase = u"empieza"_s; Q_EMIT cambio();
        if (!QProcess::startDetached(u"onda-graba"_s, a)) llego(u"{\"fase\":\"mal\",\"texto\":\"Falta el grabador de Onda\"}"_s);
    }
    Q_INVOKABLE void para() { manda(u"Para"_s, u"para"_s); }
    Q_INVOKABLE void pausa() { manda(u"Pausa"_s, u"pausa"_s); }
Q_SIGNALS:
    void cambio();
    void lista(const QString &ruta, const QString &mini);
    void mal(const QString &t);
private Q_SLOTS:
    void llego(const QString &json)
    {
        const QJsonObject o = QJsonDocument::fromJson(json.left(4000).toUtf8()).object(); const QString f = o.value(u"fase"_s).toString();
        if (f.isEmpty()) return;
        juego = o.value(u"juego"_s).toBool(); base = o.value(u"seg"_s).toInt(f == "pausa"_L1 || f == "arma"_L1 || fase == "pausa"_L1 ? seg() : 0); if (o.contains("micro"_L1)) micro = o.value(u"micro"_s).toBool();
        if (f == "graba"_L1) { va.start(); tic.start(); } else { va.invalidate(); tic.stop(); }
        fase = f == "mal"_L1 || f == "listo"_L1 ? u"nada"_s : f; Q_EMIT cambio();
        if (f == "listo"_L1) Q_EMIT lista(o.value(u"ruta"_s).toString(), o.value(u"mini"_s).toString());
        if (f == "mal"_L1) Q_EMIT mal(o.value(u"texto"_s).toString(u"No se pudo grabar"_s).left(120));
    }
private:
    void manda(const QString &met, const QString &orden)
    {
        if (juego) QProcess::startDetached(u"/usr/bin/python3"_s, {u"-I"_s, u"/usr/lib/onda/juego.py"_s, orden});
        else QDBusConnection::sessionBus().asyncCall(QDBusMessage::createMethodCall(S, R, S, met));
    }
    const QString S = u"org.onda.Graba"_s, R = u"/org/onda/Graba"_s;
    QString fase = u"nada"_s;
    QElapsedTimer va;
    QTimer tic;
    int base = 0;
    bool juego = false, micro = false;
};
