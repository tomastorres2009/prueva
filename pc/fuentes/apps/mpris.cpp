#include "mpris.h"
#include <QUrl>

using namespace Qt::StringLiterals;

QVariantMap MprisToca::meta() const
{
    const auto &d = m->d;
    if (!d.contains(u"ruta"_s)) return {};
    const QUrl u = QUrl::fromLocalFile(d.value(u"ruta"_s).toString());
    QVariantMap r{{u"mpris:trackid"_s, QVariant::fromValue(QDBusObjectPath(u"/org/onda/Musica/"_s + QString::number(qHash(u))))},
                  {u"mpris:length"_s, qlonglong(d.value(u"dura"_s).toDouble() * 1e6)}, {u"xesam:title"_s, d.value(u"titulo"_s)}, {u"xesam:url"_s, u.toString()}};
    if (const auto a = d.value(u"artista"_s).toString(); !a.isEmpty()) r.insert(u"xesam:artist"_s, QStringList{a});
    if (const auto a = d.value(u"album"_s).toString(); !a.isEmpty()) r.insert(u"xesam:album"_s, a);
    if (const auto a = d.value(u"foto"_s).toString(); !a.isEmpty()) r.insert(u"mpris:artUrl"_s, QUrl::fromLocalFile(a).toString());
    return r;
}

void Mpris::pon(const QVariantMap &nuevo)
{
    d = nuevo;
    auto bus = QDBusConnection::sessionBus();
    if (!puesto) {
        puesto = true;
        new MprisRaiz(this);
        new MprisToca(this);
        bus.registerObject(u"/org/mpris/MediaPlayer2"_s, this, QDBusConnection::ExportAdaptors);
        bus.registerService((u"org.mpris.MediaPlayer2."_s + QCoreApplication::applicationName().replace(u'-', u'_')));
    }
    const auto *t = findChild<MprisToca *>();
    auto s = QDBusMessage::createSignal(u"/org/mpris/MediaPlayer2"_s, u"org.freedesktop.DBus.Properties"_s, u"PropertiesChanged"_s);
    s << u"org.mpris.MediaPlayer2.Player"_s
      << QVariantMap{{u"PlaybackStatus"_s, t->estado()}, {u"Metadata"_s, t->meta()}, {u"Volume"_s, t->volumen()}, {u"CanPlay"_s, t->hay()}, {u"CanPause"_s, t->hay()}, {u"CanGoNext"_s, t->hay()}, {u"CanGoPrevious"_s, t->hay()}, {u"CanSeek"_s, t->hay()}}
      << QStringList{};
    bus.send(s);
}

void Mpris::ponLugar(double seg, bool salto)
{
    lugar = qlonglong(seg * 1e6);
    if (salto)
        if (auto *t = findChild<MprisToca *>()) Q_EMIT t->Seeked(lugar);
}
