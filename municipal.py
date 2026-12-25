"""Dated activities from the public agendas of Torrevieja and El Campello.

Only facts are kept: title, dates, start time, place, price and a link. Descriptions
and images are never stored. Santa Pola's museum and Dénia are deliberately not read:
their legal notices forbid reusing site content without written permission.
"""
import datetime as dt
import html
import re
import time
import urllib.parse
from html.parser import HTMLParser

from collector import norm
from refresh import TOWNS, record_id

TORREVIEJA = 'https://turismo.torrevieja.es/es/eventos/agenda-de-eventos'
CAMPELLO = 'https://elcampello.es/index.php?s=agenda'
# El Campello's legal notice only allows links to its home page.
CAMPELLO_LINK = 'https://www.elcampello.es/'
MONTHS = {m: i for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(), 1)}
OUTINGS = {'market', 'festival', 'family', 'workshop', 'visit', 'experience', 'sports', 'food'}
CLOCK = r'(\d{1,2})[:.](\d{2})'


def decode(raw):
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return raw.decode('cp1252', 'replace')


def lines(fragment):
    """Visible text, one entry per block."""
    text = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', fragment)
    text = re.sub(r'(?i)<br\s*/?>|</?(?:p|div|li|ul|dd|dt|dl|h\d|summary|details|button|legend|fieldset|section|article|label)\b[^>]*>', '\n', text)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    return [' '.join(x.split()) for x in text.split('\n') if x.strip()]


def times(text):
    """'11:00h - 13:00h y 17:00h' -> '11:00–13:00 / 17:00'."""
    out = []
    for m in re.finditer(CLOCK + r'\s*h?(?:oras)?\.?(?:\s*(?:-|–|a)\s*(?:las\s*)?' + CLOCK + ')?', text):
        h, mi, h2, mi2 = m.groups()
        if int(h) > 23 or int(mi) > 59:
            continue
        slot = f'{int(h):02d}:{mi}'
        if h2 and int(h2) <= 24 and int(mi2) <= 59:
            slot += f'–{int(h2) % 24:02d}:{mi2}'
        if slot not in out:
            out.append(slot)
    return ' / '.join(out) or None


def single_time(record):
    """Several times over several days cannot be matched to a day, so none is shown."""
    when = times(record['time'] or '')
    return None if when and ' / ' in when and record['start'] != record['end'] and not record.get('days') else when


def classify(title, kind='', venue=''):
    t, k, v = norm(title), norm(kind), norm(venue)
    if re.search(r'\b(mayores|jubilados|pensionistas)\b', t):
        return 'other'  # for a closed group, so not an outing to recommend
    if 'exposicion' in t or 'exposicion' in k:
        return 'culture'
    if k == 'musica' or re.search(r'\b(concierto|recital|orquesta|sinfonica|tributo|choir|zarzuela)\b', t):
        return 'music'
    if re.search(r'\b(carrera|san silvestre|marcha|triatlon|torneo)\b', t) or k == 'deportivo':
        return 'sports'
    if re.search(r'\b(cuentacuentos|infantil(es)?|familiar(es)?)\b', t):
        return 'family'
    if k in ('teatro', 'espectaculos') or 'teatro' in v or 'auditorio' in v:
        return 'theatre'
    if re.search(r'\b(ecoruta|visita|excursion|senderismo|ruta)\b', t) or k == 'naturaleza':
        return 'visit'
    if re.search(r'\b(taller(es)?|jornada)\b', t):
        return 'workshop'
    if re.search(r'\b(mercad\w*|feria|rastro)\b', t):
        return 'market'
    if k == 'gastronomico' or re.search(r'gastronom|degustacion|tapas', t):
        return 'food'
    if k in ('fiestas y tradiciones', 'carnaval', 'semana santa') or re.search(r'\b(cabalgata|cartero real|reyes|carnaval|fiestas?|fin de ano|nochevieja|mascleta|navidad|moros|hogueras)\b', t):
        return 'festival'
    return 'other'


def build(source, town, url, title, start, end, category, today, venue='', when=None, price=None, free=False, booking=False):
    outdoor = category in ('sports', 'visit') or 'cabalgata' in norm(title)
    indoor = bool(re.search(r'teatro|auditorio|\bsala\b|casa de cultura', norm(venue)))
    return dict(id=record_id(source, norm(title), start), kind='event', title=title, title_en=None, town=town, venue=venue[:120],
                start=start, end=end, time=when, price='0 €' if free else price, category=category,
                setting='indoor' if indoor else 'outdoor' if outdoor else 'unknown', coord=TOWNS[town], precision='town',
                source=town + (' Tourist Information' if source == 'torrevieja' else ' City Council'), url=url, featured=False,
                booking=booking, free=free, note=None, note_es=None, program=end != start, days=None, checked=today,
                weekend_record=True, discovery=category in OUTINGS)


def umbrella(title):
    """Season-long programmes that only repeat events listed on their own."""
    return bool(re.search(r'^programacion\b|^navidad en ', norm(title)))


# --- Torrevieja -------------------------------------------------------------

class TorreviejaList(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.row, self.field = [], None, 'kind'

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'article':
            self.row, self.field = {'url': '', 'kind': '', 'title': '', 'dates': []}, 'kind'
        elif self.row is not None:
            if tag == 'a' and '/evento/' in (a.get('href') or ''):
                self.row['url'] = self.row['url'] or a['href']
            elif tag == 'h3':
                self.field = 'title'
            elif tag == 'time':
                self.field = 'date'
                self.row['dates'].append('')

    def handle_data(self, data):
        if self.row is None:
            return
        if self.field == 'date':
            self.row['dates'][-1] += data
        elif self.field:
            self.row[self.field] += data

    def handle_endtag(self, tag):
        if tag in ('h3', 'time'):
            self.field = None
        elif tag == 'article' and self.row is not None:
            if self.row['url'] and self.row['title'].strip() and self.row['dates']:
                self.rows.append(self.row)
            self.row = None


def full_date(text):
    m = re.search(r'(\d{1,2}) (?:de )?([a-z]+) (?:de )?(\d{4})', norm(text))
    return dt.date(int(m[3]), MONTHS[m[2]], int(m[1])).isoformat() if m and m[2] in MONTHS else None


def torrevieja_detail(page):
    rows = lines(page)
    names = [norm(x) for x in rows]

    def after(label):
        # The page repeats some labels, so use the last one that is followed by a value.
        for i in reversed([i for i, n in enumerate(names) if n == label]):
            out = []
            for raw, n in list(zip(rows, names))[i + 1:i + 4]:
                if n in ('direccion', 'contacto', 'horarios', 'tarifas', 'canal de reserva', 'pie de pagina'):
                    break
                out.append(raw)
            if out:
                return ' '.join(out)
        return ''

    fee = norm(after('tarifas'))
    # "Gratuita para menores" is a discount, so only a plain statement counts as free.
    free = bool(re.search(r'\b(actividad|entrada|visita|acceso|evento)( es)? (gratuit[ao]|libre)\b(?! para)', fee))
    address = after('direccion')
    return dict(venue=re.split(r',| \(|\. ', address)[0].strip(' .'), when=times(re.sub(r'(?i)duraci[oó]n.*', '', after('horarios'))),
                free=free, booking=bool(re.search(r'reserva previa|inscripcion previa|con reserva', fee)))


def torrevieja(fetch, today, pause=1):
    rows, seen = [], set()
    for page in range(5):
        parser = TorreviejaList()
        raw = decode(fetch(f'{TORREVIEJA}?page={page}'))
        parser.feed(raw)
        fresh = [r for r in parser.rows if r['url'] not in seen]
        if not page and not fresh:
            raise ValueError('Torrevieja agenda format changed')
        rows += fresh
        seen |= {r['url'] for r in fresh}
        if not fresh or f'page={page + 1}' not in raw:
            break
        time.sleep(pause)
    out = []
    for r in rows[:40]:
        title, start, end = ' '.join(r['title'].split()), full_date(r['dates'][0]), full_date(r['dates'][-1])
        if not start or not end or end < today or umbrella(title):
            continue
        url, info = urllib.parse.urljoin(TORREVIEJA, r['url']), {}
        try:
            time.sleep(pause)
            info = torrevieja_detail(decode(fetch(url)))
        except Exception as e:
            print('Torrevieja detail unavailable:', url, e)
        record = build('torrevieja', 'Torrevieja', url, title, start, end, classify(title, r['kind'], info.get('venue', '')), today, **info)
        record['time'] = single_time(record)
        out.append(record)
    return out


# --- El Campello ------------------------------------------------------------

def loose_dates(text, today):
    """Dates on this agenda carry no year: 'Del 29 al 30 diciembre', '4 diciembre al 10 enero'."""
    n = norm(text)
    found = [(int(d), MONTHS.get(m)) for d, m in re.findall(r'\b(\d{1,2})\b(?: de)?(?: ([a-z]+))?', n)]
    if not found or not found[-1][1]:
        return None
    (d1, m1), (d2, m2) = found[0], found[-1]
    m1 = m1 or m2
    base = dt.date.fromisoformat(today)
    for year in (base.year - 1, base.year, base.year + 1):
        try:
            start, end = dt.date(year, m1, d1), dt.date(year + (m2 < m1), m2, d2)
        except ValueError:
            continue
        if end >= base - dt.timedelta(days=45):
            return start.isoformat(), end.isoformat()
    return None


def campello_blocks(page):
    """Each event is <dd>date</dd><dt>title</dt><dd>photo</dd><dd>text</dd>."""
    parts = re.split(r'(?i)<(dt|dd)\b[^>]*>', page)
    cells = [(parts[i].lower(), lines(re.split(r'(?i)</dl>', parts[i + 1])[0])) for i in range(1, len(parts) - 1, 2)]
    for i, (tag, text) in enumerate(cells):
        if tag != 'dt' or not text or not i or cells[i - 1][0] != 'dd' or not cells[i - 1][1]:
            continue
        body, j = [], i + 1
        while j < len(cells) and cells[j][0] == 'dd' and not (j + 1 < len(cells) and cells[j + 1][0] == 'dt'):
            body += cells[j][1]
            j += 1
        yield cells[i - 1][1][-1], ' '.join(text), body


def campello_facts(body):
    when = venue = price = None
    for line in body:
        n = norm(line)
        if re.search(r'inaugur|inscripci|recogida|invitaciones:', line, re.I):
            continue
        labelled = re.search(r'(?i)\b(?:lugar|salida y meta)\s*:\s*(.+)', line)
        if labelled and not venue:
            venue = labelled[1]
        if not when and re.search(CLOCK, line):
            when = times(line)
            place = line.split('—', 1)[1].strip() if '—' in line else ''
            route = re.match(r'(?i)desde (?:el |la )?(.+?) hasta ', place)
            if not venue and route:
                venue = route[1]
            elif not venue and re.match(r'(?i)(paseo|plaza|parque|casa|sala|teatro|playa|avda|calle) ', place):
                venue = place
        fee = re.search(r'(?i)\bentrada\s*:\s*(\d+(?:[.,]\d+)?\s*€)', line)
        price = price or (fee[1] if fee else None)
    text = norm(' '.join(body))
    free = not price and bool(re.search(r'\b(actividad|entrada|acceso) (gratuit[ao]|libre)\b', text))
    return dict(when=when, venue=(venue or '').strip(' .'), price=price, free=free,
                booking=bool(re.search(r'invitacion previa|inscripciones|reserva previa', text)))


def campello(fetch, today, pause=1):
    out, seen = [], set()
    for page in range(5):
        raw = decode(fetch(CAMPELLO + (f'&offset={page * 10}' if page else '')))
        blocks = list(campello_blocks(raw))
        if not page and not blocks:
            raise ValueError('El Campello agenda format changed')
        for date, title, body in blocks:
            span = loose_dates(date, today)
            if not span or span[1] < today or umbrella(title) or (title, span) in seen:
                continue
            seen.add((title, span))
            facts = campello_facts(body)
            if span[0] != span[1]:
                facts['when'] = None  # the text may hold a different time for each day
            out.append(build('campello', 'El Campello', CAMPELLO_LINK, title, *span, classify(title, '', facts['venue']), today, **facts))
        if f'offset={(page + 1) * 10}' not in raw:
            break
        time.sleep(pause)
    return out


# --- Shared -----------------------------------------------------------------

STOP = set('de del la el los las en y a con por para al un una o su the and enero febrero diciembre 2026 2027 2028 xii xi x villa torrevieja campello'.split())


def words(record):
    return {w for w in norm(record['title']).split() if w not in STOP and len(w) > 1}


def new_only(found, known):
    """Drop activities that an earlier source already lists for the same town and days."""
    out = []
    for r in found:
        def same(k):
            if k['kind'] != 'event' or k['town'] != r['town'] or k['end'] < r['start'] or k['start'] > r['end']:
                return False
            a, b = words(r), words(k)
            return a == b or len(a & b) >= 2
        if not any(same(k) for k in known):
            out.append(r)
    return out
