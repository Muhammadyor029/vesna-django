import re

from django.core.cache import cache
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.content.models import Letter
from apps.games.models import Game, GameCategory
from apps.math.models import MathPrompt, MathTopic, MathTopicTranslation, MultiplicationTable

_PROTECTED = (
    'VESNA KIDS', 'VESNA', 'Chrome', 'Safari', 'Telegram', 'JavaScript',
    'PvP', 'ESC', '3D', 'HTML', 'CSS', 'API', 'URL'
)
_LITERARY = {
    'yani': 'yaʼni',
    "ma'no": 'maʼno',
    'ma‘no': 'maʼno',
    "a'lo": 'aʼlo',
    "san'at": 'sanʼat',
    "o'z": 'öz',
    "g'oz": 'ğoz',
}
_SKIP_KEYS = {
    'id', 'code', 'key', 'slug', 'lang', 'old', 'gameType', 'url', 'href', 'src',
    'class', 'mode', 'level', 'art', 'bg', 'accent', 'email', 'expires', 'n', 'num',
    'order', 'max', 'step', 'value', 'answerKey'
}


def uz_text(value, lang='uz'):
    if lang != 'uz' or not isinstance(value, str):
        return value
    tokens = {}
    out = value
    for index, word in enumerate(_PROTECTED):
        if word in out:
            token = f'\x00{index}\x00'
            tokens[token] = word
            out = out.replace(word, token)
    for source, target in _LITERARY.items():
        out = re.sub(re.escape(source), target, out, flags=re.IGNORECASE)
    out = re.sub(r'CH', 'Ç', out)
    out = re.sub(r'Ch', 'Ç', out)
    out = re.sub(r'ch', 'ç', out)
    out = re.sub(r'SH', 'Ş', out)
    out = re.sub(r'Sh', 'Ş', out)
    out = re.sub(r'sh', 'ş', out)
    out = re.sub(r"O['‘’ʼ`]", 'Ö', out)
    out = re.sub(r"o['‘’ʼ`]", 'ö', out)
    out = re.sub(r"G['‘’ʼ`]", 'Ğ', out)
    out = re.sub(r"g['‘’ʼ`]", 'ğ', out)
    for token, word in tokens.items():
        out = out.replace(token, word)
    return out


def uz_deep(value, lang='uz'):
    if isinstance(value, str):
        return uz_text(value, lang)
    if isinstance(value, list):
        return [uz_deep(item, lang) for item in value]
    if isinstance(value, dict):
        return {
            key: item if key in _SKIP_KEYS else uz_deep(item, lang)
            for key, item in value.items()
        }
    return value


LETTERS = [
    {'num': 1, 'upper': 'A', 'lower': 'a', 'example': 'Anor', 'words': ['Anor', 'Ari', 'Asal'], 'art': 'olma', 'hint': '1-harf · Unli tovuş', 'type': 'unli'},
    {'num': 2, 'upper': 'B', 'lower': 'b', 'example': 'Bola', 'words': ['Bola', 'Boğ', 'Baliq'], 'art': 'sir', 'hint': '2-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 3, 'upper': 'D', 'lower': 'd', 'example': 'Daftar', 'words': ['Daftar', 'Daraxt', 'Daryo'], 'art': 'kitob', 'hint': '3-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 4, 'upper': 'E', 'lower': 'e', 'example': 'Eşik', 'words': ['Eşik', 'Erkak', 'Elak'], 'art': 'kitob', 'hint': '4-harf · Unli tovuş', 'type': 'unli'},
    {'num': 5, 'upper': 'F', 'lower': 'f', 'example': 'Fil', 'words': ['Fil', 'Fasl', 'Fonar'], 'art': 'sir', 'hint': '5-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 6, 'upper': 'G', 'lower': 'g', 'example': 'Gul', 'words': ['Gul', 'Gilam', 'Gilos'], 'art': 'gul', 'hint': '6-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 7, 'upper': 'Ğ', 'lower': 'ğ', 'example': 'Ğoz', 'words': ['Ğoz', 'Toğ', 'Boğ'], 'art': 'tog', 'hint': '7-harf · Yangi harf Ğ ğ', 'type': 'yangi', 'old': 'G‘ g‘'},
    {'num': 8, 'upper': 'H', 'lower': 'h', 'example': 'Havo', 'words': ['Havo', 'Hovli', 'Hikoya'], 'art': 'sar', 'hint': '8-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 9, 'upper': 'I', 'lower': 'i', 'example': 'Ilm', 'words': ['Ilm', 'Ikki', 'Issiq'], 'art': 'kitob', 'hint': '9-harf · Unli tovuş', 'type': 'unli'},
    {'num': 10, 'upper': 'J', 'lower': 'j', 'example': 'Jöja', 'words': ['Jöja', 'Jayron', 'Jilğa'], 'art': 'ordak', 'hint': '10-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 11, 'upper': 'K', 'lower': 'k', 'example': 'Kitob', 'words': ['Kitob', 'Kapalak', 'Kema'], 'art': 'kitob', 'hint': '11-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 12, 'upper': 'L', 'lower': 'l', 'example': 'Lola', 'words': ['Lola', 'Limon', 'Laylak'], 'art': 'gul', 'hint': '12-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 13, 'upper': 'M', 'lower': 'm', 'example': 'Maktab', 'words': ['Maktab', 'Meva', 'Muşuk'], 'art': 'kitob', 'hint': '13-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 14, 'upper': 'N', 'lower': 'n', 'example': 'Non', 'words': ['Non', 'Nur', 'Nok'], 'art': 'quyos', 'hint': '14-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 15, 'upper': 'O', 'lower': 'o', 'example': 'Olma', 'words': ['Olma', 'Osmon', 'Ota'], 'art': 'olma', 'hint': '15-harf · Unli tovuş', 'type': 'unli'},
    {'num': 16, 'upper': 'Ö', 'lower': 'ö', 'example': 'Ördak', 'words': ['Ördak', 'Öqiş', 'Qözi'], 'art': 'ordak', 'hint': '16-harf · Yangi harf Ö ö', 'type': 'yangi', 'old': 'O‘ o‘'},
    {'num': 17, 'upper': 'P', 'lower': 'p', 'example': 'Poyezd', 'words': ['Poyezd', 'Paxta', 'Piyola'], 'art': 'poyezd', 'hint': '17-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 18, 'upper': 'Q', 'lower': 'q', 'example': 'Qurbaqa', 'words': ['Qurbaqa', 'Qalam', 'Qor'], 'art': 'qurbaqa', 'hint': '18-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 19, 'upper': 'R', 'lower': 'r', 'example': 'Raketa', 'words': ['Raketa', 'Rasm', 'Rang'], 'art': 'raketa', 'hint': '19-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 20, 'upper': 'S', 'lower': 's', 'example': 'Soat', 'words': ['Soat', 'Suv', 'Savat'], 'art': 'quyos', 'hint': '20-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 21, 'upper': 'Ş', 'lower': 'ş', 'example': 'Şar', 'words': ['Şar', 'Şer', 'Quyoş'], 'art': 'sir', 'hint': '21-harf · Yangi harf Ş ş', 'type': 'yangi', 'old': 'Sh sh'},
    {'num': 22, 'upper': 'Ç', 'lower': 'ç', 'example': 'Çoynak', 'words': ['Çoynak', 'Çana', 'Çiroq'], 'art': 'coy', 'hint': '22-harf · Yangi harf Ç ç', 'type': 'yangi', 'old': 'Ch ch'},
    {'num': 23, 'upper': 'T', 'lower': 't', 'example': 'Tarozi', 'words': ['Tarozi', 'Toğ', 'Tuz'], 'art': 'tarozi', 'hint': '23-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 24, 'upper': 'U', 'lower': 'u', 'example': 'Uçqur', 'words': ['Uçqur', 'Uzum', 'Uy'], 'art': 'raketa', 'hint': '24-harf · Unli tovuş', 'type': 'unli'},
    {'num': 25, 'upper': 'V', 'lower': 'v', 'example': 'Vatan', 'words': ['Vatan', 'Vodiy', 'Varaqa'], 'art': 'tog', 'hint': '25-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 26, 'upper': 'X', 'lower': 'x', 'example': 'Xat', 'words': ['Xat', 'Xona', 'Xarita'], 'art': 'kitob', 'hint': '26-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 27, 'upper': 'Y', 'lower': 'y', 'example': 'Yulduz', 'words': ['Yulduz', 'Yomğir', 'Yöl'], 'art': 'yulduz', 'hint': '27-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 28, 'upper': 'Z', 'lower': 'z', 'example': 'Zebra', 'words': ['Zebra', 'Zina', 'Zafar'], 'art': 'sir', 'hint': '28-harf · Undosh tovuş', 'type': 'undosh'},
    {'num': 29, 'upper': 'ʼ', 'lower': 'ʼ', 'example': 'Maʼno', 'words': ['Maʼno', 'Aʼlo', 'Sanʼat'], 'art': 'kitob', 'hint': 'Tutuq belgisi · 28 harfdan keyin', 'type': 'belgi', 'old': 'Tutuq belgisi'},
]

CATEGORIES = {
    'Yangi Alifbo': 'yangi-alifbo',
    'Alifbo': 'alifbo',
    'Öqiş': 'oqish',
    'Raqamlar': 'raqamlar',
    'Qöşiş': 'qoshish',
    'Ayiriş': 'ayirish',
    'Matematika': 'matematika',
    'Mantiq': 'mantiq',
    'Sinov': 'sinov',
    'Ijod': 'ijod',
    'Tanlov': 'tanlov',
}

GAMES = [
    (1, 'Şer va Şar', 'Yangi Alifbo', 'Ş ş', 'Rasm ovi · yangi Ş harfi', 'Boşlanğiç', 'Vodiy boğida tarkibida Ş harfi bor rasmlarni (Şer, Şar, Quyoş) toping!', '#f97316', 'sir', 'valley', 'picture-hunt', {'letter': 'Ş', 'old': 'sh'}),
    (2, 'Harf Yozib Kör', 'Yangi Alifbo', 'A – ʼ', '28 harf + ʼ yoziş', 'Boşlanğiç', 'Barcha 28 harfni va ʼ tutuq belgisini suyuq şisha taxtasida barmoq bilan çizing.', '#22c55e', 'coy', 'prism', 'letter-trace', {}),
    (3, 'Ördak va Öt', 'Yangi Alifbo', 'Ö ö', 'Köl öyini · yangi Ö harfi', 'Boşlanğiç', 'Köldagi Ö harfli ördakçalarni tutib uyasiga kuzating!', '#eab308', 'ordak', 'valley', 'duck-pond', {'letter': 'Ö'}),
    (4, 'Ğoz va Toğ', 'Yangi Alifbo', 'Ğ ğ', 'Fonar · yangi Ğ harfi', 'Boşlanğiç', 'Tungi vodiyda fonarni yurgizib Ğ harfli rasmlarni yoritib toping!', '#ec4899', 'tog', 'valley', 'flashlight-hunt', {'letter': 'Ğ'}),
    (5, 'Yangi Alifbo', 'Alifbo', '28+1', 'Alifbo · A – ʼ', 'Tayyorlov', '28 harf (Ç, Ğ, Ö, Ş) va ʼ tutuq belgisi bilan tez topiş PvP maşqi!', '#8b5cf6', 'kitob', 'prism', 'alphabet-board', {}),
    (6, 'Unli Ksilofon', 'Alifbo', 'A E Ö', 'Musiqiy tovuş', 'Boşlanğiç', 'Rasm va sözdagi tuşib qolgan unli harfni şisha klavişda bosing!', '#06b6d4', 'sar', 'aurora', 'xylophone-notes', {'mode': 'vowels'}),
    (7, 'Harf Ovçisi', 'Alifbo', '_AR', 'Şar yoriş · Ş Ç Ö Ğ', 'Tayyorlov', 'Kosmik osmonga kötarilayotgan Ş, Ç, Ö, Ğ şarlaridan töğrisini yoring.', '#22c55e', 'sar', 'space', 'balloon-pop', {'mode': 'reformed'}),
    (8, 'Rasmli Sözlar', 'Öqiş', 'ŞA+R', 'Qisqa sözlar', 'İlk qadam', 'Rasmga qarab harflarni ketma-ket tering va ilk qisqa sözlarni yiğing.', '#eab308', 'quyos', 'prism', 'word-builder', {'level': 1}),
    (9, 'Söz Ustasi', 'Öqiş', 'QUYOŞ', 'Söz tuziş', 'Tayyorlov', 'Ş, Ç, Ö, Ğ va ʼ belgilari qatnaşgan sözlarni şisha bloklarda tuzing.', '#ec4899', 'qozi', 'aurora', 'word-builder', {'level': 2}),
    (10, 'Olma Sanaş', 'Raqamlar', '1 — 10', 'Olma savati', 'İlk qadam', 'Boğdan kerakli miqdordagi olmalarni savatga sanab soling!', '#f97316', 'olma', 'valley', 'apple-basket', {'max': 10}),
    (11, 'Yulduzlar 11–20', 'Raqamlar', '11 — 20', 'Yulduz yiğiş', 'Tayyorlov', '10 talik qutiga qöşimça yulduzlarni yiğib 11 dan 20 gaça sonlarni tuzing.', '#22c55e', 'yulduz', 'space', 'apple-basket', {'max': 20}),
    (12, 'Qurbaqa Yöli', 'Raqamlar', '1 → 10', 'Qurbaqa sakraşi', 'İlk qadam', 'Qurbaqa nilufar yaproqlaridan tartib bilan (1 → 2 → 3...) sakrab ötsin!', '#eab308', 'qurbaqa', 'valley', 'frog-hops', {'step': 1}),
    (13, 'Sakraş Poyezdi', 'Raqamlar', '2 · 4 · 6', 'Poyezd vagoni', 'Tayyorlov', 'Poyezd vagonlarida yetişmayotgan sonli yuklarni yuklab yölga çiqaring!', '#ec4899', 'poyezd', 'valley', 'train-builder', {}),
    (14, 'Katta va Kiçik', 'Raqamlar', '6 < 9', 'Şisha tarozi', 'Boşlanğiç', 'Tarozi pallalaridagi olmalarni soliştirib (<, =, >) belgisini bosing.', '#f97316', 'tarozi', 'prism', 'balance-scale', {'mode': 'compare'}),
    (15, 'Şer Ziyofati', 'Qöşiş', '3 + 4', 'Şerga olma ber', 'İlk qadam', 'Quvnoq şerga olmalarni sanab bering va jami sonini hisoblang!', '#22c55e', 'sir', 'valley', 'lion-feeder', {}),
    (16, 'Önlikdan Ötiş', 'Qöşiş', '7 + 6', 'Pufak qöşiş', 'Tayyorlov', 'Suyuq şisha pufaklarini sanab qöşiş javobini toping!', '#eab308', 'yulduz', 'aurora', 'bubble-math', {'mode': 'add', 'maxSum': 20}),
    (17, 'Raketa Qöşiş', 'Qöşiş', '14 + 12', 'Kosmik raketa', 'Boşlanğiç', 'Töğri javobli meteoritni lazer bilan urib raketani yulduzlarga uçiring!', '#ec4899', 'raketa', 'space', 'rocket-shooter', {'mode': 'add'}),
    (18, 'Önlik Tarozisi', 'Qöşiş', '? + ? = 10', 'Tarozi 10', 'İlk qadam', 'Tarozini 10 ga tenglaş uçun yetmayotgan olma toşini pallasiga qöying!', '#8b5cf6', 'tarozi', 'prism', 'balance-scale', {'mode': 'maketen'}),
    (19, 'Yorib Ayiriş', 'Ayiriş', '9 − 4', 'Şar yorib ayir', 'İlk qadam', 'Avval şarçalarni yoring, söng neçtasi qolganini sanab javobni toping!', '#22c55e', 'sar', 'aurora', 'bubble-math', {'mode': 'sub', 'maxVal': 10}),
    (20, 'Katta Ayiriş', 'Ayiriş', '15 − 7', '20 içida ayir', 'Tayyorlov', 'Pufakçalarni birma-bir yorib 20 içida ayirişni öz közlaringiz bilan köring!', '#eab308', 'olma', 'space', 'bubble-math', {'mode': 'sub', 'maxVal': 20}),
    (21, 'Hisob Raketasi', 'Matematika', '+ / −', 'Kosmik sinov', 'Boşlanğiç', 'Qöşiş va ayiriş misollarini tezkor lazer zarbalari bilan yeçing!', '#ec4899', 'raketa', 'space', 'rocket-shooter', {'mode': 'mixed'}),
    (22, 'Tört Yangi Harf', 'Yangi Alifbo', 'Ç Ğ Ö Ş', 'Rangli konveyer', 'Tayyorlov', 'Eski yozuvdagi sözlarni yangi tugma bilan yangi alifboga aylantiring!', '#f97316', 'kitob', 'prism', 'magic-zap', {}),
    (23, 'Juftini Top', 'Mantiq', '★ ↔ ★', 'Rasmli xotira', 'İlk qadam', 'Suyuq şisha kartalarni oçib rasm va söz juftliklarini toping.', '#22c55e', 'gul', 'aurora', 'memory-art', {'mode': 'art'}),
    (24, 'Katta Bellaşuv', 'Sinov', '100 ★', 'Olimpiada', 'Tayyorlov', 'Barcha öyinlardan tasodifiy tanlanadigan katta bellaşuv!', '#eab308', 'raketa', 'space', 'final-mix', {}),
    (25, 'Şakllar Dunyosi', 'Mantiq', '▲ ● ★', 'Geometriya', 'İlk qadam', 'Doira, kvadrat, uçburçak, yulduz va yurak şakllarini soyasidan tanib oling!', '#f97316', 'yulduz', 'prism', 'shadow-match', {}),
    (26, 'Mantiqiy Zanjir', 'Mantiq', '🔴 🔵 ?', 'Ketma-ketlik', 'Tayyorlov', 'Rang, şakl va sonlar ketma-ketligini davom ettiring!', '#8b5cf6', 'gul', 'aurora', 'pattern-next', {}),
    (27, 'Ranglar Sehrgarligi', 'Ijod', '🎨', 'Rang aralaşuvi', 'İlk qadam', 'Ikki rangni aralaştirib qaysi yangi rang hosil bölişini toping!', '#ec4899', 'sar', 'valley', 'color-mixer', {}),
    (28, 'Böğin Çapagi', 'Öqiş', '👏 1·2·3', 'Böğin sanaş', 'Tayyorlov', 'Rasm va sözdagi böğinlar sonini qarsak bilan sanab toping!', '#22c55e', 'ordak', 'valley', 'syllable-clap', {}),
    (29, 'Tovuş Ajratiş', 'Alifbo', 'Unli/Und', '28 ta harf', 'Tayyorlov', 'Harflarni Unli (A E I O U Ö) va Undosh savatlariga ajrating!', '#eab308', 'kitob', 'prism', 'vowel-sort', {}),
    (30, 'Zid Sözlar', 'Öqiş', '↔ Zid', 'Maʼno juftlari', 'Tayyorlov', 'Katta↔Kiçik, Issiq↔Sovuq kabi qarama-qarşi maʼnoli sözlarni toping!', '#06b6d4', 'tarozi', 'aurora', 'opposite-words', {}),
    (31, 'Soat Vaqti', 'Mantiq', '🕒 Soat', 'Vaqt örganiş', 'Tayyorlov', 'Şisha soat strelkalariga qarab aniq soat va yarim soatni toping!', '#f97316', 'quyos', 'prism', 'clock-time', {}),
    (32, 'Çoynak va Çana', 'Yangi Alifbo', 'Ç ç', 'Rasm ovi · yangi Ç harfi', 'Boşlanğiç', 'Tarkibida yangi Ç ç harfi qatnaşgan rasmli kartalarni ovlang!', '#22c55e', 'coy', 'valley', 'picture-hunt', {'letter': 'Ç', 'old': 'ch'}),
    (33, 'Örmon Fonari', 'Yangi Alifbo', 'Ö ö', 'Tungi fonar · yangi Ö harfi', 'Boşlanğiç', 'Tungi ördak va qözi vodiysida Ö ö harfli rasmlarni fonar bilan toping!', '#eab308', 'qozi', 'valley', 'flashlight-hunt', {'letter': 'Ö'}),
    (34, 'Beşlik Sakraş', 'Raqamlar', '5 · 10 · 15', 'Tez sakraş', 'Tayyorlov', 'Qurbaqani 5 qadamlik nilufar yaproqlaridan marra tomon sakrating!', '#22c55e', 'qurbaqa', 'valley', 'frog-hops', {'step': 5}),
    (35, 'Tutuq ʼ Ustasi', 'Yangi Alifbo', 'Maʼno', 'Tutuq belgisi · ʼ', 'Tayyorlov', 'Maʼno, Aʼlo, Sanʼat kabi sözlardagi tutuq belgisi va maxsus harf şarlarini yoring!', '#8b5cf6', 'kitob', 'space', 'balloon-pop', {'mode': 'tutuq'}),
    (36, 'Maktab Sumkasi', 'Öqiş', 'QALAM', 'Maktab anjomi', 'Tayyorlov', 'Qalam, Kitob, Sumka, Maktab kabi asosiy maktab sözlarini harflardan yiğing!', '#ec4899', 'kitob', 'prism', 'word-builder', {'level': 3}),
    (37, 'Tez Hisob 10', 'Matematika', '4 + 3', '10 içida tez', 'İlk qadam', 'Maktabga tayyorlov uçun 10 içidagi eng oson qöşiş va ayiriş meteorlari!', '#f97316', 'raketa', 'space', 'rocket-shooter', {'mode': 'easy10'}),
    (38, 'Alifbo Xotira', 'Alifbo', 'A ↔ Ş', '28 harf xotira', 'Boşlanğiç', 'Harf va unga mos rasm-söz juftliklarini xotirada saqlab toping!', '#eab308', 'sir', 'aurora', 'memory-art', {'mode': 'alpha'}),
    (39, 'Boş Harfni Top', 'Öqiş', '_ITOB', 'Boş harf ovi', 'İlk qadam', 'Rasmga qarab sözning birinçi tuşib qolgan harfini 28 harf içidan tanlang!', '#22c55e', 'gul', 'valley', 'first-letter', {}),
    (40, 'Katta Sayohat', 'Sinov', '🏆 41', 'Super sayohat', 'Tayyorlov', 'Barcha öyinlardan tasodifiy marafon — PvP musobaqa uçun eng zör sinov!', '#eab308', 'yulduz', 'space', 'final-mix', {}),
    (41, 'Gildirak Tanlovi', 'Tanlov', '🎡', 'Isim Gildiragi', 'Tayyorlov', 'Ismlaringizni yozing, chiroyli gildirakni aylantiring va kim tanlanishini ko‘ring!', '#eab308', 'yulduz', 'prism', 'name-wheel', {}),
]

MATH_TOPICS = [
    {
        'slug': 'raqam',
        'order': 1,
        'accent': '#68b5ff',
        'art': 'olma',
        'item_ids': [10, 11, 12, 13, 14, 34],
        'translations': {
            'uz': ('Raqamlar va sanash', '1–20, tartib, taqqoslash', 'Raqamlarni tanish, sanash, tartiblash va kattalikni solishtirishni örganing.'),
            'kaa': ('Sanlar hám sanaw', '1–20, tártip, salıstırıw', 'Sanlardı tanıw, sanaw, tártiplew hám salıstırıwdı úyreniń.'),
            'ru': ('Числа и счёт', '1–20, порядок, сравнение', 'Учитесь распознавать числа, считать, упорядочивать и сравнивать.'),
            'en': ('Numbers and counting', '1–20, order, comparison', 'Learn to recognize numbers, count, order them and compare values.'),
        },
        'prompts': {
            'uz': [
                ('Qaysi son 6 dan katta?', ['4', '5', '9', '3'], '9', '9 soni 6 dan katta.'),
                ('1 dan keyin qaysi son keladi?', ['0', '2', '3', '5'], '2', 'Sanash tartibi: 1, 2, 3...'),
                ('10 va 12 orasida qaysi son bor?', ['9', '11', '13', '8'], '11', '10 dan keyin 11, keyin 12 keladi.'),
            ],
            'kaa': [
                ('Qaysı san 6 dan úlken?', ['4', '5', '9', '3'], '9', '9 sanı 6 dan úlken.'),
                ('1 den keyin qaysı san keledi?', ['0', '2', '3', '5'], '2', 'Sanaw tártibi: 1, 2, 3...'),
                ('10 hám 12 arasında qaysı san bar?', ['9', '11', '13', '8'], '11', '10 nan keyin 11, keyin 12 keledi.'),
            ],
            'ru': [
                ('Какое число больше 6?', ['4', '5', '9', '3'], '9', '9 больше 6.'),
                ('Какое число идёт после 1?', ['0', '2', '3', '5'], '2', 'Порядок счёта: 1, 2, 3...'),
                ('Какое число между 10 и 12?', ['9', '11', '13', '8'], '11', 'После 10 идёт 11, затем 12.'),
            ],
            'en': [
                ('Which number is greater than 6?', ['4', '5', '9', '3'], '9', '9 is greater than 6.'),
                ('What comes after 1?', ['0', '2', '3', '5'], '2', 'Counting order: 1, 2, 3...'),
                ('Which number is between 10 and 12?', ['9', '11', '13', '8'], '11', 'After 10 comes 11, then 12.'),
            ],
        },
    },
    {
        'slug': 'qoshish',
        'order': 2,
        'accent': '#5eead4',
        'art': 'yulduz',
        'item_ids': [15, 16, 17, 18],
        'translations': {
            'uz': ('Qöşiş', 'birlashtirish va yigʼindi', 'Narsalarni birlashtirib qöşishni, 10 ga toʼldirishni va tez hisoblashni mashq qilamiz.'),
            'kaa': ('Qosıw', 'biriktiriw hám jıyındı', 'Zatlardı biriktirip qosıwdı, 10 ǵa toltırıwdı hám tez esaplawdı mashq qılamız.'),
            'ru': ('Сложение', 'объединение и сумма', 'Учимся объединять предметы, заполнять до 10 и считать быстро.'),
            'en': ('Addition', 'combining and total', 'Practice combining objects, making 10 and quick calculation.'),
        },
        'prompts': {
            'uz': [
                ('3 + 4 neçaga teng?', ['6', '7', '8', '5'], '7', '3 ga 4 ni qöşsak 7 boʼlad.'),
                ('10 ga toʼldirish uçun 7 ga neçani qöşamiz?', ['2', '3', '4', '5'], '3', '7 + 3 = 10.'),
                ('5 + 5 neçaga teng?', ['9', '10', '11', '8'], '10', '5 + 5 = 10.'),
            ],
            'kaa': [
                ('3 + 4 neshege teń?', ['6', '7', '8', '5'], '7', '3 ke 4 ti qossaq 7 boladı.'),
                ('10 ǵa toltırıw ushın 7 ge nesheni qosamız?', ['2', '3', '4', '5'], '3', '7 + 3 = 10.'),
                ('5 + 5 neshege teń?', ['9', '10', '11', '8'], '10', '5 + 5 = 10.'),
            ],
            'ru': [
                ('Чему равно 3 + 4?', ['6', '7', '8', '5'], '7', '3 + 4 = 7.'),
                ('Сколько нужно прибавить к 7, чтобы получить 10?', ['2', '3', '4', '5'], '3', '7 + 3 = 10.'),
                ('Чему равно 5 + 5?', ['9', '10', '11', '8'], '10', '5 + 5 = 10.'),
            ],
            'en': [
                ('What is 3 + 4?', ['6', '7', '8', '5'], '7', '3 + 4 = 7.'),
                ('How much do you add to 7 to make 10?', ['2', '3', '4', '5'], '3', '7 + 3 = 10.'),
                ('What is 5 + 5?', ['9', '10', '11', '8'], '10', '5 + 5 = 10.'),
            ],
        },
    },
    {
        'slug': 'ayirish',
        'order': 3,
        'accent': '#ffd166',
        'art': 'sar',
        'item_ids': [19, 20],
        'translations': {
            'uz': ('Ayiriş', 'qolganini topish', 'Narsalarni ayirib, neçtasi qolganini topishni örganing.'),
            'kaa': ('Alıw', 'qalǵanın tabıw', 'Zatlardı alıp, neshe qalǵanın tabıwdı úyreniń.'),
            'ru': ('Вычитание', 'найти остаток', 'Учитесь вычитать и находить, сколько осталось.'),
            'en': ('Subtraction', 'find what remains', 'Learn to take away and find how many are left.'),
        },
        'prompts': {
            'uz': [
                ('9 − 4 neçaga teng?', ['3', '4', '5', '6'], '5', '9 dan 4 ni olsak 5 qoladi.'),
                ('8 − 2 neçaga teng?', ['5', '6', '7', '4'], '6', '8 dan 2 ni olsak 6 qoladi.'),
                ('10 − 3 neçaga teng?', ['6', '7', '8', '5'], '7', '10 dan 3 ni olsak 7 qoladi.'),
            ],
            'kaa': [
                ('9 − 4 neshege teń?', ['3', '4', '5', '6'], '5', '9 dan 4 ti alsaq 5 qaladı.'),
                ('8 − 2 neshege teń?', ['5', '6', '7', '4'], '6', '8 den 2 ni alsaq 6 qaladı.'),
                ('10 − 3 neshege teń?', ['6', '7', '8', '5'], '7', '10 nan 3 ti alsaq 7 qaladı.'),
            ],
            'ru': [
                ('Чему равно 9 − 4?', ['3', '4', '5', '6'], '5', '9 − 4 = 5.'),
                ('Чему равно 8 − 2?', ['5', '6', '7', '4'], '6', '8 − 2 = 6.'),
                ('Чему равно 10 − 3?', ['6', '7', '8', '5'], '7', '10 − 3 = 7.'),
            ],
            'en': [
                ('What is 9 − 4?', ['3', '4', '5', '6'], '5', '9 − 4 = 5.'),
                ('What is 8 − 2?', ['5', '6', '7', '4'], '6', '8 − 2 = 6.'),
                ('What is 10 − 3?', ['6', '7', '8', '5'], '7', '10 − 3 = 7.'),
            ],
        },
    },
    {
        'slug': 'mantiq',
        'order': 4,
        'accent': '#a78bfa',
        'art': 'gul',
        'item_ids': [23, 25, 26, 31],
        'translations': {
            'uz': ('Şakl va mantiq', 'naqsh, soat, juftlik', 'Shakllar, ketma-ketlik, juftlik va vaqt orqali mantiqiy fikrlashni kuchaytiramiz.'),
            'kaa': ('Forma hám mantiq', 'naqısh, saat, jupılıq', 'Formalar, izbe-izlik, jupılıq hám waqıt arqalı mantiqtı kúsheytiremiz.'),
            'ru': ('Формы и логика', 'узоры, время, пары', 'Развиваем логическое мышление через формы, последовательности, пары и время.'),
            'en': ('Shapes and logic', 'patterns, time, pairs', 'Build logic through shapes, sequences, pairs and time.'),
        },
        'prompts': {
            'uz': [
                ('Qaysi biri uçburçak?', ['▲', '●', '■', '★'], '▲', '▲ uçburçak shakli.'),
                ('2, 4, 6, ... keyingi son?', ['7', '8', '9', '10'], '8', 'Har safar 2 qöşiladi: 6 + 2 = 8.'),
                ('Qaysi biri juft son?', ['1', '3', '4', '5'], '4', '4 juft son.'),
            ],
            'kaa': [
                ('Qaysısı úshmúyeshlik?', ['▲', '●', '■', '★'], '▲', '▲ úshmúyeshlik.'),
                ('2, 4, 6, ... keyingi san?', ['7', '8', '9', '10'], '8', 'Hár sapar 2 qosıladı: 6 + 2 = 8.'),
                ('Qaysısı jup san?', ['1', '3', '4', '5'], '4', '4 jup san.'),
            ],
            'ru': [
                ('Какая фигура треугольник?', ['▲', '●', '■', '★'], '▲', '▲ — треугольник.'),
                ('2, 4, 6, ... какое число дальше?', ['7', '8', '9', '10'], '8', 'Каждый раз добавляется 2: 6 + 2 = 8.'),
                ('Какое число чётное?', ['1', '3', '4', '5'], '4', '4 — чётное число.'),
            ],
            'en': [
                ('Which one is a triangle?', ['▲', '●', '■', '★'], '▲', '▲ is a triangle.'),
                ('2, 4, 6, ... what comes next?', ['7', '8', '9', '10'], '8', 'Add 2 each time: 6 + 2 = 8.'),
                ('Which number is even?', ['1', '3', '4', '5'], '4', '4 is even.'),
            ],
        },
    },
    {
        'slug': 'karra',
        'order': 5,
        'accent': '#f59e0b',
        'art': 'yulduz2',
        'item_ids': [18, 21, 37],
        'translations': {
            'uz': ('Karra', '2, 5, 10 va jadval', 'Karra jadvalini naqsh, sakrab sanash va almashtirish orqali tez yodlaymiz.'),
            'kaa': ('Kóbeytiw', '2, 5, 10 hám keste', 'Kóbeytiw kestesin naqısh, sekirip sanaw hám almastırıw arqalı tez úyrenemiz.'),
            'ru': ('Таблица умножения', '2, 5, 10 и таблица', 'Быстро запоминаем таблицу умножения через узоры, счёт прыжками и commuting.'),
            'en': ('Multiplication', '2, 5, 10 and tables', 'Learn times tables with patterns, skip counting and the commutative property.'),
        },
        'prompts': {
            'uz': [
                ('2 × 4 neçaga teng?', ['6', '8', '10', '4'], '8', '2, 4, 6, 8 — 2 dan sakrab sanadik.'),
                ('5 × 3 neçaga teng?', ['10', '15', '20', '8'], '15', '5, 10, 15.'),
                ('3 × 4 va 4 × 3 haqida nima toʼgʼri?', ['Bir xil', 'Har xil', 'Faqat 3 × 4 katta', 'Ikkalasi 10'], 'Bir xil', 'Almashtirish xossasi: 3 × 4 = 4 × 3 = 12.'),
            ],
            'kaa': [
                ('2 × 4 neshege teń?', ['6', '8', '10', '4'], '8', '2, 4, 6, 8 — 2 den sekirip sanadıq.'),
                ('5 × 3 neshege teń?', ['10', '15', '20', '8'], '15', '5, 10, 15.'),
                ('3 × 4 hám 4 × 3 haqqında ne durıs?', ['Birdey', 'Hár qıylı', 'Tek 3 × 4 úlken', 'Ekewi 10'], 'Birdey', 'Almastırıw qásiyeti: 3 × 4 = 4 × 3 = 12.'),
            ],
            'ru': [
                ('Чему равно 2 × 4?', ['6', '8', '10', '4'], '8', '2, 4, 6, 8 — считаем прыжками по 2.'),
                ('Чему равно 5 × 3?', ['10', '15', '20', '8'], '15', '5, 10, 15.'),
                ('Что верно про 3 × 4 и 4 × 3?', ['Одинаково', 'Различно', 'Только 3 × 4 больше', 'Оба равны 10'], 'Одинаково', 'Переместительное свойство: 3 × 4 = 4 × 3 = 12.'),
            ],
            'en': [
                ('What is 2 × 4?', ['6', '8', '10', '4'], '8', '2, 4, 6, 8 — skip count by 2.'),
                ('What is 5 × 3?', ['10', '15', '20', '8'], '15', '5, 10, 15.'),
                ('What is true about 3 × 4 and 4 × 3?', ['Same', 'Different', 'Only 3 × 4 is bigger', 'Both are 10'], 'Same', 'Commutative property: 3 × 4 = 4 × 3 = 12.'),
            ],
        },
    },
    {
        'slug': 'tez',
        'order': 6,
        'accent': '#ff8fab',
        'art': 'raketa',
        'item_ids': [21, 37, 24, 40],
        'translations': {
            'uz': ('Tez hisob', 'tezkor mashq va sinov', 'Qöşish va ayirişni tez va aniq yechish uçun qisqa mashqlar.'),
            'kaa': ('Tez esap', 'tez mashq hám sınaq', 'Qosıw-alıwdı tez hám anıq sheshiw ushın qısqa mashqlar.'),
            'ru': ('Быстрый счёт', 'короткие упражнения', 'Короткие упражнения для быстрого и точного сложения и вычитания.'),
            'en': ('Quick math', 'fast practice', 'Short drills for fast and accurate addition and subtraction.'),
        },
        'prompts': {
            'uz': [
                ('6 + 3 neçaga teng?', ['8', '9', '10', '7'], '9', '6 + 3 = 9.'),
                ('10 − 5 neçaga teng?', ['4', '5', '6', '3'], '5', '10 − 5 = 5.'),
                ('4 + 4 neçaga teng?', ['6', '7', '8', '9'], '8', '4 + 4 = 8.'),
            ],
            'kaa': [
                ('6 + 3 neshege teń?', ['8', '9', '10', '7'], '9', '6 + 3 = 9.'),
                ('10 − 5 neshege teń?', ['4', '5', '6', '3'], '5', '10 − 5 = 5.'),
                ('4 + 4 neshege teń?', ['6', '7', '8', '9'], '8', '4 + 4 = 8.'),
            ],
            'ru': [
                ('Чему равно 6 + 3?', ['8', '9', '10', '7'], '9', '6 + 3 = 9.'),
                ('Чему равно 10 − 5?', ['4', '5', '6', '3'], '5', '10 − 5 = 5.'),
                ('Чему равно 4 + 4?', ['6', '7', '8', '9'], '8', '4 + 4 = 8.'),
            ],
            'en': [
                ('What is 6 + 3?', ['8', '9', '10', '7'], '9', '6 + 3 = 9.'),
                ('What is 10 − 5?', ['4', '5', '6', '3'], '5', '10 − 5 = 5.'),
                ('What is 4 + 4?', ['6', '7', '8', '9'], '8', '4 + 4 = 8.'),
            ],
        },
    },
]


class Command(BaseCommand):
    help = 'Seed letters, games, math topics and multiplication tables'

    @transaction.atomic
    def handle(self, *args, **options):
        verbosity = options.get('verbosity', 1)

        for letter in LETTERS:
            Letter.objects.update_or_create(
                num=letter['num'],
                defaults={
                    'upper': letter['upper'],
                    'lower': letter['lower'],
                    'example': uz_text(letter['example']),
                    'words': [uz_text(word) for word in letter['words']],
                    'art': letter['art'],
                    'hint': uz_text(letter['hint']),
                    'kind': letter['type'],
                    'old': letter.get('old', ''),
                },
            )

        categories = {}
        for title, slug in CATEGORIES.items():
            category, _ = GameCategory.objects.update_or_create(slug=slug, defaults={'title': uz_text(title)})
            categories[title] = category

        for external_id, title, category, glyph, sub_glyph, year, description, accent, art, bg, game_type, config in GAMES:
            payload = uz_deep(config)
            payload.update({'glyph': uz_text(glyph), 'subGlyph': uz_text(sub_glyph), 'year': uz_text(year)})
            Game.objects.update_or_create(
                external_id=external_id,
                defaults={
                    'title': uz_text(title),
                    'category': categories[category],
                    'description': uz_text(description),
                    'accent': accent,
                    'art': art,
                    'bg': bg,
                    'game_type': game_type,
                    'config': payload,
                },
            )

        for topic in MATH_TOPICS:
            obj, _ = MathTopic.objects.update_or_create(
                slug=topic['slug'],
                defaults={
                    'order': topic['order'],
                    'accent': topic['accent'],
                    'art': topic['art'],
                    'config': {'itemIds': topic['item_ids']},
                },
            )
            for lang, (title, sub, desc) in topic['translations'].items():
                MathTopicTranslation.objects.update_or_create(
                    topic=obj,
                    lang=lang,
                    defaults={
                        'title': uz_text(title, lang),
                        'sub': uz_text(sub, lang),
                        'desc': uz_text(desc, lang),
                    },
                )
            obj.prompts.all().delete()
            for lang, prompts in topic['prompts'].items():
                for question, options, answer, explain in prompts:
                    MathPrompt.objects.create(
                        topic=obj,
                        lang=lang,
                        question=uz_text(question, lang),
                        options=[uz_text(option, lang) for option in options],
                        answer=uz_text(answer, lang),
                        explain=uz_text(explain, lang),
                    )

        for n in range(1, 10):
            rows = [{'m': m, 'result': n * m} for m in range(1, 11)]
            MultiplicationTable.objects.update_or_create(n=n, defaults={'rows': rows})

        cache.clear()

        if verbosity:
            self.stdout.write(
                self.style.SUCCESS(
                    f'{len(LETTERS)} letters, {len(GAMES)} games, {len(MATH_TOPICS)} math topics, 9 multiplication tables ready'
                )
            )
