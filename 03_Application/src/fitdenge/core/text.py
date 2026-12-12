"""Türkçe metin karşılaştırması – FR-20 arama, V-55 (Issue #22).

SQLite ``lower()`` ve ``LIKE`` yalnızca ASCII harflerde büyük/küçük harf duyarsızdır; adında
büyük Türkçe harf (Ö, İ, Ç, Ş, Ü, Ğ) olan kayıt aramada bulunamıyordu. Arama anahtarı burada
Türkçe kurala göre üretilir ve SQLite'a ``tr_search_key`` fonksiyonu olarak kaydedilir
(``fitdenge.db``); sorguda hem sütun hem arama metni aynı anahtara çevrilir.
"""

SQL_FUNCTION_NAME = "tr_search_key"


def search_key(text: str | None) -> str:
    """V-55: Türkçe küçültme (I → ı, İ → i), ardından ı ile i aynı sayılır (ı → i).

    Diğer Türkçe harfler (ç, ğ, ö, ş, ü) korunur; ASCII karşılığına katlanmaz.
    """
    if text is None:
        return ""
    return text.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
