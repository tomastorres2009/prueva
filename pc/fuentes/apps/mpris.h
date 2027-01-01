// Lo que suena en Musica, contado al resto del sistema (MPRIS): la isla, el bloqueo, las teclas del teclado y los audifonos.
#pragma once
#include <QGuiApplication>
#include <QDBusAbstractAdaptor>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusObjectPath>
#include <QObject>
#include <QVariantMap>

class Mpris : public QObject
{
    Q_OBJECT
public:
    using QObject::QObject;
    QVariantMap d;
    qlonglong lugar = 0; // microsegundos
    // Lo llama la vista cada vez que algo cambia. La posicion no avisa: quien la quiera, la pregunta.
    Q_INVOKABLE void pon(const QVariantMap &nuevo);
    Q_INVOKABLE void ponLugar(double seg, bool salto);
Q_SIGNALS:
    void orden(const QString &que, double valor);
private:
    bool puesto = false;
};

class MprisRaiz : public QDBusAbstractAdaptor
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.mpris.MediaPlayer2")
    Q_PROPERTY(bool CanQuit READ si CONSTANT) Q_PROPERTY(bool CanRaise READ si CONSTANT) Q_PROPERTY(bool HasTrackList READ no CONSTANT)
    Q_PROPERTY(QString Identity READ nombre CONSTANT) Q_PROPERTY(QString DesktopEntry READ app CONSTANT)
    Q_PROPERTY(QStringList SupportedUriSchemes READ nada CONSTANT) Q_PROPERTY(QStringList SupportedMimeTypes READ nada CONSTANT)
public:
    explicit MprisRaiz(Mpris *p) : QDBusAbstractAdaptor(p), m(p) {}
    bool si() const { return true; }
    bool no() const { return false; }
    QString nombre() const { return QGuiApplication::applicationDisplayName(); }
    QString app() const { return QCoreApplication::applicationName(); }
    QStringList nada() const { return {}; }
public Q_SLOTS:
    void Raise() { Q_EMIT m->orden(QStringLiteral("muestra"), 0); }
    void Quit() { Q_EMIT m->orden(QStringLiteral("cierra"), 0); }
private:
    Mpris *m;
};

class MprisToca : public QDBusAbstractAdaptor
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.mpris.MediaPlayer2.Player")
    Q_PROPERTY(QString PlaybackStatus READ estado) Q_PROPERTY(QVariantMap Metadata READ meta) Q_PROPERTY(qlonglong Position READ lugar)
    Q_PROPERTY(double Volume READ volumen WRITE ponVolumen) Q_PROPERTY(double Rate READ uno) Q_PROPERTY(double MinimumRate READ uno) Q_PROPERTY(double MaximumRate READ uno)
    Q_PROPERTY(bool CanGoNext READ hay) Q_PROPERTY(bool CanGoPrevious READ hay) Q_PROPERTY(bool CanPlay READ hay) Q_PROPERTY(bool CanPause READ hay) Q_PROPERTY(bool CanSeek READ hay) Q_PROPERTY(bool CanControl READ si)
public:
    explicit MprisToca(Mpris *p) : QDBusAbstractAdaptor(p), m(p) {}
    QString estado() const { return m->d.value(QStringLiteral("estado"), QStringLiteral("Stopped")).toString(); }
    QVariantMap meta() const;
    qlonglong lugar() const { return m->lugar; }
    double volumen() const { return m->d.value(QStringLiteral("volumen"), 1).toDouble(); }
    void ponVolumen(double v) { Q_EMIT m->orden(QStringLiteral("volumen"), v); }
    double uno() const { return 1; }
    bool hay() const { return m->d.contains(QStringLiteral("ruta")); }
    bool si() const { return true; }
public Q_SLOTS:
    void Next() { Q_EMIT m->orden(QStringLiteral("sigue"), 0); }
    void Previous() { Q_EMIT m->orden(QStringLiteral("antes"), 0); }
    void Pause() { Q_EMIT m->orden(QStringLiteral("pausa"), 0); }
    void PlayPause() { Q_EMIT m->orden(QStringLiteral("alterna"), 0); }
    void Stop() { Q_EMIT m->orden(QStringLiteral("pausa"), 0); }
    void Play() { Q_EMIT m->orden(QStringLiteral("toca"), 0); }
    void Seek(qlonglong us) { Q_EMIT m->orden(QStringLiteral("lugar"), (m->lugar + us) / 1e6); }
    void SetPosition(const QDBusObjectPath &, qlonglong us) { Q_EMIT m->orden(QStringLiteral("lugar"), us / 1e6); }
    void OpenUri(const QString &) {}
Q_SIGNALS:
    void Seeked(qlonglong us);
private:
    Mpris *m;
};
