"""Arabic text normalization."""
import re
import unicodedata

_PRESENTATION_FORMS = re.compile("[\uFB50-\uFDFF\uFE70-\uFEFF]")
_INVISIBLE = str.maketrans("", "", "\u200b\u200c\u200e\u200f\ufeff")
_DIACRITICS = re.compile("[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08E1\u08E3-\u08FF]")
_TATWEEL = "\u0640"
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_AR_NUMBER_SEPARATORS = str.maketrans({"٫": ".", "٬": ","})
_ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_ARABIC_LOOKALIKES = str.maketrans({"ک": "ك", "ی": "ي", "ھ": "ه"})
_PUNCT = str.maketrans({"؟": "?", "،": ",", "؛": ";", "٪": "%"})
_REPEAT = re.compile(r"(?![\d.])(.)\1{2,}")
_SPACES = re.compile(r"\s+")


def fold_presentation_forms(text: str) -> str:
    """Presentation forms (U+FB50-U+FDFF, U+FE70-U+FEFF) to normal Arabic letters.

    Only characters in those ranges change, so digits, separators and other text stay as they are.
    """
    return _PRESENTATION_FORMS.sub(lambda m: unicodedata.normalize("NFKC", m.group(0)), text)


def _check_text(text: object, name: str) -> None:
    if not isinstance(text, str):
        raise TypeError(f"{name}() expects a str, got {type(text).__name__}")


def strip_diacritics(text: str) -> str:
    """Remove tashkeel (harakat, shadda, sukun, dagger alef) and tatweel."""
    _check_text(text, "strip_diacritics")
    return _DIACRITICS.sub("", text).replace(_TATWEEL, "")


def to_ascii_digits(text: str) -> str:
    """Arabic-Indic and Persian digits to 0-9."""
    _check_text(text, "to_ascii_digits")
    return text.translate(_AR_DIGITS)


def squeeze_repeats(text: str, keep: int = 2) -> str:
    """Collapse runs of 3+ identical characters ('جداااا' -> 'جدا' when keep=1).

    Runs of digits are left alone, so numbers such as '1000' keep their zeros.
    Runs of dots are left alone too, so an ellipsis ('...') stays as it is.

    keep must be at least 1. keep=0 would delete every run of 3 or more characters
    outright, so it raises ValueError. To leave repeats alone, skip the call
    (normalize(repeats=0) does this).
    """
    _check_text(text, "squeeze_repeats")
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep must be an int, got %r" % (keep,))
    if keep < 1:
        raise ValueError("keep must be >= 1, got %r" % (keep,))
    return _REPEAT.sub(lambda m: m.group(1) * keep, text)


def normalize(text: str, *, alef: bool = True, ya: bool = False, ta_marbuta: bool = False,
              digits: bool = True, punct: bool = True, repeats: int = 1,
              diacritics: bool = True) -> str:
    """Normalize Arabic text.

    alef: أ إ آ -> ا          ya: ى -> ي           ta_marbuta: ة -> ه
    digits: ٠-٩ -> 0-9; ٫ ٬ -> . ,    punct: ؟ ، ؛ -> ? , ;
    repeats: collapse 3+ repeated chars to this many (0 disables)
    Invisible marks (U+200B, U+200C, U+200E, U+200F, U+FEFF) are stripped; U+200D (ZWJ) is kept.
    Defaults are conservative: ya and ta_marbuta are left alone because
    they change meaning in dialects (e.g. Egyptian ة/ه and ى/ي differ in spelling habits).
    """
    _check_text(text, "normalize")
    text = fold_presentation_forms(text)
    text = text.translate(_INVISIBLE)
    if diacritics:
        text = strip_diacritics(text)
    else:
        text = text.replace(_TATWEEL, "")
    text = text.translate(_ARABIC_LOOKALIKES)
    if alef:
        text = text.translate(_ALEF)
    if ya:
        text = text.replace("ى", "ي")
    if ta_marbuta:
        text = text.replace("ة", "ه")
    if digits:
        text = to_ascii_digits(text).translate(_AR_NUMBER_SEPARATORS)
    if punct:
        text = text.translate(_PUNCT)
    if repeats:
        text = squeeze_repeats(text, repeats)
    return _SPACES.sub(" ", text).strip()
