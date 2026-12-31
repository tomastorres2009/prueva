// Graba la pantalla o una parte, con el sonido de la PC y el microfono. No tiene ventana: se ve y se maneja desde la isla.
//   onda-graba [--zona x,y,ancho,alto] [--sonido] [--micro]
//   org.onda.Graba /org/onda/Graba org.onda.Graba: Para() Pausa() Estado(), y la señal Cambio(json)
// Va en su propio proceso: si la isla se reinicia, la grabacion sigue. Pausar corta en pedazos, que al final se pegan sin volver a codificar.
#include <PipeWireRecord>
#include <QDateTime>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDir>
#include <QElapsedTimer>
#include <QGuiApplication>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPointer>
#include <QProcess>
#include <QScreen>
#include <QSocketNotifier>
#include <QStandardPaths>
#include <QStorageInfo>
#include <QTimer>
#include <QtWaylandClient/QWaylandClientExtension>
#include <csignal>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <unistd.h>
#include "qwayland-zkde-screencast-unstable-v1.h"
using namespace Qt::StringLiterals;

class Pantallas : public QWaylandClientExtensionTemplate<Pantallas>, public QtWayland::zkde_screencast_unstable_v1
{
    Q_OBJECT
public:
    Pantallas() : QWaylandClientExtensionTemplate<Pantallas>(4) { initialize(); }
    ~Pantallas() override { if (isActive()) destroy(); }
};

class Flujo : public QObject, public QtWayland::zkde_screencast_stream_unstable_v1
{
    Q_OBJECT
public:
    Flujo(struct ::zkde_screencast_stream_unstable_v1 *o, QObject *p) : QObject(p), QtWayland::zkde_screencast_stream_unstable_v1(o) {}
    ~Flujo() override { close(); }
Q_SIGNALS:
    void sale(uint nodo);
    void corto(const QString &porque);
protected:
    void zkde_screencast_stream_unstable_v1_created(uint32_t nodo) override { Q_EMIT sale(nodo); }
    void zkde_screencast_stream_unstable_v1_failed(const QString &e) override { Q_EMIT corto(e); }
    void zkde_screencast_stream_unstable_v1_closed() override { Q_EMIT corto(u"KWin cerró la imagen"_s); }
};

class Graba : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.onda.Graba")
public:
    Graba(const QRect &z, bool sonido, bool micro) : zona(z), sonido(sonido), micro(micro)
    {
        lugar = QStandardPaths::writableLocation(QStandardPaths::GenericCacheLocation) + u"/onda/graba"_s;
        QDir(lugar).removeRecursively(); QDir().mkpath(lugar);
        tic.setInterval(1000); connect(&tic, &QTimer::timeout, this, &Graba::vigila);
        // Con tantas pausas como quieran: cada pedazo pide la imagen de nuevo
        connect(&pantallas, &QWaylandClientExtension::activeChanged, this, [this] { if (pantallas.isActive() && fase == "empieza"_L1) pedazo(); });
        if (pantallas.isActive() || qEnvironmentVariableIsSet("ONDA_GRABA_NODO")) QTimer::singleShot(0, this, [this] { if (fase == "empieza"_L1) pedazo(); });
        QTimer::singleShot(9000, this, [this] { if (fase == "empieza"_L1) mal(u"No pude empezar a grabar"_s); });
    }
public Q_SLOTS:
    Q_SCRIPTABLE QString Estado() const { return QString::fromUtf8(QJsonDocument(QJsonObject{{u"fase"_s, fase}, {u"seg"_s, seg()}, {u"micro"_s, micro}}).toJson(QJsonDocument::Compact)); }
    Q_SCRIPTABLE void Pausa()
    {
        if (fase == "graba"_L1) { sigue = false; corta(); pon(u"pausa"_s); }
        else if (fase == "pausa"_L1 && !graba) { pon(u"empieza"_s); pedazo(); }
    }
    Q_SCRIPTABLE void Para()
    {
        if (fase == "arma"_L1) return;
        if (fase == "empieza"_L1 && pedazos.isEmpty() && !graba) { QCoreApplication::exit(0); return; }
        termina = true; const bool espera = graba != nullptr; pon(u"arma"_s);
        if (espera) corta(); else arma();
    }
Q_SIGNALS:
    Q_SCRIPTABLE void Cambio(const QString &json);
private:
    struct Pedazo { QString video, sonido, micro; };
    int seg() const { return juntos + (va.isValid() ? int(va.elapsed() / 1000) : 0); }
    void pon(const QString &f) { fase = f; Q_EMIT Cambio(Estado()); }
    void mal(const QString &t)
    {
        Q_EMIT Cambio(QString::fromUtf8(QJsonDocument(QJsonObject{{u"fase"_s, u"mal"_s}, {u"texto"_s, t}}).toJson(QJsonDocument::Compact)));
        calla(); QTimer::singleShot(300, qApp, [] { QCoreApplication::exit(1); });
    }
    void pedazo()
    {
        const int n = int(pedazos.size()); qreal e = qGuiApp->devicePixelRatio();
        auto cual = QDBusMessage::createMethodCall(u"org.kde.KWin"_s, u"/org/onda/Dedos"_s, u"org.onda.Dedos"_s, u"Escala"_s); cual << zona.x() + zona.width() / 2 << zona.y() + zona.height() / 2;
        if (const auto r = QDBusConnection::sessionBus().call(cual, QDBus::Block, 800); r.type() == QDBusMessage::ReplyMessage && r.arguments().value(0).toDouble() >= 0.5) e = r.arguments().at(0).toDouble();
        e = wl_fixed_to_double(wl_fixed_from_double(e));   // Wayland la manda en 1/256: 1,05 llega como 1,0508, y KWin redondea con esa
        // H.264 solo sabe de medidas pares
        QRect z = zona; while (qRound(z.width() * e) % 2) z.setWidth(z.width() - 1); while (qRound(z.height() * e) % 2) z.setHeight(z.height() - 1);
        // Para las pruebas sin grafica: un video que ya esta corriendo en PipeWire
        if (const uint nodo = qEnvironmentVariableIntValue("ONDA_GRABA_NODO")) { QTimer::singleShot(0, this, [this, n, nodo] { empieza(n, nodo); }); return; }
        flujo = new Flujo(pantallas.stream_region(z.x(), z.y(), uint32_t(z.width()), uint32_t(z.height()), wl_fixed_from_double(e), QtWayland::zkde_screencast_unstable_v1::pointer_embedded), this);
        connect(flujo, &Flujo::corto, this, [this](const QString &t) { qWarning() << "KWin:" << t; if (fase == "empieza"_L1) mal(u"KWin no dejó grabar la pantalla"_s); else if (fase == "graba"_L1) Para(); });
        connect(flujo, &Flujo::sale, this, [this, n](uint nodo) { empieza(n, nodo); });
    }
    void empieza(int n, uint nodo)
    {
        graba = new PipeWireRecord(this);
        graba->setEncoder(PipeWireBaseEncodedStream::H264Main); graba->setMaxFramerate(60); graba->setQuality(80);
        if (graba->extension() != "mp4"_L1) qWarning() << "sin H.264; queda en" << graba->extension();
        ext = graba->extension(); actual = {lugar + u"/v%1."_s.arg(n) + ext, {}, {}};
        graba->setOutput(actual.video); graba->setNodeId(nodo);
        connect(graba, &PipeWireBaseEncodedStream::errorFound, this, [this](const QString &t) {
            qWarning() << "PipeWire:" << t;
            if (fase == "arma"_L1) return;
            // A veces PipeWire y KWin no se ponen de acuerdo a la primera: se pide de nuevo antes de rendirse
            if ((!va.isValid() || va.elapsed() < 1500) && intentos++ < 4) { va.invalidate(); tic.stop(); sigue = false; calla(); graba->disconnect(this); graba->deleteLater(); graba = nullptr; if (flujo) { flujo->disconnect(this); flujo->deleteLater(); flujo = nullptr; } pon(u"empieza"_s); QTimer::singleShot(450, this, [this] { if (fase == "empieza"_L1 && !graba) pedazo(); }); return; }
            if (pedazos.isEmpty() && seg() < 1) mal(u"No pude empezar a grabar"_s); else Para();
        });
        connect(graba, &PipeWireBaseEncodedStream::stateChanged, this, [this, n] {
            const auto s = graba->state();
            if (s == PipeWireBaseEncodedStream::Recording && fase == "empieza"_L1) {
                if (sonido) actual.sonido = oye(n, false);
                if (micro) actual.micro = oye(n, true);
                sigue = true; va.start(); tic.start(); pon(u"graba"_s);
                if (termina) Para();
            } else if (s == PipeWireBaseEncodedStream::Idle && !sigue) acabado();
        });
        graba->start();
    }
    // El sonido lo toma PipeWire directo: lo que suena por los parlantes, y aparte el microfono
    QString oye(int n, bool mic)
    {
        const QString f = lugar + (mic ? u"/m%1.wav"_s : u"/s%1.wav"_s).arg(n); auto *p = new QProcess(this);
        QStringList a{u"--rate"_s, u"48000"_s, u"--channels"_s, mic ? u"1"_s : u"2"_s, u"--format"_s, u"s16"_s};
        if (!mic) a << u"-P"_s << u"{ stream.capture.sink=true }"_s;
        p->setChildProcessModifier([] { ::prctl(PR_SET_PDEATHSIG, SIGINT); });    // si esto se cae, no queda nadie oyendo
        p->setProcessChannelMode(QProcess::ForwardedErrorChannel); p->start(u"pw-record"_s, a << f); oyen << p; return f;
    }
    void calla() { for (auto *p : std::as_const(oyen)) { if (p->state() != QProcess::NotRunning) { ::kill(pid_t(p->processId()), SIGINT); p->waitForFinished(1500); } p->deleteLater(); } oyen.clear(); }
    void corta()
    {
        juntos = seg(); va.invalidate(); tic.stop(); sigue = false; calla();
        if (graba) { graba->stop(); QTimer::singleShot(20000, graba, [this] { acabado(); }); }
    }
    void acabado()
    {
        if (!graba) return;
        graba->disconnect(this); graba->deleteLater(); graba = nullptr;
        if (flujo) { flujo->disconnect(this); flujo->deleteLater(); flujo = nullptr; }
        if (QFileInfo(actual.video).size() > 0) pedazos << actual;
        if (termina) arma();
    }
    void arma()
    {
        calla();
        if (pedazos.isEmpty()) { mal(u"La grabación quedó vacía"_s); return; }
        const QString d = QStandardPaths::writableLocation(QStandardPaths::MoviesLocation) + u"/Capturas"_s; QDir().mkpath(d);
        final_ = d + u"/Pantalla "_s + QDateTime::currentDateTime().toString(u"yyyy-MM-dd HH.mm.ss"_s) + u'.' + ext;
        const QString codec = ext == "mp4"_L1 ? u"aac"_s : u"libopus"_s; QStringList lista;
        for (int i = 0; i < pedazos.size(); ++i) {
            const Pedazo &p = pedazos[i]; QStringList a{u"-y"_s, u"-loglevel"_s, u"error"_s, u"-i"_s, p.video}, pistas;
            for (const QString &s : {p.sonido, p.micro}) if (!s.isEmpty() && QFileInfo(s).size() > 1000) { a << u"-i"_s << s; pistas << s; }
            const QString r = lugar + u"/p%1."_s.arg(i) + ext;
            if (pistas.size() == 2) a << u"-filter_complex"_s << u"[1:a][2:a]amix=inputs=2:duration=longest:normalize=0[a]"_s << u"-map"_s << u"0:v"_s << u"-map"_s << u"[a]"_s;
            else if (pistas.size() == 1) a << u"-map"_s << u"0:v"_s << u"-map"_s << u"1:a"_s;
            a << u"-c:v"_s << u"copy"_s; if (!pistas.isEmpty()) a << u"-c:a"_s << codec << u"-b:a"_s << u"160k"_s << u"-ac"_s << u"2"_s;
            pasos << (a << r); lista << u"file '"_s + r + u"'"_s;
        }
        QStringList f{u"-y"_s, u"-loglevel"_s, u"error"_s};
        if (pedazos.size() == 1) f << u"-i"_s << lugar + u"/p0."_s + ext;
        else { QFile l(lugar + u"/lista.txt"_s); if (l.open(QIODevice::WriteOnly)) l.write(lista.join(u'\n').toUtf8()); f << u"-f"_s << u"concat"_s << u"-safe"_s << u"0"_s << u"-i"_s << l.fileName(); }
        f << u"-c"_s << u"copy"_s; if (ext == "mp4"_L1) f << u"-movflags"_s << u"+faststart"_s;
        pasos << (f << final_);
        mini = QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation) + u"/onda-graba.jpg"_s;
        pasos << QStringList{u"-y"_s, u"-loglevel"_s, u"error"_s, u"-i"_s, final_, u"-frames:v"_s, u"1"_s, u"-vf"_s, u"scale=320:-2"_s, mini};
        paso();
    }
    void paso()
    {
        if (pasos.isEmpty()) {
            Q_EMIT Cambio(QString::fromUtf8(QJsonDocument(QJsonObject{{u"fase"_s, u"listo"_s}, {u"ruta"_s, final_}, {u"mini"_s, QFile::exists(mini) ? mini : QString()}, {u"seg"_s, juntos}}).toJson(QJsonDocument::Compact)));
            QDir(lugar).removeRecursively(); QTimer::singleShot(300, qApp, [] { QCoreApplication::exit(0); }); return;
        }
        const bool ultimo = pasos.size() == 1; auto *p = new QProcess(this); p->setProcessChannelMode(QProcess::ForwardedChannels);
        connect(p, &QProcess::finished, this, [this, p, ultimo](int c) { p->deleteLater(); if (c && !ultimo) rescata(); else paso(); });
        connect(p, &QProcess::errorOccurred, this, [this, p](QProcess::ProcessError e) { if (e == QProcess::FailedToStart) { p->deleteLater(); rescata(); } });
        p->start(u"ffmpeg"_s, pasos.takeFirst());
    }
    // Si no se pudieron pegar, el video no se pierde: quedan los pedazos tal cual
    void rescata()
    {
        pasos.clear(); QString r;
        for (int i = 0; i < pedazos.size(); ++i) { const QString a = i ? QString(final_).replace(u'.' + ext, u" (%1)."_s.arg(i + 1) + ext) : final_; QFile::remove(a); if (QFile::rename(pedazos[i].video, a) || QFile::copy(pedazos[i].video, a)) r = r.isEmpty() ? a : r; }
        if (r.isEmpty()) { mal(u"No pude guardar el video. ¿Queda espacio?"_s); return; }
        final_ = r; paso();
    }
    void vigila()
    {
        if (QStorageInfo(lugar).bytesAvailable() < 700'000'000LL) { qWarning() << "queda poco disco: se corta"; Para(); }
    }
    Pantallas pantallas;
    QPointer<Flujo> flujo;
    PipeWireRecord *graba = nullptr;
    QRect zona;
    bool sonido, micro, sigue = false, termina = false;
    QString fase = u"empieza"_s, lugar, ext = u"mp4"_s, final_, mini;
    Pedazo actual;
    QList<Pedazo> pedazos;
    QList<QProcess *> oyen;
    QList<QStringList> pasos;
    QElapsedTimer va;
    QTimer tic;
    int juntos = 0, intentos = 0;
};

static int tubo[2];
int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    app.setApplicationName(u"onda-graba"_s); app.setDesktopFileName(u"onda-graba"_s); app.setQuitOnLastWindowClosed(false);
    if (!QDBusConnection::sessionBus().registerService(u"org.onda.Graba"_s)) { qWarning("Ya hay una grabación en marcha"); return 2; }
    const QStringList a = app.arguments(); QRect z = QGuiApplication::primaryScreen()->geometry();
    if (const auto i = a.indexOf(u"--zona"_s); i > 0 && i + 1 < a.size()) {
        const QStringList p = a[i + 1].split(u','); bool si = p.size() == 4; int n[4] = {}; for (int k = 0; si && k < 4; ++k) n[k] = p[k].toInt(&si);
        if (!si || n[2] < 32 || n[3] < 32) { qWarning("La zona va así: x,y,ancho,alto, de 32 para arriba"); return 2; }
        z = QRect(n[0], n[1], n[2], n[3]);
    }
    Graba g(z, a.contains(u"--sonido"_s), a.contains(u"--micro"_s));
    QDBusConnection::sessionBus().registerObject(u"/org/onda/Graba"_s, &g, QDBusConnection::ExportScriptableSlots | QDBusConnection::ExportScriptableSignals);
    // Al cerrar la sesion tambien se guarda lo que habia
    if (!socketpair(AF_UNIX, SOCK_STREAM, 0, tubo)) {
        auto *n = new QSocketNotifier(tubo[1], QSocketNotifier::Read, &app);
        QObject::connect(n, &QSocketNotifier::activated, &g, [&g] { char c; if (::read(tubo[1], &c, 1) > 0) g.Para(); });
        for (int s : {SIGINT, SIGTERM}) std::signal(s, [](int) { const char c = 1; if (::write(tubo[0], &c, 1) < 0) _exit(1); });
    }
    return app.exec();
}
#include "main.moc"
