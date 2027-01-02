// Isla flotante de Onda: musica, bateria, modo de energia y temporizador.
#include <KWindowEffects>
#include <LayerShellQt/Window>
#include "captura.h"
#include <QtDBus>
#include <QDir>
#include <QElapsedTimer>
#include <QFile>
#include <QDesktopServices>
#include <QGuiApplication>
#include <QIcon>
#include <QJsonArray>
#include <QMimeDatabase>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPainterPath>
#include <QProcess>
#include <QQmlContext>
#include <QQmlEngine>
#include <QQuickImageProvider>
#include <QQuickItem>
#include <QSaveFile>
#include <QQuickView>
#include <QScreen>
#include <QSettings>
#include <QStandardPaths>
#include <QStorageInfo>
#include <QTimer>
#include <malloc.h>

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
    void poca(bool critica);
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
            const int escalon = !hay || enchufada ? 0 : carga <= 7 ? 2 : carga <= 20 ? 1 : 0;
            if (escalon > bajo) Q_EMIT poca(escalon == 2);
            bajo = escalon;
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
    int carga = 0, bajo = 0;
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
    Q_PROPERTY(bool h24 MEMBER h24 NOTIFY cambio)
    Q_PROPERTY(bool tarjeta MEMBER tarjeta NOTIFY cambio)
    Q_PROPERTY(bool mensajes MEMBER mensajes NOTIFY cambio)
    Q_PROPERTY(double escala MEMBER escala NOTIFY cambio)
    Q_PROPERTY(bool vidrio MEMBER vidrio NOTIFY cambio)
    Q_PROPERTY(bool claro MEMBER claro NOTIFY cambio)
    Q_PROPERTY(bool recoge MEMBER recoge NOTIFY cambio)     // se recoge cuando taparia una ventana
    Q_PROPERTY(bool quieto MEMBER quieto NOTIFY cambio)     // «quitar animaciones» de Ajustes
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
        reposo = a.value(u"Isla/reposo"_s, u"nada"_s).toString();
        h24 = a.value(u"Hora/h24"_s, false).toBool();
        tarjeta = a.value(u"Isla/tarjeta"_s, true).toBool();
        mensajes = a.value(u"Isla/mensajes"_s, true).toBool();
        recoge = a.value(u"Isla/recoge"_s, true).toBool();
        escala = qBound(0.85, a.value(u"Isla/escala"_s, 1.0).toDouble(), 1.3);
        vidrio = QSettings(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/kwinrc"_s, QSettings::IniFormat).value(u"Plugins/forceblurEnabled"_s, true).toBool();
        claro = QSettings(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/kdeglobals"_s, QSettings::IniFormat).value(u"ColorScheme"_s).toString() == "OndaClaro"_L1;
        quieto = QSettings(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/kdeglobals"_s, QSettings::IniFormat).value(u"KDE/AnimationDurationFactor"_s, 1).toDouble() == 0;
        Q_EMIT cambio();
    }
private:
    bool vidrio = true, claro = false, quieto = false;
    bool visible = true, musica = true, bateria = true;
    QString reposo;
    bool h24 = false, tarjeta = true, mensajes = true, recoge = true;
    double escala = 1;
};

// Todo lo que la isla cuenta sin que se lo pidan. Cualquier app de la sesion puede mandar una alerta por D-Bus:
//   org.onda.Isla /org/onda/Isla Alerta '{"tipo":"bien|info|cuidado|peligro|reloj","titulo":"...","texto":"..."}'
class Alertas : public QObject, protected QDBusContext
{
    Q_OBJECT
    Q_PROPERTY(bool acepta MEMBER acepta)
    Q_CLASSINFO("D-Bus Interface", "org.onda.Isla")
public:
    explicit Alertas(QObject *p) : QObject(p)
    {
        QDBusConnection::sessionBus().registerObject(u"/org/onda/Isla"_s, this, QDBusConnection::ExportScriptableSlots);
        QDBusConnection::systemBus().connect(u"org.onda.Defensa"_s, u"/org/onda/Defensa"_s, u"org.onda.Defensa"_s, u"Aviso"_s, this, SLOT(defensa(QString)));
        for (const QString &d : QDir(u"/sys/class/hwmon"_s).entryList(QDir::Dirs | QDir::NoDotAndDotDot))
            if (const QByteArray n = lee(u"/sys/class/hwmon/"_s + d + u"/name"_s); n == "k10temp" || n == "coretemp" || n == "zenpower") calor = u"/sys/class/hwmon/"_s + d + u"/temp1_input"_s;
        vuelve.setSingleShot(true);
        connect(&vuelve, &QTimer::timeout, this, [this] { cambiado = false; modos({u"vuelve"_s}); });
        auto *t = new QTimer(this);
        connect(t, &QTimer::timeout, this, &Alertas::vigila);
        t->start(10000);
        // Antes de que la llamada venza se devuelve vacia; quien espera vuelve a llamar.
        larga.setSingleShot(true); larga.setInterval(18000);
        connect(&larga, &QTimer::timeout, this, [this] { suelta(desde.isValid() && desde.elapsed() < 600000 ? QString() : u"fin"_s); });
    }
    Q_INVOKABLE void paraClaude() const { QProcess::startDetached(u"/usr/bin/python3"_s, {u"-I"_s, u"/usr/lib/onda/claude.py"_s, u"apaga"_s}); }
    Q_INVOKABLE void responde(uint id, const QString &texto)
    {
        if (texto.trimmed().isEmpty()) return;
        sale = QString::fromUtf8(QJsonDocument(QJsonObject{{u"id"_s, double(id)}, {u"texto"_s, texto.trimmed().left(2000)}}).toJson(QJsonDocument::Compact));
        suelta(QString());
    }
    Q_INVOKABLE void abre(const QString &que) const
    {
        static const QStringList validas{u"onda-defensa"_s, u"onda-esparki"_s, u"onda-ajustes"_s, u"onda-archivos"_s};
        if (que == "subtitulos"_L1) { QProcess::startDetached(u"/usr/bin/python3"_s, {u"-I"_s, u"/usr/lib/onda/subtitulos.py"_s, u"alterna"_s}); return; }
        const QStringList p = que.split(u' ');
        if (validas.contains(p.first())) QProcess::startDetached(p.first(), p.mid(1));
    }
public Q_SLOTS:
    Q_SCRIPTABLE void Alerta(const QString &json)
    {
        const QJsonObject o = QJsonDocument::fromJson(json.left(4000).toUtf8()).object();
        if (const QString t = o.value(u"titulo"_s).toString().left(80); !t.isEmpty())
            Q_EMIT llega(o.value(u"tipo"_s).toString(), t, o.value(u"texto"_s).toString().left(120), QString(), QString());
    }
    // Un mensaje que se puede contestar. Lo trae la pieza del panel (Mensajes.qml); aca se ve y se escribe la respuesta.
    Q_SCRIPTABLE bool Mensaje(const QString &json)
    {
        const QJsonObject o = QJsonDocument::fromJson(json.left(8000).toUtf8()).object();
        if (!acepta || !o.contains("id"_L1)) return false;
        if (o.value("contesta"_L1).toBool()) { ultimo = uint(o.value("id"_L1).toDouble()); quien = o.value("titulo"_L1).toString().left(80); desde.start(); }
        Q_EMIT mensaje(o.toVariantMap());
        return true;
    }
    Q_SCRIPTABLE QString Espera()
    {
        if (!calledFromDBus()) return {};
        if (espera.type() != QDBusMessage::InvalidMessage) suelta(QString(), true);   // la anterior ya no la escucha nadie
        setDelayedReply(true); espera = message(); larga.start();
        if (!sale.isEmpty()) suelta(QString());
        return {};
    }
    Q_SCRIPTABLE void Contestado(bool si) { Q_EMIT contestado(si); }
    // Por voz o con «onda responde»: contesta el ultimo mensaje si llego hace menos de diez minutos. Devuelve a quien, o vacio.
    Q_SCRIPTABLE QString Contesta(const QString &texto)
    {
        if (!ultimo || !desde.isValid() || desde.elapsed() > 600000 || texto.trimmed().isEmpty()) return {};
        Q_EMIT quitalo(ultimo);
        responde(ultimo, texto);
        return quien.isEmpty() ? u"ese mensaje"_s : quien;
    }
    // El guion de KWin cuenta donde esta la ventana activa; Esparki manda el punto medido desde ella.
    // El mismo guion: si hay una ventana detras de la isla o solo el fondo.
    Q_SCRIPTABLE void Detras(bool si) { Q_EMIT detras(si); }
    Q_SCRIPTABLE void Ventana(int x, int y) { origen = QPoint(x, y); }
    Q_SCRIPTABLE void Puntero(int x, int y, const QString &texto) { const QPoint p = origen + QPoint(x, y); Q_EMIT puntero(p.x(), p.y(), texto.left(60)); }
    // Rutas o direcciones; vacia la lista, vacia la repisa.
    Q_SCRIPTABLE void Repisa(const QStringList &l) { QVariantList v; for (const QString &x : l.mid(0, 40)) if (const QUrl u = QUrl::fromUserInput(x); u.isValid() && (!u.isLocalFile() || QFileInfo::exists(u.toLocalFile()))) v << u; if (v.isEmpty() != l.isEmpty()) return; Q_EMIT repisa(v); }
    Q_SCRIPTABLE void Subtitulo(const QString &json) { Q_EMIT subtitulo(json.left(4000)); }
    // Claude maneja la PC: {"si":prendido,"usa":ahora mismo,"t":"que hace"}. Lo cuenta claude.py cada pocos segundos; si calla, la isla lo da por apagado.
    Q_SCRIPTABLE void Claude(const QString &json) { const QJsonObject o = QJsonDocument::fromJson(json.left(2000).toUtf8()).object(); Q_EMIT claude(o.value(u"si"_s).toBool(), o.value(u"usa"_s).toBool(), o.value(u"t"_s).toString().left(60)); }
    Q_SCRIPTABLE void Windows() { QProcess::startDetached(u"/usr/bin/python3"_s, {u"-I"_s, u"/usr/lib/onda/encendido.py"_s, u"windows"_s}); }      // desde la pantalla de la clave, que no puede abrir programas
    Q_SCRIPTABLE void Barra() { Q_EMIT barra(); }
    Q_SCRIPTABLE void Mira() { Q_EMIT mira(); }
    Q_SCRIPTABLE void Tiempo(double minutos) { if (minutos > 0 && minutos <= 1440) Q_EMIT tiempo(minutos); }
    // Lo avisa el guion de KWin. Se apaga lo que gasta grafica y al salir vuelve justo lo que habia.
    Q_SCRIPTABLE void JuegoEs(const QString &clase, const QString &titulo)
    {
        QProcess::startDetached(u"/usr/bin/python3"_s, clase.isEmpty() ? QStringList{u"-I"_s, u"/usr/lib/onda/juego.py"_s, u"sale"_s} : QStringList{u"-I"_s, u"/usr/lib/onda/juego.py"_s, u"entra"_s, clase.left(80), titulo.left(80)});
    }
    Q_SCRIPTABLE void Juego(bool si)
    {
        const QSettings a(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/ondarc"_s, QSettings::IniFormat);
        if (si == jugando || (si && !a.value(u"Juegos/auto"_s, true).toBool())) return;
        jugando = si;
        const auto efecto = [](const QString &met) {
            auto m = QDBusMessage::createMethodCall(u"org.kde.KWin"_s, u"/Effects"_s, u"org.kde.kwin.Effects"_s, met);
            m << u"forceblur"_s;
            return m;
        };
        auto bus = QDBusConnection::sessionBus();
        if (si) {
            pedir(bus, efecto(u"isEffectLoaded"_s), this, [this, bus, efecto](const QDBusMessage &r) {
                habiaVidrio = r.arguments().value(0).toBool();
                if (habiaVidrio && jugando) bus.asyncCall(efecto(u"unloadEffect"_s));
            });
        } else if (habiaVidrio) {
            bus.asyncCall(efecto(u"loadEffect"_s));
        }
        Q_EMIT juego(si);
        // Pasar a Gaming solo si se pidio. Volver espera: salir un momento a otra ventana no es cerrar el juego.
        if (!a.value(u"Juegos/modo"_s, false).toBool()) return;
        if (si) {
            vuelve.stop();
            if (!cambiado) { cambiado = true; modos({u"pon"_s, u"gaming"_s}); }
        } else {
            vuelve.start(45000);
        }
    }
Q_SIGNALS:
    void juego(bool si);
    void detras(bool si);
    void barra();
    void mensaje(const QVariantMap &d);
    void contestado(bool si);
    void quitalo(uint id);
    void mira();
    void repisa(const QVariantList &urls);
    void puntero(int x, int y, const QString &texto);
    void claude(bool si, bool usa, const QString &t);
    void subtitulo(const QString &json);
    // boton y orden solo los pone la propia isla: lo que llega por D-Bus nunca trae que abrir.
    void llega(const QString &tipo, const QString &titulo, const QString &texto, const QString &boton, const QString &orden);
    void tiempo(double minutos);
private Q_SLOTS:
    void defensa(const QString &json)
    {
        const QJsonObject o = QJsonDocument::fromJson(json.toUtf8()).object();
        const QString t = o.value(u"tipo"_s).toString();
        Q_EMIT llega(t, o.value(u"titulo"_s).toString().left(80), o.value(u"texto"_s).toString().left(120), t == "peligro"_L1 ? u"Ver"_s : QString(), u"onda-defensa cuarentena"_s);
    }
private:
    static QByteArray lee(const QString &r) { QFile f(r); return f.open(QIODevice::ReadOnly) ? f.read(64).trimmed() : QByteArray(); }
    void vigila()
    {
        // Calor sostenido: tres lecturas seguidas, y no se repite hasta que baje de verdad.
        const int g = calor.isEmpty() ? 0 : lee(calor).toInt() / 1000;
        caliente = g >= 95 ? caliente + 1 : g < 85 ? 0 : caliente;
        if (caliente == 3) Q_EMIT llega(u"cuidado"_s, u"La PC está muy caliente"_s, u"%1 grados. Libera las rejillas o baja el modo"_s.arg(g), QString(), QString());
        if (vueltas++ % 60 == 0) {
            const QStorageInfo d(QDir::homePath());
            const bool poco = d.isValid() && d.bytesAvailable() < 5'000'000'000LL && !d.isReadOnly() && d.fileSystemType() != "overlay";
            if (poco && !lleno) Q_EMIT llega(u"cuidado"_s, u"Queda poco espacio"_s, u"%1 GB libres"_s.arg(d.bytesAvailable() / 1'000'000'000), u"Ver"_s, u"onda-archivos espacio"_s);
            lleno = poco;
        }
    }
    static void modos(QStringList a) { a.prepend(u"/usr/lib/onda/modos.py"_s); a.prepend(u"-I"_s); QProcess::startDetached(u"/usr/bin/python3"_s, a); }
    void suelta(const QString &t, bool vieja = false)
    {
        if (espera.type() == QDBusMessage::InvalidMessage) return;
        larga.stop();
        QDBusConnection::sessionBus().send(espera.createReply(vieja || sale.isEmpty() ? t : sale));
        if (!vieja) sale.clear();
        espera = QDBusMessage();
    }
    bool acepta = false;
    uint ultimo = 0;
    QString quien, sale;
    QElapsedTimer desde;
    QDBusMessage espera;
    QTimer larga;
    QPoint origen;
    QTimer vuelve;
    bool cambiado = false;
    QString calor;
    int caliente = 0;
    uint vueltas = 0;
    bool lleno = false, jugando = false, habiaVidrio = false;
};

// Lo que se conecta y se suelta: aparatos por Bluetooth e internet. La isla lo cuenta con una animacion corta.
class Enlaces : public QObject
{
    Q_OBJECT
public:
    explicit Enlaces(QObject *p) : QObject(p), bus(QDBusConnection::systemBus())
    {
        bus.connect(BZ, QString(), PROPS, u"PropertiesChanged"_s, this, SLOT(aparato(QString,QVariantMap,QStringList,QDBusMessage)));
        bus.connect(NM, QString(), ACT, u"StateChanged"_s, this, SLOT(red(uint,uint,QDBusMessage)));
        // Al entrar se conecta todo de golpe: contarlo seria ruido.
        QTimer::singleShot(12000, this, [this] { atento = true; });
    }
Q_SIGNALS:
    void enlace(const QVariantMap &d);
private Q_SLOTS:
    void aparato(const QString &inter, const QVariantMap &v, const QStringList &, const QDBusMessage &m)
    {
        if (!atento || inter != "org.bluez.Device1"_L1 || !v.contains(u"Connected"_s)) return;
        const bool si = v.value(u"Connected"_s).toBool();
        const QString ruta = m.path();
        // La bateria llega un momento despues de conectar.
        QTimer::singleShot(si ? 1300 : 0, this, [this, si, ruta] {
            todo(BZ, ruta, inter1, [this, si, ruta](const QVariantMap &d) {
                if (si != d.value(u"Connected"_s).toBool()) return;
                QVariantMap r{{u"tipo"_s, u"bt"_s}, {u"si"_s, si}, {u"nombre"_s, d.value(u"Alias"_s).toString().left(40)}, {u"icono"_s, d.value(u"Icon"_s).toString()}, {u"carga"_s, -1}};
                if (!si) { Q_EMIT enlace(r); return; }
                todo(BZ, ruta, u"org.bluez.Battery1"_s, [this, r](const QVariantMap &b) mutable {
                    if (b.contains(u"Percentage"_s)) r[u"carga"_s] = b.value(u"Percentage"_s).toInt();
                    Q_EMIT enlace(r);
                });
            });
        });
    }
    void red(uint estado, uint, const QDBusMessage &m)
    {
        if (!atento || (estado != 1 && estado != 2 && estado != 4)) return;   // conectando, conectada, suelta
        const QString ruta = m.path();
        if (estado == 4) {
            if (const auto d = redes.take(ruta); !d.isEmpty()) Q_EMIT enlace({{u"tipo"_s, u"red"_s}, {u"fase"_s, u"fuera"_s}, {u"nombre"_s, d.value(u"Id"_s)}, {u"clase"_s, d.value(u"Type"_s)}});
            return;
        }
        todo(NM, ruta, ACT, [this, ruta, estado](const QVariantMap &d) {
            const QString t = d.value(u"Type"_s).toString();
            if (t != "802-11-wireless"_L1 && t != "802-3-ethernet"_L1 && t != "vpn"_L1 && t != "wireguard"_L1) return;
            redes.insert(ruta, d);
            Q_EMIT enlace({{u"tipo"_s, u"red"_s}, {u"fase"_s, estado == 1 ? u"va"_s : u"listo"_s}, {u"nombre"_s, d.value(u"Id"_s).toString().left(40)}, {u"clase"_s, t}});
        });
    }
private:
    template<typename F> void todo(const QString &serv, const QString &ruta, const QString &inter, F listo)
    {
        auto m = QDBusMessage::createMethodCall(serv, ruta, PROPS, u"GetAll"_s);
        m << inter;
        auto *w = new QDBusPendingCallWatcher(bus.asyncCall(m, 4000), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [listo](QDBusPendingCallWatcher *w) mutable {
            listo(w->isError() ? QVariantMap() : qdbus_cast<QVariantMap>(w->reply().arguments().value(0)));
            w->deleteLater();
        });
    }
    const QString BZ = u"org.bluez"_s, inter1 = u"org.bluez.Device1"_s, NM = u"org.freedesktop.NetworkManager"_s, ACT = u"org.freedesktop.NetworkManager.Connection.Active"_s;
    QDBusConnection bus;
    QHash<QString, QVariantMap> redes;
    bool atento = false;
};

// El asistente: la isla muestra lo que oye, piensa y contesta.
class Asistente : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString fase MEMBER fase NOTIFY cambio)
    Q_PROPERTY(QString texto MEMBER texto NOTIFY cambio)
    Q_PROPERTY(bool espera MEMBER espera NOTIFY cambio)
public:
    explicit Asistente(QObject *p) : QObject(p)
    {
        auto b = QDBusConnection::sessionBus();
        b.connect(S, R, S, u"Cambio"_s, this, SLOT(llego(QString)));
        b.connect(S, R, S, u"Nivel"_s, this, SIGNAL(nivel(double)));
        auto *w = new QDBusServiceWatcher(S, b, QDBusServiceWatcher::WatchForUnregistration, this);
        connect(w, &QDBusServiceWatcher::serviceUnregistered, this, [this] { llego(u"{}"_s); }); // si se cae, la isla no queda pegada
        // Si Esparki ya estaba esperando cuando la isla arranco. No lo despierta: solo pregunta si vive.
        auto pregunta = QDBusMessage::createMethodCall(S, R, S, u"Estado"_s);
        pregunta.setAutoStartService(false);
        auto *e = new QDBusPendingCallWatcher(b.asyncCall(pregunta), this);
        connect(e, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *e) {
            if (!e->isError()) { espera = QJsonDocument::fromJson(e->reply().arguments().value(0).toString().toUtf8()).object().value(u"espera"_s).toBool(); Q_EMIT cambio(); }
            e->deleteLater();
        });
    }
    Q_INVOKABLE void escucha() { QDBusConnection::sessionBus().asyncCall(QDBusMessage::createMethodCall(S, R, S, u"Escucha"_s)); }
    Q_INVOKABLE void confirma(bool si)
    {
        auto m = QDBusMessage::createMethodCall(S, R, S, u"Confirma"_s);
        m << si;
        QDBusConnection::sessionBus().asyncCall(m);
    }
Q_SIGNALS:
    void cambio();
    void nivel(double n);
private Q_SLOTS:
    void llego(const QString &json)
    {
        const QJsonObject o = QJsonDocument::fromJson(json.toUtf8()).object();
        // Lo que se escribe en su chat se contesta alli: la isla no se mete
        fase = o.value(u"chat"_s).toBool() ? u"nada"_s : o.value(u"fase"_s).toString(u"nada"_s);
        espera = o.value(u"espera"_s).toBool();
        if (fase != "nada"_L1) texto = o.value(u"texto"_s).toString();
        Q_EMIT cambio();
    }
private:
    const QString S = u"org.onda.Esparki"_s, R = u"/org/onda/Esparki"_s;
    bool espera = false;
    QString fase = u"nada"_s, texto;
};

// La repisa de la isla: que es cada cosa que se suelta, y lo guardado aunque se reinicie la PC.
class Estante : public QObject
{
    Q_OBJECT
public:
    using QObject::QObject;
    Q_INVOKABLE QVariantMap mira(const QUrl &u) const
    {
        const QFileInfo f(u.toLocalFile());
        const QMimeType m = u.isLocalFile() ? QMimeDatabase().mimeTypeForFile(f) : QMimeType();
        QString icono = u.isLocalFile() ? (QIcon::hasThemeIcon(m.iconName()) ? m.iconName() : m.genericIconName()) : u"text-html"_s;
        const QString n = u.isLocalFile() ? f.fileName() : u.host() + u.path();
        return {{u"u"_s, u.toString(QUrl::FullyEncoded)}, {u"nombre"_s, n.left(120)}, {u"icono"_s, icono}, {u"texto"_s, QString()},
                {u"foto"_s, m.name().startsWith("image/"_L1) && f.size() < 60'000'000}};
    }
    // Lo que ya no existe se cae solo.
    Q_INVOKABLE QVariantList lee() const
    {
        QFile f(archivo()); QVariantList l;
        if (!f.open(QIODevice::ReadOnly)) return l;
        for (const auto &x : QJsonDocument::fromJson(f.readAll()).array().toVariantList())
            if (const QUrl u(x.toMap().value(u"u"_s).toString()); !u.isLocalFile() || QFileInfo::exists(u.toLocalFile())) l << x;
        return l;
    }
    Q_INVOKABLE bool vive(const QString &u) const { const QUrl q(u); return !q.isLocalFile() || QFileInfo::exists(q.toLocalFile()); }
    Q_INVOKABLE void guarda(const QVariantList &l) const
    {
        QDir().mkpath(QFileInfo(archivo()).path());
        QSaveFile f(archivo());
        if (f.open(QIODevice::WriteOnly)) { f.write(QJsonDocument(QJsonArray::fromVariantList(l)).toJson(QJsonDocument::Compact)); f.commit(); }
    }
    Q_INVOKABLE void abre(const QString &u) const { const QUrl q(u); if (q.isLocalFile() || q.scheme() == "https"_L1 || q.scheme() == "http"_L1) QDesktopServices::openUrl(q); }
    Q_INVOKABLE void comparte(const QStringList &l) const { QStringList r; for (const QString &u : l) r << QUrl(u).toLocalFile(); if (!r.isEmpty()) QProcess::startDetached(u"onda-compartir"_s, r); }
private:
    static QString archivo() { return QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation) + u"/onda/repisa.json"_s; }
};

class Iconos : public QQuickImageProvider
{
public:
    Iconos() : QQuickImageProvider(Pixmap) {}
    QPixmap requestPixmap(const QString &id, QSize *t, const QSize &pide) override
    {
        const QSize s = pide.isValid() ? pide : QSize(96, 96);
        const QPixmap p = QIcon::fromTheme(id, QIcon::fromTheme(u"text-x-generic"_s)).pixmap(s);
        if (t) *t = p.size();
        return p;
    }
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
    Q_INVOKABLE void forma(qreal x, qreal y, qreal w, qreal h, qreal r, bool justa = false)
    {
        const QRect caja = QRectF(x, y, w, h).toRect();
        if (caja.isEmpty()) return;
        QPainterPath p;
        p.addRoundedRect(caja, r, r);
        const QRegion zona(p.toFillPolygon().toPolygon());
        if (zona == ultima && justa == ultimaJusta) return;
        ultima = zona; ultimaJusta = justa;
        // Recibe el raton un poco mas alla de lo que se ve y hasta el borde de la pantalla: arrastrando algo se le atina sin mirar.
        // Recogida es al reves: solo su raya, para no quitarle toques a la ventana de abajo.
        setMask(justa ? QRegion(QRect(caja.x(), 0, caja.width(), caja.bottom() + 1)) : zona + QRect(caja.x() - 26, 0, caja.width() + 52, caja.bottom() + 9));
        KWindowEffects::enableBlurBehind(this, true, zona);
    }
    Q_INVOKABLE void mostrar(bool si) { setVisible(si); }
    // Con subtitulos la isla se ve tambien sobre un video a pantalla completa; sin ellos vuelve a su capa.
    Q_INVOKABLE void encima(bool si) { if (QGuiApplication::platformName().startsWith("wayland"_L1)) { LayerShellQt::Window::get(this)->setLayer(si ? LayerShellQt::Window::LayerOverlay : LayerShellQt::Window::LayerTop); requestUpdate(); } }
    // Solo mientras se escribe una respuesta la isla recibe el teclado; al terminar vuelve a quien lo tenia.
    Q_INVOKABLE void teclea(bool si)
    {
        setFlag(Qt::WindowDoesNotAcceptFocus, !si);
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            LayerShellQt::Window::get(this)->setKeyboardInteractivity(si ? LayerShellQt::Window::KeyboardInteractivityExclusive : LayerShellQt::Window::KeyboardInteractivityNone);
            requestUpdate();
        }
        if (si) requestActivate();
    }
    static constexpr int ANCHO = 740, ALTO = 330;
private:
    QRegion ultima;
    bool ultimaJusta = false;
};

// Barra de juego (Windows + G): capa sobre el juego, con el motor /usr/lib/onda/juego.py detras.
class BarraJuego : public QQuickView
{
    Q_OBJECT
    Q_PROPERTY(bool abierta READ isVisible NOTIFY cambio)
    Q_PROPERTY(QVariantMap datos MEMBER datos NOTIFY cambio)
public:
    BarraJuego()
    {
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowStaysOnTopHint);
        setTitle(u"Barra de juego"_s);
        setResizeMode(SizeRootObjectToView);
        resize(QGuiApplication::primaryScreen()->size());
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerOverlay);
            l->setAnchors({LayerShellQt::Window::AnchorTop, LayerShellQt::Window::AnchorBottom, LayerShellQt::Window::AnchorLeft, LayerShellQt::Window::AnchorRight});
            l->setExclusiveZone(-1);
            l->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityExclusive);
            l->setScope(u"onda-juego"_s);
        }
        connect(&motor, &QProcess::readyReadStandardOutput, this, [this] {
            while (motor.canReadLine())
                if (const auto o = QJsonDocument::fromJson(motor.readLine()).object(); !o.isEmpty()) { datos = o.toVariantMap(); Q_EMIT cambio(); }
        });
        connect(this, &QWindow::visibleChanged, this, [this](bool si) {
            // El monitor solo corre con la barra a la vista: cerrada no gasta nada.
            if (si) motor.start(u"/usr/bin/python3"_s, {u"-I"_s, GUION, u"mira"_s}); else motor.terminate();
            Q_EMIT cambio();
        });
    }
    ~BarraJuego() override { motor.kill(); motor.waitForFinished(500); }
    Q_INVOKABLE void alterna() { if (isVisible()) hide(); else { show(); requestActivate(); } }
    Q_INVOKABLE void orden(const QStringList &a, bool cierra = false)
    {
        if (cierra) hide();
        // Con la barra cerrandose, la captura espera a que salga de la pantalla.
        QTimer::singleShot(cierra ? 450 : 0, this, [a] { QProcess::startDetached(u"/usr/bin/python3"_s, QStringList{u"-I"_s, GUION} + a); });
    }
    Q_INVOKABLE void abre(const QStringList &a) { static const QStringList v{u"onda-esparki"_s, u"onda-ajustes"_s, u"onda-archivos"_s, u"gtk-launch"_s}; if (!a.isEmpty() && v.contains(a.first())) { hide(); QProcess::startDetached(a.first(), a.mid(1)); } }
    Q_INVOKABLE QString capturas() const { return QStandardPaths::writableLocation(QStandardPaths::MoviesLocation) + u"/Capturas"_s; }
    Q_INVOKABLE void vidrio(const QVariantList &cajas)
    {
        QRegion r;
        for (const auto &c : cajas) { const QRectF q = c.toRectF(); QPainterPath p; p.addRoundedRect(q, 24, 24); r += QRegion(p.toFillPolygon().toPolygon()); }
        KWindowEffects::enableBlurBehind(this, true, r);
    }
Q_SIGNALS:
    void cambio();
private:
    inline static const QString GUION = u"/usr/lib/onda/juego.py"_s;
    QProcess motor;
    QVariantMap datos;
};

// El puntero de Esparki: se ve encima de todo y nunca recibe clics.
class CapaPuntero : public QQuickView
{
    Q_OBJECT
public:
    CapaPuntero()
    {
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowStaysOnTopHint | Qt::WindowDoesNotAcceptFocus | Qt::WindowTransparentForInput | Qt::BypassWindowManagerHint);
        setTitle(u"Puntero de Esparki"_s);
        setResizeMode(SizeRootObjectToView);
        setGeometry(QGuiApplication::primaryScreen()->geometry());
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerOverlay);
            l->setAnchors({LayerShellQt::Window::AnchorTop, LayerShellQt::Window::AnchorBottom, LayerShellQt::Window::AnchorLeft, LayerShellQt::Window::AnchorRight});
            l->setExclusiveZone(-1);
            l->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
            l->setScope(u"onda-puntero"_s);
        }
    }
    Q_INVOKABLE void guarda() { hide(); }
    void va(int x, int y, const QString &t) 
    {
        if (!isVisible()) {
            show();
            // Sin zona propia, el vidrio desenfocaria la pantalla entera detras de esta capa.
            KWindowEffects::enableBlurBehind(this, true, QRegion(0, 0, 1, 1));
        }
        QMetaObject::invokeMethod(rootObject(), "va", Q_ARG(QVariant, x), Q_ARG(QVariant, y), Q_ARG(QVariant, t));
    }
};

// La mira de los juegos: un cuadrito al centro, encima de todo y sin recibir clics. Se guarda como la dejaste.
class CapaMira : public QQuickView
{
    Q_OBJECT
    Q_PROPERTY(QString forma READ forma NOTIFY cambio)
    Q_PROPERTY(QString color READ color NOTIFY cambio)
    Q_PROPERTY(int lado READ lado NOTIFY cambio)
    Q_PROPERTY(bool puesta READ isVisible NOTIFY cambio)
public:
    CapaMira()
    {
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowStaysOnTopHint | Qt::WindowDoesNotAcceptFocus | Qt::WindowTransparentForInput | Qt::BypassWindowManagerHint);
        setTitle(u"Mira"_s); setResizeMode(SizeRootObjectToView); resize(80, 80);
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerOverlay);
            l->setExclusiveZone(-1);
            l->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
            l->setScope(u"onda-puntero"_s);       // sin anclas queda al centro exacto
        } else { const QRect g = QGuiApplication::primaryScreen()->geometry(); setPosition(g.center() - QPoint(39, 39)); }
        connect(this, &QWindow::visibleChanged, this, &CapaMira::cambio);
    }
    QString forma() const { return s.value(u"Mira/forma"_s, u"abierta"_s).toString(); }
    QString color() const { const QString c = s.value(u"Mira/color"_s).toString(); return QColor::isValidColorName(c) ? c : u"#5dff7a"_s; }
    int lado() const { return qBound(8, s.value(u"Mira/lado"_s, 26).toInt(), 60); }
    Q_INVOKABLE void pon(const QString &k, const QVariant &v) { static const QStringList q{u"forma"_s, u"color"_s, u"lado"_s}; if (q.contains(k)) { s.setValue(u"Mira/"_s + k, v); Q_EMIT cambio(); } }
    Q_INVOKABLE void alterna() { if (isVisible()) hide(); else { show(); KWindowEffects::enableBlurBehind(this, true, QRegion(0, 0, 1, 1)); } }
Q_SIGNALS:
    void cambio();
private:
    QSettings s{QStandardPaths::writableLocation(QStandardPaths::ConfigLocation) + u"/onda-mira.ini"_s, QSettings::IniFormat};
};

// Tarjeta del aparato que se conecta, abajo al centro. No roba el teclado de lo que se este haciendo.
class CapaAparato : public QQuickView
{
    Q_OBJECT
    Q_PROPERTY(bool quieto MEMBER quieto NOTIFY cambio)
public:
    CapaAparato()
    {
        setColor(Qt::transparent);
        setFlags(Qt::FramelessWindowHint | Qt::WindowStaysOnTopHint | Qt::WindowDoesNotAcceptFocus | Qt::BypassWindowManagerHint);
        setTitle(u"Aparato conectado"_s);
        setResizeMode(SizeRootObjectToView);
        const QRect p = QGuiApplication::primaryScreen()->geometry();
        resize(460, 560);
        setPosition(p.center().x() - 230, p.bottom() - 560 - 72);
        if (QGuiApplication::platformName().startsWith("wayland"_L1)) {
            auto *l = LayerShellQt::Window::get(this);
            l->setLayer(LayerShellQt::Window::LayerOverlay);
            l->setAnchors({LayerShellQt::Window::AnchorBottom});
            l->setMargins({0, 0, 0, 72});
            l->setExclusiveZone(-1);
            l->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
            l->setScope(u"onda-aparato"_s);
        }
    }
    // Contesta si se hace cargo: sin modelo parecido, lo cuenta la isla.
    Q_INVOKABLE bool muestra(const QVariantMap &d)
    {
        QVariant hay;
        const QSettings k(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u"/kdeglobals"_s, QSettings::IniFormat);
        quieto = k.value(u"KDE/AnimationDurationFactor"_s, 1).toDouble() == 0;
        Q_EMIT cambio();
        if (!rootObject()) return false;
        rootObject()->setProperty("d", d);
        if (rootObject()->property("modelo").toString().isEmpty()) return false;
        if (!isVisible()) show();
        return QMetaObject::invokeMethod(rootObject(), "llega", Q_ARG(QVariant, d));
    }
    Q_INVOKABLE void suelta(const QString &nombre)
    {
        if (isVisible() && rootObject()->property("d").toMap().value(u"nombre"_s) == nombre) QMetaObject::invokeMethod(rootObject(), "baja");
    }
    Q_INVOKABLE void abre(const QString &pagina) const { if (pagina == "pantalla"_L1) QProcess::startDetached(u"onda-ajustes"_s, {pagina}); }
    Q_INVOKABLE void forma(qreal x, qreal y, qreal w, qreal h, qreal r)
    {
        QPainterPath p;
        p.addRoundedRect(QRectF(x, y, w, h), r, r);
        const QRegion z = QRegion(p.toFillPolygon().toPolygon()) & QRect(QPoint(), size());
        // Fuera de la tarjeta los toques son de lo que haya detras.
        setMask(z.isEmpty() ? QRegion(0, 0, 1, 1) : z);
        KWindowEffects::enableBlurBehind(this, true, z.isEmpty() ? QRegion(0, 0, 1, 1) : z);
    }
Q_SIGNALS:
    void cambio();
private:
    bool quieto = false;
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
    auto *alertas = new Alertas(&app);
    Ventana v;
    v.rootContext()->setContextProperty(u"medios"_s, new Medios(&app));
    v.rootContext()->setContextProperty(u"energia"_s, new Energia(&app));
    auto *gustos = new Gustos(&app);
    v.rootContext()->setContextProperty(u"gustos"_s, gustos);
    v.rootContext()->setContextProperty(u"alertas"_s, alertas);
    v.rootContext()->setContextProperty(u"enlaces"_s, new Enlaces(&app));
    v.rootContext()->setContextProperty(u"esparki"_s, new Asistente(&app));
    CapaAparato aparato;
    aparato.rootContext()->setContextProperty(u"capa"_s, &aparato);
    aparato.rootContext()->setContextProperty(u"gustos"_s, gustos);
    aparato.setSource(QUrl(u"qrc:/Aparato.qml"_s));
    v.rootContext()->setContextProperty(u"aparato"_s, &aparato);
    v.rootContext()->setContextProperty(u"estante"_s, new Estante(&app));
    Captura captura;
    auto *puerta = new PuertaCaptura(&captura, &app);
    auto *grabacion = new Grabacion(&app);
    puerta->para = [grabacion] { if (grabacion->property("fase") == u"nada"_s) return false; grabacion->para(); return true; };
    QObject::connect(&captura, &Captura::grabar, grabacion, &Grabacion::empieza);
    QObject::connect(&captura, &Captura::quedo, &app, [](const QString &r, int, int, const QString &que) {
        // Cada salida usa la app que ya hace eso: el texto lo lee el portapapeles, la foto la explica la Biblioteca de IA
        const QString copia = u"/usr/lib/onda/portapapeles.py"_s;
        if (que == "comparte"_L1) QProcess::startDetached(u"onda-compartir"_s, {r});
        else if (que == "texto"_L1 || que == "traduce"_L1) QProcess::startDetached(u"/usr/bin/python3"_s, {u"-I"_s, copia, u"recoge"_s, r, que});
        else if (que == "pregunta"_L1) QProcess::startDetached(u"onda-ia"_s, {u"foto:"_s + r});
    });
    v.rootContext()->setContextProperty(u"captura"_s, &captura);
    v.rootContext()->setContextProperty(u"grabacion"_s, grabacion);
    v.engine()->addImageProvider(u"icono"_s, new Iconos);
    v.rootContext()->setContextProperty(u"ventana"_s, &v);
    v.setSource(QUrl(u"qrc:/Isla.qml"_s));
    if (v.status() == QQuickView::Error) return 1;
    CapaMira mira;
    BarraJuego barra;
    barra.rootContext()->setContextProperty(u"mira"_s, &mira);
    barra.rootContext()->setContextProperty(u"barra"_s, &barra);
    barra.setSource(QUrl(u"qrc:/Barra.qml"_s));
    mira.rootContext()->setContextProperty(u"mira"_s, &mira);
    mira.setSource(QUrl(u"qrc:/Mira.qml"_s));
    QObject::connect(alertas, &Alertas::mira, &mira, &CapaMira::alterna);
    CapaPuntero punta;
    punta.rootContext()->setContextProperty(u"capa"_s, &punta);
    punta.setSource(QUrl(u"qrc:/Puntero.qml"_s));
    QObject::connect(alertas, &Alertas::puntero, &punta, &CapaPuntero::va);
    QObject::connect(alertas, &Alertas::barra, &barra, &BarraJuego::alterna);
    if (v.rootObject()->property("mostrada").toBool()) v.show(); // quedar delante de la barra es tarea del guion de KWin «onda-isla»
    // Abrirla pide 20 MB que despues no usa: se devuelven al sistema, y otra vez cada media hora
    QTimer ahorro; QObject::connect(&ahorro, &QTimer::timeout, [] { malloc_trim(0); }); ahorro.start(1800000); QTimer::singleShot(40000, [] { malloc_trim(0); });
    return app.exec();
}
#include "main.moc"
