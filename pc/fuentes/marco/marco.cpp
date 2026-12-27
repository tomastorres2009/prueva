// El marco de las ventanas que no dibujan el suyo: icono y titulo a la izquierda, y minimizar, agrandar y cerrar donde estan en Windows:
// anchos, pegados a la esquina, con la equis roja. Las apps de Onda usan los mismos dibujos (Mandos.qml), y KDE se los pasa tambien
// a los programas GTK, porque los saca de esta misma pieza.
#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationButtonGroup>
#include <KDecoration3/DecorationSettings>
#include <KDecoration3/DecorationShadow>
#include <KPluginFactory>
#include <QElapsedTimer>
#include <QFontMetricsF>
#include <QGuiApplication>
#include <QIcon>
#include <QImage>
#include <QMouseEvent>
#include <QPainter>
#include <QPainterPath>
#include <QStyleHints>
#include <QVariantAnimation>
#include <algorithm>
#include <cmath>
#include <vector>
using namespace KDecoration3;
using namespace Qt::StringLiterals;

static constexpr qreal ALTO = 34, ANCHO = 46;

class Boton : public DecorationButton
{
    Q_OBJECT
public:
    Boton(DecorationButtonType t, Decoration *d, QObject *p) : DecorationButton(t, d, p)
    {
        const auto *w = d->window();
        setGeometry(QRectF(0, 0, ANCHO, ALTO));
        anima.setDuration(110);
        connect(&anima, &QVariantAnimation::valueChanged, this, [this](const QVariant &v) { luz = v.toReal(); update(); });
        connect(this, &DecorationButton::hoveredChanged, this, [this](bool si) { anima.stop(); anima.setStartValue(luz); anima.setEndValue(si ? 1.0 : 0.0); anima.start(); });
        connect(this, &DecorationButton::pressedChanged, this, [this] { update(); });
        connect(w, &DecoratedWindow::activeChanged, this, [this] { update(); });
        // Un cuadro de aviso no se agranda ni se minimiza: el boton no esta, en vez de estar muerto
        if (t == DecorationButtonType::Maximize) { setVisible(w->isMaximizeable()); connect(w, &DecoratedWindow::maximizeableChanged, this, &DecorationButton::setVisible); connect(w, &DecoratedWindow::maximizedChanged, this, [this] { update(); }); }
        if (t == DecorationButtonType::Minimize) { setVisible(w->isMinimizeable()); connect(w, &DecoratedWindow::minimizeableChanged, this, &DecorationButton::setVisible); }
        if (t == DecorationButtonType::Close) { setVisible(w->isCloseable()); connect(w, &DecoratedWindow::closeableChanged, this, &DecorationButton::setVisible); }
        if (t == DecorationButtonType::ContextHelp) { setVisible(w->providesContextHelp()); connect(w, &DecoratedWindow::providesContextHelpChanged, this, &DecorationButton::setVisible); }
    }
    // Asi lo pide KDE cuando arma los botones de los programas GTK
    explicit Boton(QObject *p, const QVariantList &a) : Boton(a.at(0).value<DecorationButtonType>(), a.at(1).value<Decoration *>(), p) {}
    static bool sabe(DecorationButtonType t) { return t == DecorationButtonType::Minimize || t == DecorationButtonType::Maximize || t == DecorationButtonType::Close || t == DecorationButtonType::ContextHelp || t == DecorationButtonType::KeepAbove; }

    void paint(QPainter *p, const QRectF &) override
    {
        if (!isVisible()) return;
        const auto *w = decoration()->window(); const QRectF g = geometry(); const bool cierra = type() == DecorationButtonType::Close;
        QColor tinta = w->color(w->isActive() ? ColorGroup::Active : ColorGroup::Inactive, ColorRole::Foreground);
        p->save(); p->setRenderHint(QPainter::Antialiasing);
        const qreal fuerza = isPressed() ? 1.35 : (isChecked() && type() == DecorationButtonType::KeepAbove ? std::max(luz, 0.8) : luz);
        if (fuerza > 0.01) {
            QColor f = cierra ? QColor(isPressed() ? 0xb3271b : 0xc42b1c) : tinta;
            f.setAlphaF(cierra ? float(std::min(1.0, fuerza)) : float(0.15 * fuerza)); p->fillRect(g, f);
        }
        if (cierra) { const qreal k = std::min(1.0, fuerza); tinta = QColor::fromRgbF(float(tinta.redF() + (1 - tinta.redF()) * k), float(tinta.greenF() + (1 - tinta.greenF()) * k), float(tinta.blueF() + (1 - tinta.blueF()) * k), float(tinta.alphaF())); }
        // Rayas de un punto exacto de la pantalla, para que no queden borrosas con la pantalla al 125 %
        const qreal pix = w->pixelSize(), grueso = std::max(pix, std::round(1.1 / pix) * pix), m = grueso / 2;
        const QPointF c = w->snapToPixelGrid(g.center()); const QRectF r(c.x() - 5, c.y() - 5, 10, 10);
        p->setPen(QPen(tinta, grueso, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin)); p->setBrush(Qt::NoBrush);
        switch (type()) {
        case DecorationButtonType::Minimize: p->drawLine(QPointF(r.left(), c.y() + m), QPointF(r.right(), c.y() + m)); break;
        case DecorationButtonType::Maximize:
            if (w->isMaximized()) {
                p->drawRoundedRect(QRectF(r.left() + m, r.top() + 2 + m, 8 - grueso, 8 - grueso), 1, 1);
                QPainterPath a; a.moveTo(r.left() + 2.5, r.top() + m); a.lineTo(r.right() - 1.5, r.top() + m); a.quadTo(r.right() - m, r.top() + m, r.right() - m, r.top() + 1.5); a.lineTo(r.right() - m, r.bottom() - 2.5); p->drawPath(a);
            } else p->drawRoundedRect(r.adjusted(m, m, -m, -m), 1.2, 1.2);
            break;
        case DecorationButtonType::Close: p->drawLine(r.topLeft() + QPointF(.3, .3), r.bottomRight() - QPointF(.3, .3)); p->drawLine(r.topRight() + QPointF(-.3, .3), r.bottomLeft() + QPointF(.3, -.3)); break;
        case DecorationButtonType::KeepAbove: p->drawLine(QPointF(r.left() + 1, r.top() + m), QPointF(r.right() - 1, r.top() + m)); p->drawPolyline(QPolygonF{{r.left() + 1.5, c.y() + 1}, {c.x(), c.y() - 2.5}, {r.right() - 1.5, c.y() + 1}}); p->drawLine(QPointF(c.x(), c.y() - 2.5), QPointF(c.x(), r.bottom())); break;
        case DecorationButtonType::ContextHelp: { QFont l = decoration()->settings()->font(); l.setPixelSize(14); p->setFont(l); p->drawText(g, Qt::AlignCenter, u"?"_s); break; }
        default: break;
        }
        p->restore();
    }
private:
    QVariantAnimation anima; qreal luz = 0;
};

// La sombra es la misma para todas: se dibuja una vez
static std::shared_ptr<DecorationShadow> sombra(bool activa)
{
    static std::shared_ptr<DecorationShadow> s[2]; auto &x = s[activa]; if (x) return x;
    constexpr int AIRE = 54, NUCLEO = 40, BAJA = 12, L = 2 * (AIRE + NUCLEO) + 1; const QRectF v(AIRE, AIRE - BAJA, 2 * NUCLEO + 1, 2 * NUCLEO + 1); constexpr qreal RADIO = 24;
    QImage a(L, L, QImage::Format_Alpha8); a.fill(0);
    { QPainter p(&a); p.setRenderHint(QPainter::Antialiasing); p.setPen(Qt::NoPen); p.setBrush(QColor(0, 0, 0, activa ? 150 : 92)); p.drawRoundedRect(v.translated(0, BAJA).adjusted(3, 3, -3, -3), RADIO, RADIO); }
    // Tres pasadas de promedio son casi un difuminado gaussiano
    std::vector<uchar> t(L); constexpr int K = 9;
    auto pasa = [&](bool alto) { for (int i = 0; i < L; ++i) { int suma = 0; auto en = [&](int j) -> uchar & { return alto ? a.scanLine(j)[i] : a.scanLine(i)[j]; };
        for (int j = -K; j <= K; ++j) suma += j >= 0 && j < L ? en(j) : 0;
        for (int j = 0; j < L; ++j) { t[j] = uchar(suma / (2 * K + 1)); suma += (j + K + 1 < L ? en(j + K + 1) : 0) - (j - K >= 0 ? en(j - K) : 0); }
        for (int j = 0; j < L; ++j) en(j) = t[j]; } };
    for (int n = 0; n < 3; ++n) { pasa(false); pasa(true); }
    QImage i(L, L, QImage::Format_ARGB32_Premultiplied); i.fill(Qt::transparent);
    for (int y = 0; y < L; ++y) { auto *d = reinterpret_cast<QRgb *>(i.scanLine(y)); const uchar *o = a.constScanLine(y); for (int q = 0; q < L; ++q) d[q] = qRgba(0, 0, 0, o[q]); }
    // Debajo de la ventana no hay sombra: es de vidrio y se veria sucia
    { QPainter p(&i); p.setRenderHint(QPainter::Antialiasing); p.setPen(Qt::NoPen); p.setBrush(Qt::black); p.setCompositionMode(QPainter::CompositionMode_DestinationOut); p.drawRoundedRect(v, RADIO, RADIO); }
    x = std::make_shared<DecorationShadow>(); x->setPadding(QMarginsF(AIRE, AIRE - BAJA, AIRE, AIRE + BAJA)); x->setInnerShadowRect(QRectF(v.center(), QSizeF(1, 1))); x->setShadow(i); return x;
}

class Marco : public Decoration
{
    Q_OBJECT
public:
    explicit Marco(QObject *p = nullptr, const QVariantList &a = {}) : Decoration(p, a) {}
    bool init() override
    {
        auto *w = window(); auto s = settings();
        setState([](DecorationState *e) { e->setBorders(QMarginsF(0, ALTO, 0, 0)); });
        setResizeOnlyBorders(QMarginsF(6, 0, 6, 6));
        derecha = new DecorationButtonGroup(DecorationButtonGroup::Position::Right, this, [](DecorationButtonType t, Decoration *d, QObject *p) -> DecorationButton * { return Boton::sabe(t) ? new Boton(t, d, p) : nullptr; });
        derecha->setSpacing(0);
        auto acomoda = [this] { medidas(); };
        connect(w, &DecoratedWindow::widthChanged, this, acomoda); connect(derecha, &DecorationButtonGroup::geometryChanged, this, acomoda); connect(w, &DecoratedWindow::maximizedChanged, this, acomoda);
        connect(s.get(), &DecorationSettings::decorationButtonsRightChanged, this, acomoda);
        connect(w, &DecoratedWindow::captionChanged, this, [this] { update(QRectF(0, 0, size().width(), ALTO)); }); connect(w, &DecoratedWindow::iconChanged, this, [this] { update(QRectF(0, 0, 40, ALTO)); });
        connect(w, &DecoratedWindow::activeChanged, this, [this](bool si) { setShadow(sombra(si)); vidrio(); update(); }); connect(w, &DecoratedWindow::paletteChanged, this, [this] { vidrio(); update(); });
        medidas(); vidrio(); setShadow(sombra(w->isActive())); return true;
    }
    void paint(QPainter *p, const QRectF &zona) override
    {
        const auto *w = window(); const auto g = w->isActive() ? ColorGroup::Active : ColorGroup::Inactive;
        p->save(); p->setCompositionMode(QPainter::CompositionMode_Source); p->fillRect(QRectF(0, 0, size().width(), ALTO), w->color(g, ColorRole::TitleBar)); p->restore();
        qreal x = 12; const QIcon i = w->icon();
        if (!i.isNull()) { p->save(); p->setRenderHint(QPainter::SmoothPixmapTransform); if (!w->isActive()) p->setOpacity(.7); i.paint(p, QRect(int(x), int((ALTO - 16) / 2), 16, 16)); p->restore(); x += 25; }
        const qreal hasta = derecha->geometry().left() - 10;
        if (hasta > x + 20) {
            QFont l = settings()->font(); p->setFont(l); p->setPen(w->color(g, ColorRole::Foreground));
            p->drawText(QRectF(x, 0, hasta - x, ALTO), Qt::AlignVCenter | Qt::AlignLeft | Qt::TextSingleLine, QFontMetricsF(l).elidedText(w->caption(), Qt::ElideRight, hasta - x));
        }
        derecha->paint(p, zona);
    }
protected:
    // Doble toque en el icono cierra, como siempre en Windows; con el boton derecho sale el menu de la ventana
    void mousePressEvent(QMouseEvent *e) override
    {
        if (e->button() == Qt::LeftButton && e->position().x() < 36 && e->position().y() < ALTO) {
            if (toque.isValid() && toque.elapsed() < QGuiApplication::styleHints()->mouseDoubleClickInterval()) { toque.invalidate(); requestClose(); e->accept(); return; }
            toque.start();
        }
        Decoration::mousePressEvent(e);
    }
private:
    void medidas()
    {
        const qreal a = size().width();
        derecha->setPos(QPointF(a - derecha->geometry().width(), 0)); setTitleBar(QRectF(0, 0, a, ALTO)); vidrio(); update();
    }
    void vidrio()
    {
        const auto *w = window(); const QColor c = w->color(w->isActive() ? ColorGroup::Active : ColorGroup::Inactive, ColorRole::TitleBar);
        setOpaque(c.alpha() == 255); setBlurRegion(c.alpha() == 255 ? QRegion() : QRegion(0, 0, int(std::ceil(size().width())), int(ALTO)));
    }
    DecorationButtonGroup *derecha = nullptr; QElapsedTimer toque;
};

K_PLUGIN_FACTORY_WITH_JSON(FabricaMarco, "marco.json", registerPlugin<Marco>(); registerPlugin<Boton>();)
#include "marco.moc"
