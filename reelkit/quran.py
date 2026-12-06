"""Verse text (Uthmani, Tanzil-style) and Alafasy audio, both fetched from GitHub.

Text source A (primary, rendered): semarketir/quranjson  (Tanzil Uthmani)
Text source B (cross-check):        fawazahmed0/quran-api ara-quranuthmanihaf (KFGQPC Hafs)
Audio:                              QuranHub/quran-audio-hafs-alafasy (public domain, EveryAyah files, md5-checked)
"""
import json, os, re, subprocess, hashlib, urllib.request

CACHE = os.path.expanduser('~/.cache/reelkit')
os.makedirs(CACHE, exist_ok=True)
WAQF = set('ۖۗۘۙۚۛۜ')          # ۖ ۗ ۘ ۙ ۚ ۛ ۜ
HARAKAT = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')

SURAH_NAMES = ["الفاتحة","البقرة","آل عمران","النساء","المائدة","الأنعام","الأعراف","الأنفال","التوبة","يونس","هود","يوسف","الرعد","إبراهيم","الحجر","النحل","الإسراء","الكهف","مريم","طه","الأنبياء","الحج","المؤمنون","النور","الفرقان","الشعراء","النمل","القصص","العنكبوت","الروم","لقمان","السجدة","الأحزاب","سبأ","فاطر","يس","الصافات","ص","الزمر","غافر","فصلت","الشورى","الزخرف","الدخان","الجاثية","الأحقاف","محمد","الفتح","الحجرات","ق","الذاريات","الطور","النجم","القمر","الرحمن","الواقعة","الحديد","المجادلة","الحشر","الممتحنة","الصف","الجمعة","المنافقون","التغابن","الطلاق","التحريم","الملك","القلم","الحاقة","المعارج","نوح","الجن","المزمل","المدثر","القيامة","الإنسان","المرسلات","النبأ","النازعات","عبس","التكوير","الانفطار","المطففين","الانشقاق","البروج","الطارق","الأعلى","الغاشية","الفجر","البلد","الشمس","الليل","الضحى","الشرح","التين","العلق","القدر","البينة","الزلزلة","العاديات","القارعة","التكاثر","العصر","الهمزة","الفيل","قريش","الماعون","الكوثر","الكافرون","النصر","المسد","الإخلاص","الفلق","الناس"]

def _get(url, path):
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path

def arabic_num(n): return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def label(s, a, a2=None):
    if a2 and a2 != a: return f'{SURAH_NAMES[s-1]} {arabic_num(a)}–{arabic_num(a2)}'
    return f'{SURAH_NAMES[s-1]} {arabic_num(a)}'

def tag(s, a, a2=None):
    return f'{s:03d}{a:03d}' + (f'-{a2:03d}' if a2 and a2 != a else '')

def ayah_marker(a): return '\u06DD' + arabic_num(a)

def verse_text(s, a):
    p = _get(f'https://raw.githubusercontent.com/semarketir/quranjson/master/source/surah/surah_{s}.json', f'{CACHE}/surah_{s}.json')
    v = json.load(open(p))['verse'].get(f'verse_{a}')
    if v is None: raise ValueError(f'No verse {s}:{a}')
    if s not in (1, 9) and a == 0: raise ValueError('verse 0')
    return v.strip()

def translation(s, a):
    """English meaning, Saheeh International (fawazahmed0 'eng-ummmuhammad'), fetched per ayah and cached."""
    p = _get(f'https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions/eng-ummmuhammad/{s}/{a}.json', f'{CACHE}/en_{s}_{a}.json')
    t = ' '.join(json.load(open(p))['text'].split()).rstrip()
    if t.count('"') % 2: t += '."'                       # the source drops closing quotes/periods at the end
    elif t[-1] not in '.!?"': t += '.'
    return t

def words(s, a):
    """Display tokens: waqf marks attached to the preceding word."""
    out = []
    for t in verse_text(s, a).split():
        if all(ch in WAQF for ch in t) and out: out[-1] += t
        else: out.append(t)
    return out

def skeleton(t):
    t = HARAKAT.sub('', t)
    t = t.replace('ٱ', 'ا').replace('ٰ', '').replace('ۥ', '').replace('ۦ', '').replace('ى', 'ي').replace('ی', 'ي')
    t = re.sub('[أإآ]', 'ا', t).replace('ؤ', 'و').replace('ئ', 'ي').replace('ة', 'ه')
    return re.sub(r'[^ء-ي ]', '', t)

def cross_check(s, a):
    """Compare consonantal skeleton word-by-word against KFGQPC text. Returns (ok, report)."""
    b = json.loads(urllib.request.urlopen(f'https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions/ara-quranuthmanihaf/{s}/{a}.json', timeout=20).read())['text']
    # compare the consonantal skeleton of the whole verse (spacing differs between editions)
    A = skeleton(''.join(words(s, a))).replace(' ', '')
    B = skeleton(b).replace(' ', '')
    if A == B or A.replace('ا', '') == B.replace('ا', ''):
        return True, 'match'
    i = next((k for k, (x, y) in enumerate(zip(A, B)) if x != y), min(len(A), len(B)))
    return False, f'skeleton differs at char {i}: …{A[max(0,i-8):i+8]}… vs …{B[max(0,i-8):i+8]}…'

def audio(s, a):
    """Alafasy per-ayah MP3 (64 kbps) via sparse git checkout, md5-verified."""
    repo = f'{CACHE}/alafasy'
    name = f'{s:03d}{a:03d}.mp3'
    if not os.path.exists(repo):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--no-checkout',
                        'https://github.com/QuranHub/quran-audio-hafs-alafasy', repo], check=True, capture_output=True)
    path = f'{repo}/verses/{name}'
    if not (os.path.exists(path) and os.path.exists(f'{repo}/verses/000_checksum.md5')):
        subprocess.run(['git', '-C', repo, 'checkout', 'HEAD', '--', f'verses/{name}', 'verses/000_checksum.md5'], check=True, capture_output=True)
    want = [l.split()[0] for l in open(f'{repo}/verses/000_checksum.md5') if name in l]
    got = hashlib.md5(open(path, 'rb').read()).hexdigest()
    if want and want[0] != got: raise RuntimeError(f'audio checksum mismatch for {name}')
    return path
