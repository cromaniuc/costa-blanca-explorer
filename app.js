'use strict';
const ES = document.documentElement.lang === 'es', NL = ES ? 'es-ES' : 'en-GB', tr = (en, es) => ES ? es : en;
const T = {
  events: tr('What’s on', 'Agenda'), explore: tr('Places', 'Lugares'), plan: tr('Plan a day', 'Planifica tu día'), saved: tr('Saved', 'Guardados'),
  all: tr('All', 'Todo'), theatre: tr('Theatre', 'Teatro'), music: tr('Music', 'Música'), festival: tr('Festivals', 'Fiestas'), market: tr('Markets', 'Mercados'), family: tr('Family', 'En familia'), workshop: tr('Workshops', 'Talleres'), visit: tr('Guided visits', 'Visitas guiadas'), experience: tr('Exhibitions', 'Exposiciones'), culture: tr('Culture', 'Cultura'), sports: tr('Sports', 'Deporte'), food: tr('Food', 'Gastronomía'), outdoor: tr('Outdoors', 'Al aire libre'), other: tr('More', 'Más'),
  beach: tr('Beaches', 'Playas'), trail: tr('Trails', 'Senderos'), heritage: tr('Heritage', 'Patrimonio'),
  one: {theatre: tr('Theatre', 'Teatro'), beach: tr('Beach', 'Playa'), trail: tr('Trail', 'Sendero'), festival: tr('Festival', 'Fiesta'), market: tr('Market', 'Mercado'), workshop: tr('Workshop', 'Taller'), visit: tr('Guided visit', 'Visita guiada'), experience: tr('Exhibition', 'Exposición'), other: tr('Event', 'Evento')},
  free: tr('Free', 'Gratis'), book: tr('Book ahead', 'Con reserva'), indoor: tr('Likely indoors', 'Probablemente interior'), until: tr('Until', 'Hasta el'), save: tr('Save', 'Guardar'), isSaved: tr('Saved', 'Guardado'),
  ongoing: tr('Open over a longer period', 'Abierto durante más tiempo'), ongoingd: tr('Opening days are not confirmed. Check before you go.', 'Los días de apertura no están confirmados. Consúltalos antes de ir.'),
  none: tr('Nothing here yet', 'Aún no hay nada'), noned: tr('Try another day, or clear the filters.', 'Prueba otro día o limpia los filtros.'),
  nosaved: tr('Nothing saved', 'Nada guardado'), nosavedd: tr('Save a plan or place and it will be here next time.', 'Guarda un plan o un lugar y lo encontrarás aquí.'),
  clear: tr('Clear filters', 'Limpiar filtros'), more: tr('Show more', 'Ver más'), map: tr('Map', 'Mapa'), listw: tr('List', 'Lista'),
  site: tr('Organizer’s page', 'Web del organizador'), info: tr('Source page', 'Ver la fuente'), dir: tr('Directions', 'Cómo llegar'), cal: tr('Calendar', 'Calendario'),
  error: tr('The plans could not be loaded. Reload the page to try again.', 'No se han podido cargar los planes. Recarga la página para intentarlo de nuevo.')
};
const ICON = {
  theatre: '<path d="M4 5c5 2 11 2 16 0v6c0 5-3.500 8.500-8 9-4.500-.500-8-4-8-9z"/><path d="M8.500 10.500h.01M15.500 10.500h.01M9 14.500c2 1.500 4 1.500 6 0"/>', music: '<path d="M9 18V6l11-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="17.500" cy="16" r="2.500"/>',
  festival: '<path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.600 5.600l2.100 2.100M16.300 16.300l2.100 2.100M18.400 5.600l-2.100 2.100M7.700 16.300l-2.100 2.100"/><circle cx="12" cy="12" r="2.500"/>', market: '<path d="M4 10l1.500-5h13L20 10M4 10a2.700 2.700 0 0 0 5.300 0 2.700 2.700 0 0 0 5.400 0 2.700 2.700 0 0 0 5.300 0M5.500 13v7h13v-7"/>',
  family: '<circle cx="8" cy="7" r="3"/><circle cx="17" cy="11" r="2.200"/><path d="M2.500 20c0-4 2.500-6.500 5.500-6.500s5.500 2.500 5.500 6.500M14.500 16.500c3.500-1.500 6.500.500 6.500 3.500"/>', workshop: '<path d="M4 20l1-4L16 5l3 3L8 19zM14 7l3 3"/>',
  visit: '<path d="M6 21V4M6 5h11l-2.500 3.500L17 12H6"/>', experience: '<rect x="4" y="5" width="16" height="12" rx="1.500"/><path d="M4 14l4-3.500 3.500 3 3-2.500L20 14M9 20.500h6"/>', heritage: '<path d="M4 9.500L12 4l8 5.500zM6 10v7M10 10v7M14 10v7M18 10v7M4 20h16"/>',
  sports: '<circle cx="14.500" cy="4.500" r="1.800"/><path d="M7 10l4-2.500 3 2.500 3.500.500M11.500 8.500L10 14l4 2.500V21M10 14l-1.500 3.500L5 19"/>', food: '<path d="M7 3v7M4.500 3v4.500a2.500 2.500 0 0 0 5 0V3M7 10v11M17 21v-7M17 14c-2 0-3-2-3-5.500S15.500 3 17 3z"/>',
  beach: '<path d="M3 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0M3 14.500c2-2 4-2 6 0s4 2 6 0 4-2 6 0M3 20c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/>', trail: '<path d="M3 19l6-11 4 6 2.500-3.500L21 19z"/>', other: '<path d="M4 6h16v14H4zM4 10.500h16M8 3.500v4M16 3.500v4"/>',
  save: '<path d="M6 3.500h12v17l-6-4.600-6 4.600z"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', clock: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>', pin: '<path d="M12 21s7-6.200 7-11.500a7 7 0 0 0-14 0C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.400"/>', tag: '<path d="M4 4h8l8 8-8 8-8-8z"/><path d="M8.500 8.500h.01"/>', route: '<path d="M4 20L20 4M11 4h9v9"/>'
};
ICON.culture = ICON.experience; ICON.outdoor = ICON.trail;
const SOURCE = {ivc: 'Institut Valencià de Cultura', agenda_rss: 'Agenda Cultural de Alicante', heritage: 'Generalitat Valenciana', trails: 'Generalitat Valenciana', beaches: 'Generalitat Valenciana', 'Benidorm City Council': 'Ayuntamiento de Benidorm', 'Calpe Tourist Information': 'Ayuntamiento de Calpe'};

/* Helpers */
const $ = id => document.getElementById(id);
const norm = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const num = n => n.toLocaleString(NL), upper = s => s[0].toUpperCase() + s.slice(1);
function el(tag, props = {}, ...kids) { const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) k in e && k !== 'list' ? e[k] = v : e.setAttribute(k, v); e.append(...kids.filter(k => k !== null && k !== undefined && k !== '')); return e; }
function icon(name) { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('class', 'i'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = ICON[name] || ICON.other; return s; }
const safe = u => { try { const x = new URL(u); return ['http:', 'https:'].includes(x.protocol) ? x.href : '#'; } catch { return '#'; } };
const out = (href, cls, ...kids) => el('a', {href: safe(href), className: cls, target: '_blank', rel: 'noopener noreferrer'}, ...kids);
const option = (v, t) => el('option', {value: v, textContent: t});

/* Dates follow Alicante's calendar day, whatever the visitor's time zone. */
const today = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Madrid'}).format(new Date()), FAR = '9999-12-31';
const noon = s => new Date(s + 'T12:00:00Z'), shift = (s, n) => { const d = noon(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const date = (s, o) => new Intl.DateTimeFormat(NL, {timeZone: 'UTC', ...o}).format(noon(s));
const short = s => date(s, {day: 'numeric', month: 'short', ...(s.slice(0, 4) !== today.slice(0, 4) && {year: 'numeric'})}), long = s => upper(date(s, {weekday: 'long', day: 'numeric', month: 'long'}));
const wd = noon(today).getUTCDay(), sat = wd === 0 ? today : shift(today, 6 - wd), sun = wd === 0 ? today : shift(sat, 1);
const span = () => day === 'weekend' ? [sat, sun] : day === 'all' ? [today, FAR] : [day, day];
const runs = (r, a, b) => r.end >= a && r.start <= b && (!r.days || r.days.some(d => d >= a && d <= b));
const isLong = r => !!r.program || !r.days && (noon(r.end) - noon(r.start)) / 864e5 > 10;
const first = (r, a) => r.days ? r.days.find(d => d >= a) || r.end : r.start > a ? r.start : a;
const slots = r => String(r.time || '').split(' / ').filter(Boolean), clock = r => (slots[0] || '99').padStart(5, '0');

function title(r) {
  if (!ES && r.title_en) return r.title_en;
  let s = r.title.replace(/\s+/g, ' ').replace(/\s+-\s+(lunes|martes|miércoles|jueves|viernes|sábado|domingo)\s+\d.*$/i, '').trim();
  if (/^[“"][^“”"]*[”"]$/.test(s)) s = s.slice(1, -1);
  const l = s.replace(/[^\p{L}]/gu, '');
  if (l.length > 5 && l === l.toUpperCase()) {
    s = s.toLowerCase().replace(/(^|[:.]\s+)(\p{L})/gu, (m, a, b) => a + b.toUpperCase());
    for (const w of ['Calp', 'Navidad', 'La Merced', 'Baños de la Reina', ...Object.keys(data.towns)]) s = s.replace(new RegExp(`(?<!\\p{L})${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?!\\p{L})`, 'giu'), w);
  }
  return s;
}
const venue = r => { const v = String(r.venue || '').replace(/\s*\([^)]*\)\s*$/, '').split(/\. |, (?=C\/|Calle|Carrer|Av)/)[0].replace(/\s+/g, ' ').trim(); return norm(v) === norm(r.town) || /varias localizaciones|consulta la direcci/i.test(v) ? '' : v; };
function km(a, b) { if (!a || !b) return null; const q = d => d * Math.PI / 180, x = Math.sin(q(a[0] - b[0]) / 2) ** 2 + Math.cos(q(a[0])) * Math.cos(q(b[0])) * Math.sin(q(a[1] - b[1]) / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); }
const kind = r => r.kind === 'event' ? r.category : r.kind, kindName = r => T.one[kind(r)] || T[kind(r)] || T.other;
function when(r) { if (r.days) return r.days.filter(d => d >= today).slice(0, 5).map(short).join(', '); return r.start === r.end ? long(r.start) : r.start <= today ? `${T.until} ${short(r.end)}` : `${short(r.start)} – ${short(r.end)}`; }

/* State */
const PAGE = 40, CATS = ['theatre', 'music', 'family', 'festival', 'market', 'experience', 'culture', 'workshop', 'visit', 'sports', 'food', 'outdoor', 'other'];
let data = null, mode = 'events', day = 'weekend', cat = 'all', limit = PAGE, rows = [], sky = null, ask = 0;
let saved = new Set(); try { saved = new Set(JSON.parse(localStorage.getItem('cb-saved-v1') || '[]')); } catch {}

function base() {
  const q = norm($('search').value.trim()), town = $('town').value, set = $('setting').value, free = $('price').value === 'free', [a, b] = span();
  const from = data.towns[$('origin').value], max = +$('radius').value, d = $('planDate').value || today, like = $('interest').value;
  return data.records.filter(r => {
    const ev = r.kind === 'event';
    if (mode === 'events' && (!ev || !runs(r, a, b)) || mode === 'explore' && ev || mode === 'saved' && !saved.has(r.id)) return false;
    if (mode === 'plan') {
      if (r.kind === 'heritage' || ev && !runs(r, d, d)) return false;
      const far = km(from, r.coord); if (far === null || far > max) return false;
      if (like !== 'all' && !(like === 'outdoor' ? r.setting === 'outdoor' : like === 'family' ? ['family', 'workshop', 'experience', 'festival'].includes(r.category) : like === 'beach' ? r.kind === 'beach' : ['theatre', 'music', 'culture', 'visit', 'experience'].includes(r.category))) return false;
      return true;
    }
    if (town !== 'all' && r.town !== town || set !== 'all' && r.setting !== set || free && r.free !== true) return false;
    return !q || norm([r.title, r.title_en, r.town, r.venue, r.code, r.municipalities, r.heritage_type, kindName(r)].join(' ')).includes(q);
  });
}
function order(list) {
  const name = (x, y) => title(x).localeCompare(title(y), NL);
  if ($('sort').value === 'name' && mode !== 'plan') return list.sort(name);
  if (mode === 'plan') { const from = data.towns[$('origin').value], wet = sky && (sky.rain >= 45 || sky.mm > 2), s = r => (wet ? {indoor: -60, outdoor: 50}[r.setting] || 0 : 0) - (r.kind === 'event' ? isLong(r) ? 6 : 14 : 0) + (km(from, r.coord) || 0); return list.sort((x, y) => s(x) - s(y) || name(x, y)); }
  const k = {event: 0, beach: 1, trail: 2, heritage: 3}, a = span()[0], key = r => r.kind === 'event' ? first(r, a) + clock(r) : '';
  return list.sort((x, y) => k[x.kind] - k[y.kind] || key(x).localeCompare(key(y)) || name(x, y));
}

/* Rows */
function toggle(r) { saved.has(r.id) ? saved.delete(r.id) : saved.add(r.id); try { localStorage.setItem('cb-saved-v1', JSON.stringify([...saved])); } catch {} document.querySelectorAll(`[data-save="${r.id}"]`).forEach(b => b.setAttribute('aria-pressed', saved.has(r.id))); if (mode === 'saved' && !$('sheet').open) render(); }
function row(r, dated) {
  const ev = r.kind === 'event', side = el('div', {className: 'side'}), s = slots(r), t = (s[0] || '').split('–');
  if (dated && s.length) { side.append(t[0]); if (s.length > 1) side.append(el('small', {textContent: '+' + (s.length - 1)})); else if (t[1]) side.append(el('small', {textContent: '– ' + t[1]})); }
  else if (ev && !dated) { const past = !r.days && r.start !== r.end && r.start <= today; side.append(past ? el('small', {textContent: T.until}) : '', el('small', {textContent: past ? short(r.end) : r.start === r.end ? short(r.start) : when(r)})); }
  else if (r.kind === 'trail') side.append(num(Math.round(r.length / 100) / 10) + ' km');
  if (r.free) side.append(el('small', {className: 'free', textContent: T.free}));
  if (mode === 'plan') { const d = Math.round(km(data.towns[$('origin').value], r.coord)); side.replaceChildren(d ? d + ' km' : tr('In town', 'Aquí'), dated && s.length ? el('small', {textContent: t[0]}) : ''); }
  const btn = el('button', {type: 'button', className: 'open', textContent: title(r)}); if (!ES && !r.title_en) btn.lang = 'es';
  btn.addEventListener('click', () => detail(r));
  const mark = el('button', {type: 'button', className: 'save', 'aria-label': `${T.save}: ${title(r)}`, 'aria-pressed': saved.has(r.id), 'data-save': r.id}, icon('save')); mark.addEventListener('click', () => toggle(r));
  const x = el('article', {className: 'row c-' + kind(r)}, el('div', {className: 'tile'}, icon(kind(r))), el('div', {}, el('h3', {}, btn), el('p', {className: 'sub', textContent: [venue(r), r.town].filter(Boolean).join(', ') || r.heritage_type || ''})), side, mark);
  if (r.coord) { const k = r.coord.join(); x.addEventListener('pointerenter', () => pins.get(k)?.classList.add('on')); x.addEventListener('pointerleave', () => pins.get(k)?.classList.remove('on')); }
  return x;
}
const section = (h, list, dated, note) => el('section', {className: 'sec'}, h ? el('h2', {textContent: h}) : '', note ? el('p', {textContent: note}) : '', ...list.map(r => row(r, dated)));

/* Sheets */
const sheet = $('sheet');
function show(...kids) { sheet.replaceChildren(el('div', {className: 'sheet'}, ...kids)); if (!sheet.open) sheet.showModal(); sheet.scrollTop = 0; }
const closer = () => { const b = el('button', {type: 'button', className: 'x', 'aria-label': tr('Close', 'Cerrar')}, icon('x')); b.addEventListener('click', () => sheet.close()); return b; };
for (const d of document.querySelectorAll('dialog')) d.addEventListener('click', e => { if (e.target === d) d.close(); });
sheet.addEventListener('close', () => { if (mode === 'saved') render(); });
const fact = (i, a, b) => el('div', {}, icon(i), el('div', {}, el('dt', {textContent: a}), b ? el('dd', {textContent: b}) : ''));
function ics(r) {
  const d = first(r, mode === 'plan' ? $('planDate').value : span()[0]), [a, b] = (slots(r)[0] || '').split('–'), z = s => s.replace(/[-:]/g, ''), esc = s => s.replace(/[\\,;]/g, '\\$&');
  const start = a ? `DTSTART;TZID=Europe/Madrid:${z(d)}T${z(a.padStart(5, '0'))}00` : `DTSTART;VALUE=DATE:${z(d)}`, end = a && b ? `DTEND;TZID=Europe/Madrid:${z(b < a ? shift(d, 1) : d)}T${z(b)}00\r\n` : '';
  const text = `BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Costa Blanca Explorer//EN\r\nBEGIN:VEVENT\r\nUID:${r.id}-${d}@costa-blanca-explorer\r\nDTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, '')}\r\n${start}\r\n${end}SUMMARY:${esc(title(r))}\r\nLOCATION:${esc([venue(r), r.town].filter(Boolean).join(', '))}\r\nURL:${r.url}\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n`;
  const u = URL.createObjectURL(new Blob([text], {type: 'text/calendar'})); el('a', {href: u, download: 'plan.ics'}).click(); setTimeout(() => URL.revokeObjectURL(u), 5000);
}
function detail(r) {
  const ev = r.kind === 'event', f = el('dl', {className: 'facts'});
  if (ev) f.append(fact('clock', when(r), slots(r).join(', ')));
  f.append(fact('pin', venue(r) || r.town, venue(r) ? r.town : r.municipalities && r.municipalities !== r.town ? r.municipalities : ''));
  if (r.kind === 'trail') f.append(fact('trail', `${num(Math.round(r.length / 100) / 10)} km${r.duration ? ', ' + r.duration : ''}`, [r.code, r.difficulty && tr('Difficulty: ', 'Dificultad: ') + (ES ? r.difficulty.toLowerCase() : {Baja: 'easy', Media: 'moderate', Alta: 'hard'}[r.difficulty] || r.difficulty)].filter(Boolean).join('. ')));
  if (r.heritage_type) f.append(fact('heritage', r.heritage_type, tr('It may be private or closed to visitors.', 'Puede ser privado o no visitable.')));
  const cost = [r.free ? T.free : r.price, r.booking && T.book].filter(Boolean).join(', '), note = ES ? r.note_es || r.note : r.note;
  if (cost) f.append(fact('tag', cost, ''));
  const maps = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(r.precision === 'registered' ? r.coord.join() : [venue(r) || title(r), r.town, 'Alicante'].join(', '));
  const mark = el('button', {type: 'button', className: 'btn', 'data-save': r.id, 'aria-pressed': saved.has(r.id)}), label = () => mark.replaceChildren(icon('save'), saved.has(r.id) ? T.isSaved : T.save); label(); mark.addEventListener('click', () => { toggle(r); label(); });
  const acts = el('div', {className: 'acts'}, out(r.url, 'btn main', ev ? T.site : T.info, icon('route')), out(maps, 'btn', T.dir), mark);
  if (ev && !isLong(r)) { const c = el('button', {type: 'button', className: 'btn', textContent: T.cal}); c.addEventListener('click', () => ics(r)); acts.append(c); } else acts.style.gridTemplateColumns = 'repeat(2,minmax(0,1fr))';
  show(el('div', {className: 'top c-' + kind(r)}, el('div', {className: 'tile'}, icon(kind(r))), closer()), el('h2', {textContent: title(r), ...(!ES && !r.title_en && {lang: 'es'})}), f, note ? el('p', {className: 'credit', textContent: note}) : '', ev && isLong(r) ? el('p', {className: 'credit', textContent: T.ongoingd}) : '', acts, el('p', {className: 'credit', textContent: `${tr('Source', 'Fuente')}: ${SOURCE[r.source] || r.source}. ${tr('Updated', 'Actualizado el')} ${short(data.updated)}.`}));
}
function place(list) { show(el('div', {className: 'top'}, el('h2', {textContent: list[0].town}), closer()), section('', list.slice(0, 40), mode === 'events' && day !== 'all')); }

/* Render */
function rail(box, items) {
  const had = box.contains(document.activeElement) && document.activeElement.dataset.k, left = box.scrollLeft;
  box.replaceChildren(...items.map(([k, cls, on, pick, ...kids]) => { const b = el('button', {type: 'button', className: cls, 'aria-pressed': on, 'data-k': k}, ...kids); b.addEventListener('click', () => { pick(); limit = PAGE; render(); if (scrollY > 240) scrollTo({top: 0, behavior: 'smooth'}); }); return b; }));
  box.scrollLeft = left; if (had) box.querySelector(`[data-k="${CSS.escape(had)}"]`)?.focus({preventScroll: true});
}
function days() {
  const evs = data.records.filter(r => r.kind === 'event' && !isLong(r)), d = [...Array(28)].map((_, i) => shift(today, i));
  const pick = k => () => { day = k; };
  rail($('days'), [['weekend', 'day wide', day === 'weekend', pick('weekend'), el('small', {textContent: sat === sun ? date(sat, {day: 'numeric', month: 'short'}) : `${date(sat, {day: 'numeric'})}–${date(sun, {day: 'numeric', month: 'short'})}`}), el('b', {textContent: tr('Weekend', 'Finde')})],
    ...d.map(k => [k, 'day' + (evs.some(r => runs(r, k, k)) ? '' : ' none'), day === k, pick(k), el('small', {textContent: k === today ? tr('Today', 'Hoy') : noon(k).getUTCDate() === 1 ? date(k, {month: 'short'}) : date(k, {weekday: 'short'})}), el('b', {textContent: String(noon(k).getUTCDate())})]),
    ['all', 'day wide', day === 'all', pick('all'), el('small', {textContent: tr('Later', 'Después')}), el('b', {textContent: tr('All dates', 'Todo')})]]);
}
function render() {
  if (!data) return;
  const pool = base(), ev = mode === 'events', keys = (ev ? CATS : mode === 'explore' ? ['beach', 'trail', 'heritage'] : []).filter(k => k === cat || pool.some(r => kind(r) === k));
  $('days').hidden = !ev; if (ev) days();
  $('cats').hidden = keys.length < 2 && cat === 'all'; rail($('cats'), [['all', 'chip', cat === 'all', () => { cat = 'all'; }, T.all], ...keys.map(k => [k, 'chip', cat === k, () => { cat = k; }, T[k]])]);
  $('stick').hidden = !ev && mode !== 'explore';
  rows = order(pool.filter(r => cat === 'all' || kind(r) === cat));
  const [a, b] = span(), n = rows.length;
  $('title').textContent = !ev ? T[mode] : day === 'weekend' ? tr('This weekend', 'Este fin de semana') : day === 'all' ? tr('Coming up', 'Próximamente') : day === today ? tr('Today', 'Hoy') : long(day);
  $('intro').textContent = ev ? `${num(n)} ${n === 1 ? 'plan' : tr('plans', 'planes')} ${tr('in Alicante and the Costa Blanca', 'en Alicante y la Costa Blanca')}` : mode === 'explore' ? tr('Beaches, walking routes and heritage sites', 'Playas, senderos y patrimonio') : mode === 'plan' ? tr('What’s near you on the day you choose', 'Qué hay cerca el día que elijas') : tr('Kept in this browser', 'Guardado en este navegador');
  const active = ['town', 'setting', 'price'].filter(i => $(i).value !== 'all').length + ($('sort').value !== 'best'); $('badge').hidden = !active; $('badge').textContent = active;

  const res = $('results'); let left = false; res.replaceChildren();
  if (!n) { const c = el('button', {type: 'button', className: 'btn', textContent: T.clear}); c.addEventListener('click', clear); res.append(el('div', {className: 'empty'}, el('h2', {textContent: mode === 'saved' ? T.nosaved : T.none}), el('p', {textContent: mode === 'saved' ? T.nosavedd : T.noned}), mode === 'events' || mode === 'explore' ? c : '')); }
  else if (ev && $('sort').value !== 'name') {
    const dated = rows.filter(r => !isLong(r)), longer = rows.filter(isLong), by = new Map(), put = (d, r) => by.set(d, [...by.get(d) || [], r]);
    for (const r of dated.slice(0, limit)) if (day === 'weekend' && a !== b) { for (const d of [a, b]) if (runs(r, d, d)) put(d, r); } else put(first(r, a), r);
    for (const d of [...by.keys()].sort()) res.append(section(by.size > 1 || day === 'weekend' || day === 'all' ? long(d) : '', by.get(d).sort((x, y) => clock(x).localeCompare(clock(y))), true));
    left = dated.length > limit; if (longer.length && !left) res.append(section(T.ongoing, longer, false, T.ongoingd));
  } else { res.append(section('', rows.slice(0, limit), mode === 'plan')); left = n > limit; }
  if (left) { const m = el('button', {type: 'button', className: 'btn more', textContent: T.more}); m.addEventListener('click', () => { limit += PAGE; render(); }); res.append(m); }
  draw();
}
function clear() { $('search').value = ''; for (const i of ['town', 'setting', 'price']) $(i).value = 'all'; $('sort').value = 'best'; cat = 'all'; limit = PAGE; render(); }
function go() {
  const m = location.hash.slice(1); mode = ['events', 'explore', 'plan', 'saved'].includes(m) ? m : 'events'; day = 'weekend'; sky = null; ask++;
  $('find').hidden = mode === 'plan' || mode === 'saved'; $('plan').hidden = mode !== 'plan'; $('weather').hidden = true;
  $('priceField').hidden = $('settingField').hidden = mode !== 'events';
  const towns = [...new Set(data.records.filter(r => r.town && (mode === 'events' ? r.kind === 'event' && r.end >= today : r.kind !== 'event')).map(r => r.town))].sort((x, y) => x.localeCompare(y, NL)); $('town').replaceChildren(option('all', tr('All towns', 'Todos los municipios')), ...towns.map(t => option(t, t)));
  document.querySelectorAll('.nav a').forEach(x => x.hash === '#' + mode ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current'));
  clear(); scrollTo(0, 0); if (mode === 'plan') weather();
}

/* Map: Leaflet loads when the map is first visible. */
const pins = new Map(), wide = matchMedia('(min-width:1000px)'); let lib = null, map = null, layer = null;
const load = () => lib ||= new Promise((ok, no) => { document.head.prepend(el('link', {rel: 'stylesheet', href: 'leaflet.css'})); const s = el('script', {src: 'leaflet.js'}); s.onload = ok; s.onerror = no; document.head.append(s); });
async function draw() {
  if (!wide.matches && !$('pane').classList.contains('show')) return;
  try { await load(); } catch { lib = null; return; }
  if (!map) { map = L.map('map', {scrollWheelZoom: wide.matches, zoomControl: false, preferCanvas: true, zoomSnap: 1}).setView([38.45, -.4], 9); L.control.zoom({position: 'topright'}).addTo(map); L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom: 18, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map); layer = L.layerGroup().addTo(map); }
  map.invalidateSize(); layer.clearLayers(); pins.clear(); const at = new Map();
  for (const r of rows) if (r.coord) { const k = r.coord.join(); at.has(k) ? at.get(k).push(r) : at.set(k, [r]); }
  const many = at.size > 60;
  for (const [k, l] of at) {
    if (many) { L.circleMarker(l[0].coord, {radius: l.length > 1 ? Math.min(14, 6 + Math.log2(l.length) * 1.4) : 5, weight: 1.5, color: '#fff', fillColor: '#0a5cff', fillOpacity: .9}).on('click', () => l.length > 1 ? place(l) : detail(l[0])).addTo(layer); continue; }
    const p = el('button', {type: 'button', className: 'pin'}, l[0].town, el('span', {textContent: num(l.length)})); p.addEventListener('click', e => { e.stopPropagation(); l.length > 1 ? place(l) : detail(l[0]); }); L.DomEvent.disableClickPropagation(p);
    const m = L.marker(l[0].coord, {icon: L.divIcon({className: 'pinbox', html: p}), keyboard: false, riseOnHover: true}).addTo(layer); pins.set(k, p); m.setZIndexOffset(l.length * 10);
  }
  const c = [...at.values()].map(l => l[0].coord); if (c.length) map.fitBounds(c, {padding: wide.matches ? [70, 60] : [56, 90], maxZoom: 11, animate: false});
}
$('fab').addEventListener('click', () => { const on = $('pane').classList.toggle('show'); document.body.style.overflow = on ? 'hidden' : ''; $('fabLabel').textContent = on ? T.listw : T.map; $('fab').setAttribute('aria-pressed', on); if (on) draw(); });
wide.addEventListener('change', () => { $('pane').classList.remove('show'); document.body.style.overflow = ''; $('fabLabel').textContent = T.map; draw(); });

/* Weather, refreshed with every planner change */
const cache = new Map();
async function weather() {
  const mine = ++ask, town = $('origin').value, d = $('planDate').value, box = $('weather'), [lat, lon] = data.towns[town]; sky = null;
  try {
    let w = cache.get(town);
    if (!w) { const r = await fetch('https://api.open-meteo.com/v1/forecast?' + new URLSearchParams({latitude: lat, longitude: lon, daily: 'temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum', timezone: 'Europe/Madrid', forecast_days: 7}), {signal: AbortSignal.timeout(10000)}); if (!r.ok) throw 0; w = (await r.json()).daily; cache.set(town, w); }
    if (mine !== ask) return; const i = w.time.indexOf(d); if (i < 0) throw 0;
    sky = {rain: w.precipitation_probability_max[i], mm: w.precipitation_sum[i]}; const wet = sky.rain >= 45 || sky.mm > 2;
    box.replaceChildren(el('b', {textContent: `${Math.round(w.temperature_2m_max[i])}°`}), `${Math.round(w.temperature_2m_min[i])}° ${tr('at night', 'de noche')}, ${sky.rain ?? 0}% ${tr('chance of rain', 'prob. de lluvia')}${wet ? tr('. Indoor plans first', '. Primero planes de interior') : ''}`, out('https://open-meteo.com/', '', 'Open-Meteo')); box.hidden = false; render();
  } catch { if (mine === ask) box.hidden = true; }
}

/* Start */
$('setting').replaceChildren(option('all', tr('Anywhere', 'Cualquiera')), option('indoor', T.indoor), option('outdoor', T.outdoor)); $('price').replaceChildren(option('all', tr('Any price', 'Cualquiera')), option('free', T.free)); $('sort').replaceChildren(option('best', tr('By date', 'Por fecha')), option('name', tr('By name', 'Por nombre')));
const again = () => { limit = PAGE; render(); };
$('search').addEventListener('input', again); for (const i of ['town', 'setting', 'price', 'sort']) $(i).addEventListener('change', again);
for (const i of ['origin', 'radius', 'interest', 'planDate']) $(i).addEventListener('change', () => { sky = null; again(); if (i === 'origin' || i === 'planDate') weather(); });
$('filter').addEventListener('click', () => $('filters').showModal()); $('fclose').addEventListener('click', () => $('filters').close()); $('done').addEventListener('click', () => $('filters').close()); $('reset').addEventListener('click', () => { clear(); $('filters').close(); });
addEventListener('hashchange', () => { if (data && location.hash !== '#results') go(); });
fetch('data.json').then(r => { if (!r.ok) throw 0; return r.json(); }).then(j => {
  data = j; $('origin').replaceChildren(...Object.keys(j.towns).sort((x, y) => x.localeCompare(y, NL)).map(t => option(t, t))); $('origin').value = 'Alicante';
  $('planDate').min = $('planDate').value = today; $('planDate').max = shift(today, 27); $('updated').textContent = `${tr('Updated', 'Actualizado el')} ${short(j.updated)}.`; go();
}).catch(() => $('results').replaceChildren(el('div', {className: 'empty'}, el('p', {textContent: T.error}))));
