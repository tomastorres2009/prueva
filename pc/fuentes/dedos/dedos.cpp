// Los guiones de KWin saben de deslizar y pellizcar, pero no de dejar los dedos quietos. Esta pieza lo mira y dispara el atajo
// «Cuatro dedos quietos», que atiende el guion onda-gestos: asi se elige en Ajustes, Gestos, como los demas.
// Los deslizamientos de cuatro dedos tambien pasan por aqui: KWin les tenia puesta su vista de escritorios y se abrian las dos cosas.
// Y Alt + 64 en el teclado numerico escribe una @, como en Windows.
// Y mantiene la pantalla de Android pegada dentro del telefono que dibuja onda-celular (Android no deja que nadie le ponga marco).
// Y escribe lo que se le dicta a Esparki en la casilla donde esta el cursor, igual que un teclado de celular: por aqui no hay que buscarla.
// Tambien cuenta donde esta cada ventana, para que el recuadro de las capturas se pegue a la que se señala.
#include <core/output.h>
#include <input.h>
#include <input_event.h>
#include <input_event_spy.h>
#include <keyboard_input.h>
#include <plugin.h>
#include <wayland/seat.h>
#include <wayland/textinput_v1.h>
#include <wayland/textinput_v2.h>
#include <wayland/textinput_v3.h>
#include <wayland_server.h>
#include <window.h>
#include <workspace.h>
#include <xkb.h>
#include <xkbcommon/xkbcommon.h>
#include <KPluginFactory>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCall>
#include <QHash>
#include <QPointer>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QProcess>
#include <QSet>
#include <QTimer>
#include <algorithm>
#include <cmath>
#include <memory>
using namespace Qt::StringLiterals;

static void atajo(const QString &nombre)
{
    auto m = QDBusMessage::createMethodCall(u"org.kde.kglobalaccel"_s, u"/component/kwin"_s, u"org.kde.kglobalaccel.Component"_s, u"invokeShortcut"_s);
    m << nombre;
    QDBusConnection::sessionBus().asyncCall(m);
}

// Un teclado de mentira, por donde salen los signos. A las apps les llega como si los hubieran tecleado, tambien a las de X11.
class Tecladito : public KWin::InputDevice
{
    Q_OBJECT
public:
    QString name() const override { return u"Signos de Onda"_s; }
    bool isEnabled() const override { return true; }
    void setEnabled(bool) override { }
    bool isKeyboard() const override { return true; }
    bool isPointer() const override { return false; }
    bool isTouchpad() const override { return false; }
    bool isTouch() const override { return false; }
    bool isTabletTool() const override { return false; }
    bool isTabletPad() const override { return false; }
    bool isTabletModeSwitch() const override { return false; }
    bool isLidSwitch() const override { return false; }
    void toca(quint32 k, bool baja)
    {
        const auto t = std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now().time_since_epoch());
        Q_EMIT keyChanged(k, baja ? KWin::KeyboardKeyState::Pressed : KWin::KeyboardKeyState::Released, t, this);
    }
};

class Filtro : public QObject, public KWin::InputEventFilter
{
    Q_OBJECT
public:
    // Despues de la pantalla de bloqueo, que manda, y antes de los atajos
    Filtro() : KWin::InputEventFilter(KWin::InputFilterOrder::ScreenEdge) { KWin::input()->addInputDevice(&mio); KWin::input()->installInputEventFilter(this); }
    ~Filtro() override { if (KWin::input()) { KWin::input()->uninstallInputEventFilter(this); KWin::input()->removeInputDevice(&mio); } }

    bool swipeGestureBegin(int dedos, std::chrono::microseconds) override { cuatro = dedos == 4; hecho = false; va = {}; return cuatro; }
    bool swipeGestureUpdate(const QPointF &d, std::chrono::microseconds) override
    {
        if (!cuatro) return false;
        va += d;
        if (!hecho && std::abs(va.y()) > 70 && std::abs(va.y()) > std::abs(va.x()) * 1.4) { hecho = true; atajo(va.y() > 0 ? u"Cuatro dedos abajo"_s : u"Cuatro dedos arriba"_s); }
        return true;
    }
    bool swipeGestureEnd(std::chrono::microseconds) override { return std::exchange(cuatro, false); }
    bool swipeGestureCancelled(std::chrono::microseconds) override { return std::exchange(cuatro, false); }

    // Alt izquierdo solo, y numeros del teclado numerico. Un cero delante cambia de tabla, como en Windows.
    bool keyboardKey(KWin::KeyboardKeyEvent *e) override
    {
        constexpr quint32 ALT = 56;
        if (propio) return false;
        const bool baja = e->state != KWin::KeyboardKeyState::Released; const quint32 k = e->nativeScanCode;
        if (k == ALT) {
            if (baja) { if (e->state == KWin::KeyboardKeyState::Pressed) { alt = true; numero.clear(); } return false; }
            alt = false;
            if (numero.isEmpty()) return false;
            const QString n = std::exchange(numero, {});
            // Una tecla en medio, para que la app no crea que se toco Alt solo y abra su menu
            propio = true; mio.toca(29, true); mio.toca(29, false); propio = false;
            QTimer::singleShot(0, this, [this, n] { pon(signo(n)); });
            return false;
        }
        static const QHash<quint32, QChar> N{{82, u'0'}, {79, u'1'}, {80, u'2'}, {81, u'3'}, {75, u'4'}, {76, u'5'}, {77, u'6'}, {71, u'7'}, {72, u'8'}, {73, u'9'}};
        if (!baja) return tragadas.remove(k);
        if (!alt || !N.contains(k) || (e->modifiers & (Qt::ControlModifier | Qt::MetaModifier | Qt::ShiftModifier))) return false;
        if (e->state == KWin::KeyboardKeyState::Pressed && numero.size() < 6) numero += N.value(k);
        tragadas.insert(k);
        return true;
    }
    // «bien», «clave» (es una contraseña: eso lo escribe la persona), «pega» (la app no recibe texto asi) o «nada».
    // Sin «firme» el texto queda subrayado y se reemplaza con el siguiente: se ve mientras se habla.
    // El renglon nuevo va con Mayús + Entrar: en los chats, Entrar solo manda el mensaje.
    QString escribe(const QString &todo, bool firme)
    {
        if (!firme || !todo.contains(u'\n')) return trozo(todo, firme);
        QString r = u"bien"_s; const auto partes = todo.split(u'\n');
        for (int i = 0; i < partes.size(); ++i) {
            if (i) { propio = true; mio.toca(42, true); mio.toca(28, true); mio.toca(28, false); mio.toca(42, false); propio = false; }
            if (i == 0 || !partes[i].isEmpty()) r = trozo(partes[i], true);
            if (r != u"bien"_s) return r;
        }
        return r;
    }
    QString trozo(QString t, bool firme)
    {
        t.removeIf([](QChar c) { return c.category() == QChar::Other_Control && c != u'\n' && c != u'\t'; });
        if (const QString no = prohibido(); !no.isEmpty()) return no;
        auto *s = KWin::waylandServer()->seat(); const auto fin = quint32(t.toUtf8().size());
        const auto secreta = [](auto *c) { return c->contentPurpose() == KWin::TextInputContentPurpose::Password || c->contentPurpose() == KWin::TextInputContentPurpose::Pin || (c->contentHints() & KWin::TextInputContentHint::HiddenText); };
        if (auto *c = s->textInputV3(); c && c->isEnabled()) {
            if (secreta(c)) return u"clave"_s;
            if (firme) { c->sendPreEditString(QString(), 0, 0); c->commitString(t); } else c->sendPreEditString(t, fin, fin);
            c->done(); return u"bien"_s;
        }
        const auto viejo = [&](auto *c) {
            if (!c || !c->isEnabled()) return QString();
            if (secreta(c)) return u"clave"_s;
            if (firme) { c->preEdit(QString(), QString()); c->commitString(t); } else { c->setPreEditCursor(qint32(fin)); c->preEdit(t, t); }
            return u"bien"_s;
        };
        if (const QString r = viejo(s->textInputV2()); !r.isEmpty()) return r;
        if (const QString r = viejo(s->textInputV1()); !r.isEmpty()) return r;
        return u"pega"_s;
    }
    QString borra(int n)
    {
        if (const QString no = prohibido(); !no.isEmpty()) return no;
        propio = true;
        for (n = std::clamp(n, 0, 2000); n > 0; --n) { mio.toca(14, true); mio.toca(14, false); }
        propio = false; return u"bien"_s;
    }
    // Lo copiado, en las apps que no reciben texto de otra forma
    QString pega()
    {
        if (const QString no = prohibido(); !no.isEmpty()) return no;
        const QString c = KWin::workspace()->activeWindow()->resourceClass();
        const bool negra = c.contains(u"term"_s, Qt::CaseInsensitive) || c.contains(u"konsole"_s) || c == u"kitty"_s || c == u"Alacritty"_s;
        propio = true; mio.toca(29, true); if (negra) mio.toca(42, true);
        mio.toca(47, true); mio.toca(47, false);
        if (negra) mio.toca(42, false);
        mio.toca(29, false); propio = false;
        return u"bien"_s;
    }
private:
    static QString prohibido()
    {
        auto *v = KWin::workspace() ? KWin::workspace()->activeWindow() : nullptr;
        if (KWin::waylandServer()->isScreenLocked()) return u"clave"_s;
        if (!v) return u"nada"_s;
        return v->resourceClass().contains(u"polkit"_s, Qt::CaseInsensitive) || v->resourceClass().contains(u"pinentry"_s, Qt::CaseInsensitive) ? u"clave"_s : QString();
    }
    static QChar signo(const QString &n)
    {
        // 850: la de las teclas Alt en español. Del 1 al 31 son los dibujitos de siempre.
        static const QString OEM = u"ÇüéâäàåçêëèïîìÄÅÉæÆôöòûùÿÖÜø£Ø×ƒáíóúñÑªº¿®¬½¼¡«»░▒▓│┤ÁÂÀ©╣║╗╝¢¥┐└┴┬├─┼ãÃ╚╔╩╦╠═╬¤ðÐÊËÈıÍÎÏ┘┌█▄¦Ì▀ÓßÔÒõÕµþÞÚÛÙýÝ¯´\u00ad±‗¾¶§÷¸°¨·¹³²■\u00a0"_s;
        static const QString BAJO = u"☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼"_s;
        static const QString WIN = u"€\u0081‚ƒ„…†‡ˆ‰Š‹Œ\u008dŽ\u008f\u0090‘’“”•–—˜™š›œ\u009džŸ"_s;
        const bool cero = n.startsWith(u'0'); int v = n.toInt();
        if (cero && v > 255) return QChar(char16_t(v));
        v %= 256;
        if (v >= 32 && v < 127) return QChar(char16_t(v));
        if (cero) return v < 32 ? QChar() : v >= 128 && v < 160 ? WIN.at(v - 128) : QChar(char16_t(v));
        return v == 0 ? QChar() : v == 127 ? QChar(u'⌂') : v < 32 ? BAJO.at(v - 1) : OEM.at(v - 128);
    }
    void pon(QChar c)
    {
        if (c.isNull()) return;
        // Si esta en tu teclado, se teclea: asi sirve en todas partes
        if (auto *x = KWin::input()->keyboard()->xkb()) {
            const auto t = x->keycodeFromKeysym(xkb_utf32_to_keysym(c.unicode()));
            if (t && t->second >= 0 && t->second < 4) {
                propio = true;
                if (t->second & 1) mio.toca(42, true);
                if (t->second & 2) mio.toca(100, true);
                mio.toca(quint32(t->first), true); mio.toca(quint32(t->first), false);
                if (t->second & 2) mio.toca(100, false);
                if (t->second & 1) mio.toca(42, false);
                propio = false; return;
            }
        }
        auto *s = KWin::waylandServer()->seat();
        if (auto *t = s->textInputV3(); t && t->isEnabled()) { t->commitString(c); t->done(); return; }
        QProcess::startDetached(u"/usr/bin/wl-copy"_s, {u"--"_s, QString(c)});
        auto m = QDBusMessage::createMethodCall(u"org.onda.Isla"_s, u"/org/onda/Isla"_s, u"org.onda.Isla"_s, u"Alerta"_s);
        m << QString::fromUtf8(QJsonDocument(QJsonObject{{u"tipo"_s, u"bien"_s}, {u"titulo"_s, u"Copié %1"_s.arg(c)}, {u"texto"_s, u"Aquí no se puede escribir directo: pégalo con Ctrl + V"_s}}).toJson(QJsonDocument::Compact));
        QDBusConnection::sessionBus().asyncCall(m);
    }
    Tecladito mio; QSet<quint32> tragadas; QString numero; QPointF va; bool alt = false, propio = false, cuatro = false, hecho = false;
};

// Dos ventanas que se portan como una: el cuerpo del telefono (onda-celular) y la pantalla de Android, que va en su hueco.
class Telefono : public QObject
{
    Q_OBJECT
public:
    Telefono()
    {
        auto *e = KWin::workspace();
        connect(e, &KWin::Workspace::windowAdded, this, &Telefono::llega);
        tarde.setSingleShot(true); tarde.setInterval(90); connect(&tarde, &QTimer::timeout, this, [this] { encaja(true); });
        for (auto *w : e->windows()) llega(w);
    }
    void hueco(const QRectF &r) { dentro = r; encaja(true); }
    // La tecla va directo a Android: por el teclado, un atajo de la PC se quedaria con «Inicio»
    void tecla(quint32 k)
    {
        if (!android) return;
        KWin::workspace()->activateWindow(android);
        auto *s = KWin::waylandServer() ? KWin::waylandServer()->seat() : nullptr;
        if (s) { s->notifyKeyboardKey(k, KWin::KeyboardKeyState::Pressed); QTimer::singleShot(40, s, [s, k] { s->notifyKeyboardKey(k, KWin::KeyboardKeyState::Released); }); }
    }
    void entera() { if (android) { android->setFullScreen(!android->isFullScreen()); KWin::workspace()->activateWindow(android); } }
    bool hay() const { return android; }
private:
    static bool deAndroid(const KWin::Window *w) { const QString n = w->resourceClass(); return n.compare(u"waydroid"_s, Qt::CaseInsensitive) == 0 || n.startsWith(u"waydroid."_s, Qt::CaseInsensitive); }
    void llega(KWin::Window *w)
    {
        if (w->resourceClass() == u"onda-celular"_s && w->isNormalWindow()) {
            cuerpo = w; w->setSkipTaskbar(true); w->setSkipPager(true); w->setSkipSwitcher(true);
            connect(w, &KWin::Window::frameGeometryChanged, this, [this](const QRectF &antes) { if (cuerpo) encaja(antes.size() == cuerpo->frameGeometry().size()); });
            connect(w, &KWin::Window::interactiveMoveResizeFinished, this, [this] { encaja(true); });
            connect(w, &KWin::Window::activeChanged, this, [this] { if (cuerpo && cuerpo->isActive() && android) KWin::workspace()->activateWindow(android); });
            connect(w, &KWin::Window::minimizedChanged, this, [this] { if (android && cuerpo) android->setMinimized(cuerpo->isMinimized()); });
            connect(w, &KWin::Window::closed, this, [this] { if (android) android->closeWindow(); });
            for (auto *o : KWin::workspace()->windows()) if (deAndroid(o)) toma(o);
        } else if (cuerpo && deAndroid(w)) toma(w);
    }
    void toma(KWin::Window *w)
    {
        if (android == w) return;
        if (android) disconnect(android, nullptr, this, nullptr);
        android = w; w->setNoBorder(true);
        connect(w, &KWin::Window::frameGeometryChanged, this, [this] { if (!mio) tarde.start(); });      // Android intenta agrandarse solo al empezar
        connect(w, &KWin::Window::activeChanged, this, [this] { if (android && android->isActive() && cuerpo) apila(); });
        connect(w, &KWin::Window::minimizedChanged, this, [this] { if (android && cuerpo) cuerpo->setMinimized(android->isMinimized()); });
        connect(w, &KWin::Window::closed, this, [this, w] { if (android == w) { android = nullptr; Q_EMIT cambio(false); } });
        encaja(true); apila(); KWin::workspace()->activateWindow(w); Q_EMIT cambio(true);
    }
    void apila() { KWin::workspace()->raiseWindow(cuerpo); KWin::workspace()->raiseWindow(android); }
    void encaja(bool todo)
    {
        if (!android || !cuerpo || dentro.isEmpty() || mio) return;
        // Entera (pantalla completa) no necesita telefono
        if (android->isFullScreen()) return;
        const QRectF r = dentro.translated(cuerpo->frameGeometry().topLeft());
        mio = true;
        if (android->maximizeMode() != KWin::MaximizeRestore) android->setMaximize(false, false, r);
        // Mover es gratis; cambiar de tamaño le cuesta a Android, asi que se hace al ratito y no en cada punto
        if (todo && !cuerpo->isInteractiveResize()) { if (android->moveResizeGeometry() != r) android->moveResize(r); } else { android->move(r.topLeft()); tarde.start(); }
        mio = false;
    }
Q_SIGNALS:
    void cambio(bool hay);
private:
    QPointer<KWin::Window> cuerpo, android; QRectF dentro; QTimer tarde; bool mio = false;
};

class Dedos : public KWin::Plugin, public KWin::InputEventSpy
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.onda.Dedos")
public:
    Dedos()
    {
        reloj.setSingleShot(true);
        // libinput ya espera un instante antes de avisar que estan quietos: con esto se llega a medio segundo, como en el celular
        reloj.setInterval(330);
        connect(&reloj, &QTimer::timeout, this, [] { atajo(u"Cuatro dedos quietos"_s); });
        if (KWin::input()) { KWin::input()->installInputEventSpy(this); if (KWin::waylandServer()) filtro = std::make_unique<Filtro>(); }
        if (KWin::workspace()) { tel = std::make_unique<Telefono>(); connect(tel.get(), &Telefono::cambio, this, &Dedos::Celular); }
        QDBusConnection::sessionBus().registerObject(u"/org/onda/Dedos"_s, this, QDBusConnection::ExportScriptableSlots | QDBusConnection::ExportScriptableSignals);
    }
    void holdGestureBegin(int dedos, std::chrono::microseconds) override { if (dedos == 4) reloj.start(); }
    void holdGestureEnd(std::chrono::microseconds) override { reloj.stop(); }
    void holdGestureCancelled(std::chrono::microseconds) override { reloj.stop(); }    // empezaron a deslizar o a pellizcar
Q_SIGNALS:
    Q_SCRIPTABLE void Celular(bool encendido);
public Q_SLOTS:
    // onda-celular dice donde esta el hueco de su pantalla, y devuelve si Android ya esta ahi
    Q_SCRIPTABLE bool CelularHueco(const QString &d) { const auto l = d.split(u','); if (!tel || l.size() != 4) return false; tel->hueco(QRectF(l[0].toDouble(), l[1].toDouble(), l[2].toDouble(), l[3].toDouble())); return tel->hay(); }
    Q_SCRIPTABLE void CelularEntera() { if (tel) tel->entera(); }
    Q_SCRIPTABLE void CelularTecla(int k) { if (tel && (k == 158 || k == 172)) tel->tecla(quint32(k)); }
    Q_SCRIPTABLE QString Escribe(const QString &t, bool firme) { return filtro ? filtro->escribe(t.left(4000), firme) : u"nada"_s; }
    Q_SCRIPTABLE QString Borra(int n) { return filtro ? filtro->borra(n) : u"nada"_s; }
    Q_SCRIPTABLE QString Pega() { return filtro ? filtro->pega() : u"nada"_s; }
    // La escala de verdad de la pantalla que tiene ese punto: con 105 %, Qt solo sabe decir 2
    Q_SCRIPTABLE double Escala(int x, int y) const { auto *e = KWin::workspace(); auto *o = e ? e->outputAt(QPointF(x, y)) : nullptr; return o ? o->scale() : 0; }
    // De la de adelante a la de atras: [{x, y, w, h, t}]
    Q_SCRIPTABLE QString Ventanas() const
    {
        QJsonArray l;
        if (auto *e = KWin::workspace()) {
            const auto v = e->stackingOrder();
            for (auto i = v.crbegin(); i != v.crend(); ++i) {
                const KWin::Window *w = *i;
                if (w->isDeleted() || w->isMinimized() || !w->isShown() || !w->isOnCurrentDesktop() || !(w->isNormalWindow() || w->isDialog() || w->isDock())) continue;
                if (w->resourceClass().startsWith("onda-isla"_L1)) continue;
                const QRectF g = w->frameGeometry();
                if (g.width() < 40 || g.height() < 30) continue;
                l.append(QJsonObject{{u"x"_s, g.x()}, {u"y"_s, g.y()}, {u"w"_s, g.width()}, {u"h"_s, g.height()}, {u"t"_s, w->caption().left(120)}});
            }
        }
        return QString::fromUtf8(QJsonDocument(l).toJson(QJsonDocument::Compact));
    }
private:
    QTimer reloj;
    std::unique_ptr<Filtro> filtro;
    std::unique_ptr<Telefono> tel;
};

class FabricaDedos : public KWin::PluginFactory
{
    Q_OBJECT
    Q_INTERFACES(KWin::PluginFactory)
    Q_PLUGIN_METADATA(IID PluginFactory_iid FILE "dedos.json")
public:
    std::unique_ptr<KWin::Plugin> create() const override { return std::make_unique<Dedos>(); }
};
#include "dedos.moc"
