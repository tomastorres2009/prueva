// Base de las apps de Onda (Ajustes, Defensa...). La interfaz esta en QML; aca solo se lee y se escribe en el sistema.
// APP_ID y APP_RAIZ los pone CMake: un programa por app, con el mismo motor.
#include <KConfig>
#include <KConfigGroup>
#include <KWindowSystem>
#include <QClipboard>
#include <QDBusConnection>
#include <QDBusConnectionInterface>
#include <QDBusInterface>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QDBusReply>
#include <QDBusVariant>
#include <QDeadlineTimer>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QFileSystemWatcher>
#include <QIcon>
#include <QGuiApplication>
#include <QJSValue>
#include <QMimeData>
#include <QPointer>
#include <QProcess>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickImageProvider>
#include <QQuickWindow>
#include <QStandardPaths>
#include <QStorageInfo>
#include <QStyleHints>
#include <QThreadPool>
#include <QTimer>
#include <QUrl>
#include <sys/xattr.h>

#include "mpris.h"

using namespace Qt::StringLiterals;

class Sistema : public QObject
{
    Q_OBJECT
public:
    using QObject::QObject;

    // Configuracion de KDE: respeta lo que venga de fabrica en /etc/xdg y escribe solo en la carpeta del usuario.
    Q_INVOKABLE QVariant lee(const QString &archivo, const QString &grupo, const QString &clave, const QVariant &defecto) const
    {
        KConfig c(archivo, archivo.startsWith(u'/') ? KConfig::SimpleConfig : KConfig::NoGlobals);
        const KConfigGroup g = camino(c, grupo);
        return g.hasKey(clave) ? QVariant(g.readEntry(clave, QString())) : defecto;
    }
    Q_INVOKABLE void pon(const QString &archivo, const QString &grupo, const QString &clave, const QVariant &valor) const
    {
        KConfig c(archivo, KConfig::NoGlobals);
        camino(c, grupo).writeEntry(clave, valor, KConfig::Notify);
        c.sync();
    }
    // Orden de consola sin bloquear la ventana. Solo recibe textos fijos del programa, nunca algo escrito por la persona.
    Q_INVOKABLE void corre(const QString &orden, const QJSValue &listo = {})
    {
        auto *p = new QProcess(this);
        connect(p, &QProcess::finished, this, [p, listo](int salida, QProcess::ExitStatus) mutable {
            if (listo.isCallable()) listo.call({QString::fromUtf8(p->readAllStandardOutput()).trimmed(), salida});
            p->deleteLater();
        });
        connect(p, &QProcess::errorOccurred, p, [p](QProcess::ProcessError e) { if (e == QProcess::FailedToStart) p->deleteLater(); });
        p->setProperty("corto", true);
        p->start(u"/bin/sh"_s, {u"-c"_s, orden});
    }
    // Un programa con sus datos por separado: sirve para rutas y textos de la persona, porque no pasa por la consola.
    Q_INVOKABLE void ejecuta(const QStringList &que, const QJSValue &listo = {})
    {
        auto *p = new QProcess(this);
        connect(p, &QProcess::finished, this, [p, listo](int salida, QProcess::ExitStatus) mutable {
            if (listo.isCallable()) listo.call({QString::fromUtf8(p->readAllStandardOutput()).trimmed(), salida});
            p->deleteLater();
        });
        connect(p, &QProcess::errorOccurred, p, [p](QProcess::ProcessError e) { if (e == QProcess::FailedToStart) p->deleteLater(); });
        p->setProperty("corto", true);
        p->setStandardInputFile(QProcess::nullDevice());
        p->start(que.first(), que.mid(1));
    }
    // Lo que hay en una carpeta. Se lee aparte: un disco lento o de red no congela la ventana.
    Q_INVOKABLE void carpeta(const QString &ruta, bool ocultos, const QJSValue &listo)
    {
        QPointer<Sistema> yo(this);
        QThreadPool::globalInstance()->start([yo, ruta, ocultos, listo] {
            QVariantList v; const QDir d(ruta); const bool hay = d.exists(), lee = QFileInfo(ruta).isReadable() && QFileInfo(ruta).isExecutable();
            if (hay && lee)
                for (const QFileInfo &f : d.entryInfoList(QDir::AllEntries | QDir::NoDotAndDotDot | QDir::System | (ocultos ? QDir::Hidden : QDir::Filter(0)), QDir::Name | QDir::IgnoreCase | QDir::LocaleAware)) {
                    if (f.fileName().startsWith(u".onda-parte-")) continue;     // una copia a medias
                    char q[64]; const auto n = getxattr(QFile::encodeName(f.filePath()).constData(), "user.xdg.tags", q, sizeof q);
                    v << QVariantMap{{u"n"_s, f.fileName()}, {u"r"_s, f.filePath()}, {u"d"_s, f.isDir()}, {u"t"_s, f.isDir() ? 0 : double(f.size())}, {u"c"_s, double(f.lastModified().toSecsSinceEpoch())}, {u"o"_s, f.isHidden()}, {u"e"_s, f.isSymLink()}, {u"q"_s, n > 0 ? QString::fromUtf8(q, n).section(u',', 0, 0) : QString()}};
                }
            const QString mal = !hay ? u"Esa carpeta ya no está"_s : !lee ? u"No tienes permiso para ver esta carpeta"_s : QString();
            const bool escribe = QFileInfo(ruta).isWritable();
            QMetaObject::invokeMethod(qApp, [yo, v, mal, escribe, listo]() mutable { if (yo && listo.isCallable()) { auto *e = qjsEngine(yo); listo.call({e ? e->toScriptValue(v) : QJSValue(), mal, escribe}); } }, Qt::QueuedConnection);
        });
    }
    Q_INVOKABLE void vigila(const QStringList &rutas)
    {
        if (!ojo) { ojo = new QFileSystemWatcher(this); connect(ojo, &QFileSystemWatcher::directoryChanged, this, &Sistema::cambio); }
        if (const auto v = ojo->directories(); !v.isEmpty()) ojo->removePaths(v);
        for (const QString &r : rutas) if (QFileInfo(r).isDir()) ojo->addPath(r);
    }
    Q_INVOKABLE bool mismoDisco(const QString &a, const QString &b) const { return QStorageInfo(QFileInfo(a).path()).device() == QStorageInfo(b).device(); }
    Q_INVOKABLE QVariantMap disco(const QString &r) const { const QStorageInfo s(r); return {{u"libre"_s, double(s.bytesAvailable())}, {u"total"_s, double(s.bytesTotal())}}; }
    // Copiar y cortar se entienden con las demas apps (KDE, GNOME, Chrome).
    Q_INVOKABLE void ponRutas(const QStringList &rutas, bool corta) const
    {
        auto *m = new QMimeData; QList<QUrl> u; QByteArray g = corta ? "cut" : "copy";
        for (const QString &r : rutas) { u << QUrl::fromLocalFile(r); g += '\n' + u.last().toEncoded(); }
        m->setUrls(u); m->setText(rutas.join(u'\n')); m->setData(u"application/x-kde-cutselection"_s, corta ? "1" : "0"); m->setData(u"x-special/gnome-copied-files"_s, g);
        QGuiApplication::clipboard()->setMimeData(m);
    }
    Q_INVOKABLE void ponTexto(const QString &t) const { QGuiApplication::clipboard()->setText(t); }
    Q_INVOKABLE QVariantMap rutasCopiadas() const
    {
        const auto *m = QGuiApplication::clipboard()->mimeData(); QStringList v;
        if (m) for (const QUrl &u : m->urls()) if (u.isLocalFile()) v << u.toLocalFile();
        return {{u"rutas"_s, v}, {u"corta"_s, m && (m->data(u"application/x-kde-cutselection"_s) == "1" || m->data(u"x-special/gnome-copied-files"_s).startsWith("cut"))}};
    }
    Q_INVOKABLE QString ruta(const QUrl &u) const { return u.isLocalFile() ? u.toLocalFile() : QString(); }
    Q_INVOKABLE QString direccion(const QString &r) const { return QString::fromLatin1(QUrl::fromLocalFile(r).toEncoded()); }
    Q_INVOKABLE bool abre(const QStringList &que) const { return !que.isEmpty() && QProcess::startDetached(que.first(), que.mid(1)); }
    Q_INVOKABLE QString archivo(const QString &ruta) const
    {
        QFile f(ruta);
        return f.open(QIODevice::ReadOnly) ? QString::fromUtf8(f.read(65536)).trimmed() : QString();
    }
    // Lo que contesta una ventana que se abrio para preguntar: sale por la salida normal del programa
    Q_INVOKABLE void responde(const QString &t) const { QFile f; if (f.open(stdout, QIODevice::WriteOnly)) { f.write(t.toUtf8() + '\n'); f.flush(); } }
    // Queda pegada encima de la ventana que la pidio, aunque sea de otro programa
    Q_INVOKABLE void encimaDe(QQuickWindow *w, const QString &quien) const
    {   // Los programas mandan «wayland:…» o «x11:hexadecimal»; KWindowSystem quiere el de Wayland pelado
        if (!w || quien.isEmpty()) return;
        QString id = quien; bool sirve = true;
        if (id.startsWith(u"wayland:")) { id = id.mid(8); sirve = KWindowSystem::isPlatformWayland(); }
        else if (id.startsWith(u"x11:")) { const auto n = id.mid(4).toULongLong(&sirve, 16); if (sirve && KWindowSystem::isPlatformX11()) if (QWindow *p = QWindow::fromWinId(WId(n))) { p->setParent(nullptr); w->setTransientParent(p); } return; }
        // En Wayland hay que esperar a que la ventana exista de verdad para el escritorio: antes del primer cuadro el pedido se pierde
        if (sirve && !id.isEmpty()) QObject::connect(w, &QQuickWindow::frameSwapped, w, [w, id] { KWindowSystem::setMainWindow(w, id); }, Qt::ConnectionType(Qt::QueuedConnection | Qt::SingleShotConnection));
    }
    Q_INVOKABLE bool existe(const QString &ruta) const { return QFile::exists(ruta); }
    Q_INVOKABLE QString programa(const QString &n) const { return QStandardPaths::findExecutable(n); }
    Q_INVOKABLE QString lugarDePaso(const QString &n) const { return QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation) + u'/' + n; }   // en memoria, solo de esta persona
    Q_INVOKABLE QString casa() const { return QDir::homePath(); }
    Q_INVOKABLE bool copia(const QString &de, const QString &a) const
    {
        QDir().mkpath(QFileInfo(a).path());
        return QFile::exists(a) || QFile::copy(de, a);
    }
    // Solo borra entradas de «abrir al encender».
    Q_INVOKABLE bool quitaInicio(const QString &nombre) const
    {
        return !nombre.contains(u'/') && QFile::remove(QDir::homePath() + u"/.config/autostart/"_s + nombre);
    }
    // Lo ultimo que se supo de cada pagina, mientras la ventana siga abierta: al volver a entrar los interruptores salen como estan, sin brincar
    QHash<QString, QString> sabidos;
    Q_INVOKABLE QString sabido(const QString &k) const { return sabidos.value(k); }
    Q_INVOKABLE void anota(const QString &k, const QString &v) { sabidos.insert(k, v); }
    // Guion de Plasma: para el fondo y la barra. Devuelve lo que imprima el guion.
    Q_INVOKABLE void plasma(const QString &guion, const QJSValue &listo = {})
    {
        alEscritorio(guion, listo, 30);
    }
    // Al poner una carpeta en la barra el escritorio se cierra y vuelve: lo que se toque mientras tanto espera, no se pierde.
    void alEscritorio(const QString &guion, const QJSValue &listo, int veces)
    {
        auto m = QDBusMessage::createMethodCall(u"org.kde.plasmashell"_s, u"/PlasmaShell"_s, u"org.kde.PlasmaShell"_s, u"evaluateScript"_s);
        m.setArguments({guion});
        auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(m, 8000), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [this, guion, listo, veces](QDBusPendingCallWatcher *w) mutable {
            w->deleteLater();
            const auto e = w->error().type();
            if (w->isError() && veces > 0 && (e == QDBusError::ServiceUnknown || e == QDBusError::UnknownObject || (e == QDBusError::NoReply && !QDBusConnection::sessionBus().interface()->isServiceRegistered(u"org.kde.plasmashell"_s)))) {
                QTimer::singleShot(800, this, [this, guion, listo, veces] { alEscritorio(guion, listo, veces - 1); });
                return;
            }
            if (listo.isCallable()) listo.call({w->isError() ? QString() : w->reply().arguments().value(0).toString()});
        });
    }
    Q_INVOKABLE void llama(const QString &serv, const QString &ruta, const QString &inter, const QString &met, const QVariantList &args = {}, const QJSValue &listo = {})
    {
        auto m = QDBusMessage::createMethodCall(serv, ruta, inter, met);
        m.setArguments(args);
        auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(m, 8000), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [listo](QDBusPendingCallWatcher *w) mutable {
            if (listo.isCallable()) listo.call({w->isError() ? QString() : w->reply().arguments().value(0).toString()});
            w->deleteLater();
        });
    }
    // Servicios propios de Onda en el bus del sistema (Defensa, Centro). Pueden tardar: polkit pide la clave.
    Q_INVOKABLE void pide(const QString &serv, const QString &ruta, const QString &met, const QVariantList &args = {}, const QJSValue &listo = {}) { manda(QDBusConnection::systemBus(), serv, ruta, met, args, listo); }
    // Lo mismo para los servicios de la sesion (Esparki).
    Q_INVOKABLE void dile(const QString &serv, const QString &ruta, const QString &met, const QVariantList &args = {}, const QJSValue &listo = {}) { manda(QDBusConnection::sessionBus(), serv, ruta, met, args, listo); }
    Q_INVOKABLE void escucha(const QString &serv, const QString &ruta, const QString &nombre)
    {
        QDBusConnection::systemBus().connect(serv, ruta, serv, nombre, this, SLOT(llego(QString)));
    }
    Q_INVOKABLE void atiende(const QString &serv, const QString &ruta, const QString &nombre)
    {
        QDBusConnection::sessionBus().connect(serv, ruta, serv, nombre, this, SLOT(llegoSesion(QString,QDBusMessage)));
    }
    // El aspecto cambio en otra ventana (o desde la terminal): que las abiertas se enteren.
    Q_INVOKABLE void atentos() { QDBusConnection::sessionBus().connect(QString(), u"/org/onda/Ajustes"_s, u"org.onda.Ajustes"_s, u"cambio"_s, this, SIGNAL(gusto())); }
    // Programa largo que va contando lo que hace, linea por linea (un analisis, por ejemplo).
    Q_INVOKABLE void sigue(const QString &id, const QStringList &que)
    {
        para(id);
        auto *p = new QProcess(this);
        p->setProcessChannelMode(QProcess::MergedChannels);
        largos.insert(id, p);
        connect(p, &QProcess::readyReadStandardOutput, this, [this, p, id] { while (p->canReadLine()) Q_EMIT linea(id, QString::fromUtf8(p->readLine()).trimmed()); });
        connect(p, &QProcess::finished, this, [this, p, id](int c, QProcess::ExitStatus) { if (largos.value(id) == p) largos.remove(id); Q_EMIT termino(id, c); p->deleteLater(); });
        p->start(que.first(), que.mid(1));
    }
    // Igual, pero con un dato que el programa lee por su entrada. Sirve para claves: en los argumentos las veria cualquiera.
    Q_INVOKABLE void entrega(const QString &id, const QStringList &que, const QString &dato)
    {
        sigue(id, que);
        if (auto *p = largos.value(id)) { p->setProperty("corto", true); p->write(dato.toUtf8()); p->closeWriteChannel(); }
    }
    // Al cerrar la ventana: lo que estaba guardando un cambio termina (Qt lo mataria a la mitad y el cambio se perdia).
    void termina()
    {
        QDeadlineTimer hasta(8000);
        const auto l = findChildren<QProcess *>();
        for (auto *p : l) {
            if (p->state() == QProcess::NotRunning || !p->property("corto").toBool()) continue;
            while (p->bytesToWrite() > 0 && !hasta.hasExpired() && p->waitForBytesWritten(int(hasta.remainingTime()))) { }
            p->waitForFinished(int(hasta.remainingTime()));
        }
    }
    Q_INVOKABLE void para(const QString &id) { if (auto *p = largos.take(id)) { p->terminate(); } }
    Q_INVOKABLE void senal(const QString &ruta, const QString &inter, const QString &nombre, const QVariantList &args = {}) const
    {
        auto m = QDBusMessage::createSignal(ruta, inter, nombre);
        m.setArguments(args);
        QDBusConnection::sessionBus().send(m);
    }
    // Mientras se ve un video la pantalla no se apaga ni se bloquea. Con el texto vacio vuelve a lo normal; si la app se cae, el sistema lo suelta solo.
    Q_INVOKABLE void despierto(const QString &porque)
    {
        quiere = !porque.isEmpty();
        auto pide = [](const QString &met, const QVariantList &a) { auto m = QDBusMessage::createMethodCall(u"org.freedesktop.ScreenSaver"_s, u"/ScreenSaver"_s, u"org.freedesktop.ScreenSaver"_s, met); m.setArguments(a); return m; };
        if (!quiere) { if (galleta) { QDBusConnection::sessionBus().send(pide(u"UnInhibit"_s, {galleta})); galleta = 0; } return; }
        if (galleta || pidiendo) return;
        pidiendo = true;
        auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(pide(u"Inhibit"_s, {QCoreApplication::applicationName(), porque}), 8000), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
            pidiendo = false; if (!w->isError()) galleta = w->reply().arguments().value(0).toUInt();
            w->deleteLater(); if (!quiere) despierto({});       // la pausa llego antes que la respuesta
        });
    }
    Q_INVOKABLE void kwin() { llama(u"org.kde.KWin"_s, u"/KWin"_s, u"org.kde.KWin"_s, u"reconfigure"_s); }
    // «reconfigure» solo prende y apaga efectos: para que uno lea sus valores nuevos hay que pedirselo por su nombre.
    Q_INVOKABLE void afina(const QString &n) { llama(u"org.kde.KWin"_s, u"/Effects"_s, u"org.kde.kwin.Effects"_s, u"reconfigureEffect"_s, {n}); }
    Q_INVOKABLE void efecto(const QString &n, bool si)
    {
        pon(u"kwinrc"_s, u"Plugins"_s, n + u"Enabled"_s, si);
        llama(u"org.kde.KWin"_s, u"/Effects"_s, u"org.kde.kwin.Effects"_s, si ? u"loadEffect"_s : u"unloadEffect"_s, {n});
    }
    // Paneles tactiles y ratones, segun los ve KWin. Escribir la propiedad tambien la deja guardada.
    Q_INVOKABLE QVariantMap tactil() const
    {
        const auto KW = u"org.kde.KWin"_s, IF = u"org.kde.KWin.InputDevice"_s;
        QDBusInterface g(KW, u"/org/kde/KWin/InputDevice"_s, u"org.kde.KWin.InputDeviceManager"_s);
        for (const QString &n : g.property("devicesSysNames").toStringList()) {
            const QString r = u"/org/kde/KWin/InputDevice/"_s + n;
            QDBusInterface d(KW, r, IF);
            if (!d.property("touchpad").toBool()) continue;
            return {{u"ruta"_s, r}, {u"tapToClick"_s, d.property("tapToClick")}, {u"naturalScroll"_s, d.property("naturalScroll")},
                    {u"pointerAcceleration"_s, d.property("pointerAcceleration")}, {u"disableWhileTyping"_s, d.property("disableWhileTyping")}};
        }
        return {};
    }
    Q_INVOKABLE void ponTactil(const QString &ruta, const QString &prop, const QVariant &v) const
    {
        QDBusInterface(u"org.kde.KWin"_s, ruta, u"org.kde.KWin.InputDevice"_s).setProperty(prop.toLatin1().constData(), prop == u"pointerAcceleration"_s ? QVariant(v.toDouble()) : v);
    }

    // Que el resto de Onda (isla, bloqueo) se entere de un cambio.
    Q_INVOKABLE void ponOnda(const QString &grupo, const QString &clave, const QVariant &v)
    {
        KConfig c(u"ondarc"_s, KConfig::SimpleConfig);
        c.group(grupo).writeEntry(clave, v);
        c.sync();
        senal(u"/org/onda/Ajustes"_s, u"org.onda.Ajustes"_s, u"cambio"_s);
    }
Q_SIGNALS:
    void gusto();
    void aviso(const QString &datos);
    void cambio(const QString &ruta);
    void suceso(const QString &nombre, const QString &datos);
    void linea(const QString &id, const QString &texto);
    void termino(const QString &id, int codigo);
private Q_SLOTS:
    void llego(const QString &d) { Q_EMIT aviso(d); }
    void llegoSesion(const QString &d, const QDBusMessage &m) { Q_EMIT suceso(m.member(), d); }
private:
    void manda(const QDBusConnection &bus, const QString &serv, const QString &ruta, const QString &met, const QVariantList &args, const QJSValue &listo)
    {
        auto m = QDBusMessage::createMethodCall(serv, ruta, serv, met);
        m.setArguments(args);
        m.setInteractiveAuthorizationAllowed(true);
        auto *w = new QDBusPendingCallWatcher(bus.asyncCall(m, 180000), this);
        connect(w, &QDBusPendingCallWatcher::finished, this, [listo](QDBusPendingCallWatcher *w) mutable {
            if (listo.isCallable()) listo.call({w->isError() ? QString() : w->reply().arguments().value(0).toString(), w->isError() ? w->error().message() : QString()});
            w->deleteLater();
        });
    }
    QHash<QString, QProcess *> largos;
    uint galleta = 0; bool quiere = false, pidiendo = false;      // el permiso para que la pantalla no se apague
    QFileSystemWatcher *ojo = nullptr;
    static KConfigGroup camino(KConfig &c, const QString &g)
    {
        const QStringList p = g.split(u'>');
        KConfigGroup r = c.group(p.first());
        for (const QString &x : p.mid(1)) r = r.group(x);
        return r;
    }
};

// Una sola ventana: si ya esta abierta, se trae al frente en la pagina pedida.
class Puerta : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.onda.Ajustes")
public:
    using QObject::QObject;
public Q_SLOTS:
    void Abre(const QString &pagina, const QString &permiso) { KWindowSystem::setCurrentXdgActivationToken(permiso); Q_EMIT pide(pagina); }
Q_SIGNALS:
    Q_SCRIPTABLE void cambio();
    void pide(const QString &pagina);
};

// Los iconos del tema para las vistas que no usan Kirigami: image://icono/NOMBRE
class Iconos : public QQuickImageProvider
{
public:
    Iconos() : QQuickImageProvider(QQuickImageProvider::Pixmap) {}
    QPixmap requestPixmap(const QString &id, QSize *t, const QSize &pedido) override
    {
        const int n = pedido.width() > 0 ? pedido.width() : 128;
        const QPixmap p = QIcon::fromTheme(id, QIcon::fromTheme(u"applications-games"_s)).pixmap(n, n);
        if (t) *t = p.size();
        return p;
    }
};

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    // El modo de juego y el reproductor son siempre oscuros, aunque el sistema este en claro
    if (QLatin1StringView(APP_ID) == "onda-gaming"_L1 || QLatin1StringView(APP_ID) == "onda-reproductor"_L1) QGuiApplication::styleHints()->setColorScheme(Qt::ColorScheme::Dark);
    app.setApplicationName(QStringLiteral(APP_ID));
    app.setApplicationDisplayName(QStringLiteral(APP_NOMBRE));
    app.setDesktopFileName(QStringLiteral(APP_ID));
    app.setWindowIcon(QIcon::fromTheme(QStringLiteral(APP_ICONO)));
    QStringList pedido = app.arguments().mid(1);
    for (QString &x : pedido) if (!x.startsWith(u'/') && x.contains(u'.') && QFileInfo(x).isFile()) x = QFileInfo(x).absoluteFilePath();    // desde la terminal: la ventana abierta esta en otra carpeta
    const QString pagina = pedido.join(u'\n');   // Compartir recibe varios archivos
    auto bus = QDBusConnection::sessionBus();
    Puerta puerta;
    const QString servicio = QStringLiteral(APP_SERVICIO);
    if (!servicio.isEmpty() && !bus.registerService(servicio)) {     // las que contestan algo (elegir, preguntar) son una por pedido
        auto m = QDBusMessage::createMethodCall(servicio, u"/org/onda/Ajustes"_s, u"org.onda.Ajustes"_s, u"Abre"_s);
        m << pagina << qEnvironmentVariable("XDG_ACTIVATION_TOKEN");
        const bool mal = bus.call(m).type() == QDBusMessage::ErrorMessage;
        // Sin permiso de activacion (la llamo la voz, una orden u otro programa) Wayland la dejaria detras
        if (!mal && qEnvironmentVariableIsEmpty("XDG_ACTIVATION_TOKEN")) QProcess::execute(u"/usr/bin/python3"_s, {u"-I"_s, u"/usr/lib/onda/ventanas.py"_s, u"frente"_s, QStringLiteral(APP_ID)});
        return mal;
    }
    if (!servicio.isEmpty()) bus.registerObject(u"/org/onda/Ajustes"_s, &puerta, QDBusConnection::ExportAllSlots | QDBusConnection::ExportScriptableSignals);
    QQuickWindow::setDefaultAlphaBuffer(true);
    auto *sis = new Sistema(&app);
    QQmlApplicationEngine e;
    e.addImageProvider(u"icono"_s, new Iconos);
    e.rootContext()->setContextProperty(u"sis"_s, sis);
    e.rootContext()->setContextProperty(u"mpris"_s, new Mpris(&app));
    e.rootContext()->setContextProperty(u"puerta"_s, &puerta);
    e.rootContext()->setContextProperty(u"paginaInicial"_s, pagina);
    e.load(QUrl(QStringLiteral("qrc:/" APP_RAIZ)));
    if (e.rootObjects().isEmpty()) return 1;
    const int r = app.exec();
    if (!servicio.isEmpty()) bus.unregisterService(servicio);      // si la abren otra vez mientras termina, nace una nueva
    sis->termina();
    return r;
}
#include "main.moc"
