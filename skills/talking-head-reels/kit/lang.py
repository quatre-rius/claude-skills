"""Language packs for captions and word timing.  A pack has:
  function_words  words a caption group should never end on (articles, prepositions, ...)
  glue            pairs of words a caption never breaks between
  special         syllable counts for words the counting rule gets wrong (lowercase, punctuation included)
  syllables       function: lowercase word -> estimated syllables (only used to spread words over time)
brand.json can add to any of the first three ("function_words", "glue", "special"); job.py adds per video (GLUE, SPECIAL).
Catalan is the pack this kit was built and tested with. Spanish and English are untested starting points."""
import re

def _vowel_groups(vowels, qu_gu=True):
    def f(k):
        if qu_gu: k = re.sub(r"qu([eiéèí])", r"k\1", k); k = re.sub(r"gu([eiéèí])", r"g\1", k)
        return max(1, len(re.findall(f"[{vowels}]+", k)))
    return f
def _english(k):
    k = re.sub(r"[^a-z']", "", k); n = len(re.findall(r"[aeiouy]+", k))
    if n > 1 and k.endswith("e") and not k.endswith(("le", "ee")): n -= 1          # silent final e
    return max(1, n)

PACKS = {
    "ca": dict(
        function_words={"de", "d'", "la", "el", "els", "les", "l'", "que", "a", "en", "i", "o", "un", "una", "al", "als", "del", "dels",
                        "amb", "per", "sense", "si", "et", "es", "em", "us", "hi", "ho", "molt", "teu", "teva", "meu", "meva", "tota",
                        "més", "no", "ha", "has"},
        glue={("que", "us"), ("en", "un"), ("faig", "servir"), ("fas", "servir")},
        special={"ia": 2, "claude": 1, "claude,": 1, "whatsapp": 2, "whatsapp,": 2},
        syllables=_vowel_groups("aeiouàèéíïòóúü")),
    "es": dict(
        function_words={"de", "del", "la", "el", "los", "las", "lo", "que", "a", "al", "en", "y", "e", "o", "u", "un", "una", "unos",
                        "unas", "con", "por", "para", "sin", "si", "te", "se", "me", "nos", "os", "le", "les", "muy", "tu", "mi", "su",
                        "más", "no", "ha", "has", "es"},
        glue=set(), special={"ia": 2, "claude": 1, "whatsapp": 2},
        syllables=_vowel_groups("aeiouáéíóúü")),
    "en": dict(
        function_words={"the", "a", "an", "of", "to", "in", "on", "at", "for", "with", "and", "or", "but", "that", "this", "is", "are",
                        "was", "it's", "i", "you", "your", "my", "our", "if", "so", "as", "by", "from", "not", "no", "very", "more"},
        glue=set(), special={"ai": 2, "chatgpt": 4},
        syllables=_english),
}
GENERIC = dict(function_words=set(), glue=set(), special={}, syllables=_vowel_groups("aeiouyàáâãäåèéêëìíîïòóôõöùúûüœæø", qu_gu=False))

def pack(code, brand=None):
    p = PACKS.get((code or "").lower()[:2], GENERIC); brand = brand or {}
    return dict(function_words=set(p["function_words"]) | {w.lower() for w in brand.get("function_words", [])},
                glue=set(p["glue"]) | {tuple(g) for g in brand.get("glue", [])},
                special={**p["special"], **{k.lower(): v for k, v in brand.get("special", {}).items()}},
                syllables=p["syllables"])
