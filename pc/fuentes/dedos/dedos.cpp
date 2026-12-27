// Los guiones de KWin saben de deslizar y pellizcar, pero no de dejar los dedos quietos. Esta pieza lo mira y dispara el atajo
// «Cuatro dedos quietos», que atiende el guion onda-gestos: asi se elige en Ajustes, Gestos, como los demas.
// Tambien cuenta donde esta cada ventana, para que el recuadro de las capturas se pegue a la que se señala.
#include <input.h>
#include <input_event_spy.h>
#include <plugin.h>
#include <window.h>
#include <workspace.h>
#include <KPluginFactory>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCall>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QTimer>
using namespace Qt::StringLiterals;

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
        connect(&reloj, &QTimer::timeout, this, [] {
            auto m = QDBusMessage::createMethodCall(u"org.kde.kglobalaccel"_s, u"/component/kwin"_s, u"org.kde.kglobalaccel.Component"_s, u"invokeShortcut"_s);
            m << u"Cuatro dedos quietos"_s;
            QDBusConnection::sessionBus().asyncCall(m);
        });
        if (KWin::input()) KWin::input()->installInputEventSpy(this);
        QDBusConnection::sessionBus().registerObject(u"/org/onda/Dedos"_s, this, QDBusConnection::ExportScriptableSlots);
    }
    void holdGestureBegin(int dedos, std::chrono::microseconds) override { if (dedos == 4) reloj.start(); }
    void holdGestureEnd(std::chrono::microseconds) override { reloj.stop(); }
    void holdGestureCancelled(std::chrono::microseconds) override { reloj.stop(); }    // empezaron a deslizar o a pellizcar
public Q_SLOTS:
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
