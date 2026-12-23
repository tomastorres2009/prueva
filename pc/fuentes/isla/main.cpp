// Isla flotante de Onda: musica, bateria, modo de energia y temporizador.
#include <KWindowEffects>
#include <LayerShellQt/Window>
#include <QtDBus>
#include <QGuiApplication>
#include <QPainterPath>
#include <QQmlContext>
#include <QQuickItem>
#include <QQuickView>
#include <QScreen>
#include <QSettings>
#include <QStandardPaths>

using namespace Qt::StringLiterals;
static const auto PROPS = u"org.freedesktop.DBus.Properties"_s;
static const auto RUTA = u"/org/mpris/MediaPlayer2"_s;
static const auto JUGADOR = u"org.mpris.MediaPlayer2.Player"_s;
static const auto PREFIJO = u"org.mpris.MediaPlayer2."_s;

// Todo el D-Bus es asincrono: un reproductor colgado nunca debe congelar la animacion.
template<typename F> static void pedir(const QDBusConnection &bus, QDBusMessage m, QObject *dueno, F listo)
{
    auto *w = new QDBusPendingCallWatcher(bus.asyncCall(m, 3000), dueno);
    QObject::connect(w, &QDBusPendingCallWatcher::finished, dueno, [listo](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        if (!w->isError()) listo(w->reply());
    });
}

class Medios : public QObject
{
    Q_OBJECT
    Q_PROPERTY(bool hay READ hay NOTIFY cambio)
    Q_PROPERTY(bool suena READ suena NOTIFY cambio)
    Q_PROPERTY(QString titulo READ titulo NOTIFY cambio)
    Q_PROPERTY(QString artista READ artista NOTIFY cambio)
    Q_PROPERTY(QString caratula READ caratula NOTIFY cambio)
public:
    struct Dato { bool suena = false; QString titulo, artista, caratula; };

    explicit Medios(QObject *p) : QObject(p), bus(QDBusConnection::sessionBus())
    {
        bus.connect(u"org.freedesktop.DBus"_s, u"/org/freedesktop/DBus"_s, u"org.freedesktop.DBus"_s, u"NameOwnerChanged"_s,
                    this, SLOT(duenoCambio(QString,QString,QString)));
        pedir(bus, QDBusMessage::createMethodCall(u"org.freedesktop.DBus"_s, u"/org/freedesktop/DBus"_s, u"org.freedesktop.DBus"_s, u"ListNames"_s),
              this, [this](const QDBusMessage &r) {
                  for (const QString &n : r.arguments().value(0).toStringList())
                      if (n.startsWith(PREFIJO)) entra(n);
              });
    }
    bool hay() const { return datos.contains(actual) && !datos[actual].titulo.isEmpty(); }
    bool suena() const { return hay() && datos[actual].suena; }
    QString titulo() const { return datos.value(actual).titulo; }
    QString artista() const { return datos.value(actual).artista; }
    QString caratula() const { return datos.value(actual).caratula; }
    Q_INVOKABLE void orden(const QString &que)
    {
        static const QStringList validas{u"PlayPause"_s, u"Next"_s, u"Previous"_s};
        if (!actual.isEmpty() && validas.contains(que))
            bus.asyncCall(QDBusMessage::createMethodCall(actual, RUTA, JUGADOR, que));
    }
Q_SIGNALS:
    void cambio();
private Q_SLOTS:
    void duenoCambio(const QString &nombre, const QString &, const QString &nuevo)
    {
        if (!nombre.startsWith(PREFIJO)) return;
        if (nuevo.isEmpty()) sale(nombre); else entra(nombre);
    }
    void propiedades(const QString &, const QVariantMap &, const QStringList &, const QDBusMessage &m)
    {
        // La senal trae el nombre unico; se vuelve a leer todo del que corresponda.
        for (auto it = unico.cbegin(); it != unico.cend(); ++it)
            if (it.value() == m.service()) lee(it.key());
    }
private:
    void entra(const QString &n)
    {
        if (n.endsWith("playerctld"_L1)) return; // repite a los demas
        auto m = QDBusMessage::createMethodCall(u"org.freedesktop.DBus"_s, u"/org/freedesktop/DBus"_s, u"org.freedesktop.DBus"_s, u"GetNameOwner"_s);
        m << n;
        pedir(bus, m, this, [this, n](const QDBusMessage &r) {
            unico[n] = r.arguments().value(0).toString();
            bus.connect(n, RUTA, PROPS, u"PropertiesChanged"_s, this, SLOT(propiedades(QString,QVariantMap,QStringList,QDBusMessage)));
            lee(n);
        });
    }
    void sale(const QString &n) { datos.remove(n); unico.remove(n); elige(); }
    void lee(const QString &n)
    {
        auto m = QDBusMessage::createMethodCall(n, RUTA, PROPS, u"GetAll"_s);
        m << JUGADOR;
        pedir(bus, m, this, [this, n](const QDBusMessage &r) {
            if (!unico.contains(n)) return; // se cerro mientras respondia
            const QVariantMap v = qdbus_cast<QVariantMap>(r.arguments().value(0));
            const QVariantMap meta = qdbus_cast<QVariantMap>(v.value(u"Metadata"_s));
            const QUrl arte(meta.value(u"mpris:artUrl"_s).toString());
            const bool sirve = arte.isLocalFile() || arte.scheme() == "https"_L1;
            datos[n] = {v.value(u"PlaybackStatus"_s).toString() == "Playing"_L1, meta.value(u"xesam:title"_s).toString(),
                        meta.value(u"xesam:artist"_s).toStringList().join(u", "_s), sirve ? arte.toString() : QString()};
            elige();
        });
    }
    void elige()
    {
        // Manda el que esta sonando; si ninguno suena se queda el ultimo que se uso.
        if (!datos.value(actual).suena)
            for (auto it = datos.cbegin(); it != datos.cend(); ++it)
                if (it->suena) actual = it.key();
        if (!datos.contains(actual)) actual = datos.isEmpty() ? QString() : datos.firstKey();
        Q_EMIT cambio();
    }
    QDBusConnection bus;
    QMap<QString, Dato> datos;
    QMap<QString, QString> unico;
    QString actual;
};

class Energia : public QObject
{
    Q_OBJECT
    Q_PROPERTY(bool hay MEMBER hay NOTIFY cambio)
    Q_PROPERTY(int carga MEMBER carga NOTIFY cambio)
    Q_PROPERTY(bool enchufada MEMBER enchufada NOTIFY cambio)
    Q_PROPERTY(QString modo MEMBER modo NOTIFY cambio)
    Q_PROPERTY(QStringList modos MEMBER modos NOTIFY cambio)
public:
    explicit Energia(QObject *p) : QObject(p), bus(QDBusConnection::systemBus())
    {
        bus.connect(UP, DISP, PROPS, u"PropertiesChanged"_s, this, SLOT(lee()));
        bus.connect(PP, PPR, PROPS, u"PropertiesChanged"_s, this, SLOT(lee()));
        lee();
    }
    Q_INVOKABLE void ponerModo(const QString &m)
    {
        if (!modos.contains(m)) return;
        auto s = QDBusMessage::createMethodCall(PP, PPR, PROPS, u"Set"_s);
        s << PP << u"ActiveProfile"_s << QVariant::fromValue(QDBusVariant(m));
        bus.asyncCall(s);
    }
Q_SIGNALS:
    void cambio();
    void conectada(bool si);
private Q_SLOTS:
    void lee()
    {
        auto a = QDBusMessage::createMethodCall(UP, DISP, PROPS, u"GetAll"_s);
        a << u"org.freedesktop.UPower.Device"_s;
        pedir(bus, a, this, [this](const QDBusMessage &r) {
            const auto v = qdbus_cast<QVariantMap>(r.arguments().value(0));
            hay = v.value(u"IsPresent"_s).toBool() && v.value(u"Type"_s).toUInt() == 2;
            carga = qRound(v.value(u"Percentage"_s).toDouble());
            const uint e = v.value(u"State"_s).toUInt(); // 1 cargando, 4 llena, 5 espera carga
            const bool antes = enchufada;
            enchufada = e == 1 || e == 4 || e == 5;
            Q_EMIT cambio();
            if (leida && hay && antes != enchufada) Q_EMIT conectada(enchufada);
            leida = true;
        });
        auto b = QDBusMessage::createMethodCall(PP, PPR, PROPS, u"GetAll"_s);
        b << PP;
        pedir(bus, b, this, [this](const QDBusMessage &r) {
            const auto v = qdbus_cast<QVariantMap>(r.arguments().value(0));
            modo = v.value(u"ActiveProfile"_s).toString();
            modos.clear();
            for (const auto &p : qdbus_cast<QList<QVariantMap>>(v.value(u"Profiles"_s))) modos << p.value(u"Profile"_s).toString();
            Q_EMIT cambio();
        });
    }
private:
    const QString UP = u"org.freedesktop.UPower"_s, DISP = u"/org/freedesktop/UPower/devices/DisplayDevice"_s;
    const QString PP = u"net.hadess.PowerProfiles"_s, PPR = u"/net/hadess/PowerProfiles"_s;
    QDBusConnection bus;
    bool hay = false, enchufada = false, leida = false;
    int carga = 0;
    QString modo;
    QStringList modos;
};

// Lo que se elige en Ajustes, Isla flotante. La app avisa por D-Bus cuando algo cambia.
class Gustos : public QObject
{
    Q_OBJECT
    Q_PROPERTY(bool visible MEMBER visible NOTIFY cambio)
    Q_PROPERTY(bool musica MEMBER musica NOTIFY cambio)
    Q_PROPERTY(bool bateria MEMBER bateria NOTIFY cambio)
    Q_PROPERTY(QString reposo MEMBER reposo NOTIFY cambio)
    Q_PROPERTY(double escala MEMBER escala NOTIFY cambio)
public:
    explicit Gustos(QObject *p) : QObject(p)
    {
        QDBusConnection::sessionBus().connect(QString(), u"/org/onda/Ajustes"_s, u"org.onda.Ajustes"_s, u"cambio"_s, this, SLOT(lee()));
        lee();
    }
Q_SIGNALS:
    void cambio();
private Q_SLOTS:
    void lee()
    {
        const QSettings a(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/ondarc"_s, QSettings::IniFormat);
        visible = a.value(u"Isla/visible"_s, true).toBool();
        musica = a.value(u"Isla/musica"_s, true).toBool();
        bateria = a.value(u"Isla/bateria"_s, true).toBool();
        reposo = a.value(u"Isla/reposo"_s, u"fecha"_s).toString();
        escala = qBound(0.85, a.value(u"Isla/escala"_s, 1.0).toDouble(), 1.3);
        Q_EMIT cambio();
    }
private:
    bool visible = true, musica = true, bateria = true;
    QString reposo;
    double escala = 1;
};

class Ventana : public QQuickView
{
    Q_OBJECT
public:
    Ventana()
    {
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowDoesNotAcceptFocus | Qt::WindowStaysOnTopHint);
        setTitle(u"Isla de Onda"_s);
        resize(ANCHO, ALTO);
        setResizeMode(SizeRootObjectToView);
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerTop);
            l->setAnchors(LayerShellQt::Window::AnchorTop);
            l->setExclusiveZone(-1); // va encima de la barra, no la empuja
            l->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
            l->setScope(u"onda-isla"_s);
        } else {
            setFlag(Qt::X11BypassWindowManagerHint);
            const QRect g = QGuiApplication::primaryScreen()->geometry();
            setPosition(g.x() + (g.width() - ANCHO) / 2, g.y());
        }
    }
    // La ventana mide siempre lo mismo; solo la pildora recibe el raton y lleva vidrio detras.
    Q_INVOKABLE void forma(qreal x, qreal y, qreal w, qreal h, qreal r)
    {
        const QRect caja = QRectF(x, y, w, h).toRect();
        if (caja.isEmpty()) return;
        QPainterPath p;
        p.addRoundedRect(caja, r, r);
        const QRegion zona(p.toFillPolygon().toPolygon());
        if (zona == ultima) return;
        ultima = zona;
        setMask(zona);
        KWindowEffects::enableBlurBehind(this, true, zona);
    }
    Q_INVOKABLE void mostrar(bool si) { setVisible(si); }
    static constexpr int ANCHO = 560, ALTO = 330;
private:
    QRegion ultima;
};

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    app.setApplicationName(u"onda-isla"_s);
    app.setDesktopFileName(u"onda-isla"_s);
    // Una sola isla por sesion.
    if (!QDBusConnection::sessionBus().registerService(u"org.onda.Isla"_s)) {
        qWarning("La isla ya esta abierta");
        return 0;
    }
    Ventana v;
    v.rootContext()->setContextProperty(u"medios"_s, new Medios(&app));
    v.rootContext()->setContextProperty(u"energia"_s, new Energia(&app));
    v.rootContext()->setContextProperty(u"gustos"_s, new Gustos(&app));
    v.rootContext()->setContextProperty(u"ventana"_s, &v);
    v.setSource(QUrl(u"qrc:/Isla.qml"_s));
    if (v.status() == QQuickView::Error) return 1;
    if (v.rootObject()->property("mostrada").toBool()) v.show(); // quedar delante de la barra es tarea del guion de KWin «onda-isla»
    return app.exec();
}
#include "main.moc"
