// Debian no trae esta cabecera y textinput_v3.h la pide solo por los nombres de estos tipos. Aqui se usan isEnabled, commitString y done.
#pragma once
#include <QFlags>
#include <QtGlobal>
namespace KWin {
enum class TextInputContentHint : uint32_t { None = 0 };
Q_DECLARE_FLAGS(TextInputContentHints, TextInputContentHint)
enum class TextInputContentPurpose : uint32_t { Normal };
enum class TextInputChangeCause { InputMethod, Other };
}
