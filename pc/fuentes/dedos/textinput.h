// Debian no trae esta cabecera y las de textinput_v*.h la piden solo por los nombres de estos tipos. Los valores son los de KWin 6.3.
#pragma once
#include <QFlags>
#include <QtGlobal>
namespace KWin {
enum class TextInputContentHint { None = 0, AutoCompletion = 1 << 0, AutoCorrection = 1 << 1, AutoCapitalization = 1 << 2, LowerCase = 1 << 3, UpperCase = 1 << 4, TitleCase = 1 << 5, HiddenText = 1 << 6, SensitiveData = 1 << 7, Latin = 1 << 8, MultiLine = 1 << 9 };
Q_DECLARE_FLAGS(TextInputContentHints, TextInputContentHint)
enum class TextInputContentPurpose { Normal, Alpha, Digits, Number, Phone, Url, Email, Name, Password, Date, Time, DateTime, Terminal, Pin };
enum class TextInputChangeCause { InputMethod, Other };
}
