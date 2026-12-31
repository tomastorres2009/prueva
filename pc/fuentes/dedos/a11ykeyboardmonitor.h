// Debian no trae esta cabecera y keyboard_input.h la pide. Aqui solo se usa KeyboardInputRedirection::xkb(), que va compilada en KWin.
#pragma once
#include <QObject>
namespace KWin { class A11yKeyboardMonitor : public QObject { }; }
