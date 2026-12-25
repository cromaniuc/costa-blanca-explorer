'use strict';
const ES = document.documentElement.lang === 'es', NL = ES ? 'es-ES' : 'en-GB';
const tr = (en, es) => ES ? es : en;
const T = {
  events: tr('What’s on', 'Agenda'), explore: tr('Explore', 'Explorar'), plan: tr('Plan my day', 'Planifica tu día'), saved: tr('Saved', 'Guardados'),
  exploredesc: tr('Beaches, official walking routes and registered heritage. Check access and opening hours before you go.', 'Playas, senderos oficiales y patrimonio registrado. Comprueba el acceso y los horarios antes de ir.'),
  plandesc: tr('Pick a starting town and a day to see what is nearby.', 'Elige un municipio y un día para ver qué hay cerca.'),
  saveddesc: tr('Kept in this browser only.', 'Solo se guardan en este navegador.'),
  weekend: tr('This weekend', 'Este fin de semana'), today: tr('Today', 'Hoy'), tomorrow: tr('Tomorrow', 'Mañana'), next7: tr('Next 7 days', 'Próximos 7 días'), allDates: tr('All dates', 'Todas las fechas'),
  h_weekend: tr('What to do this weekend', 'Qué hacer este fin de semana'), h_today: tr('What to do today', 'Qué hacer hoy'), h_tomorrow: tr('What to do tomorrow', 'Qué hacer mañana'), h_next7: tr('What to do this week', 'Qué hacer esta semana'), h_allDates: tr('What’s coming up', 'Próximos planes'),
  discovery: tr('Our picks', 'Recomendados'), market: tr('Markets and fairs', 'Mercados y ferias'), festival: tr('Festivals and traditions', 'Fiestas y tradiciones'), family: tr('Family', 'En familia'), workshop: tr('Workshops and games', 'Talleres y juegos'), visit: tr('Guided visits', 'Visitas guiadas'), experience: tr('Experiences', 'Experiencias'), sports: tr('Sports and walks', 'Deporte y paseos'), food: tr('Food and drink', 'Gastronomía'), shows: tr('Theatre and concerts', 'Teatro y conciertos'), allAgenda: tr('Full agenda', 'Agenda completa'),
  allKinds: tr('All places', 'Todos los lugares'), beach: tr('Beaches', 'Playas'), trail: tr('Trails', 'Senderos'), heritage: tr('Heritage', 'Patrimonio'),
  outdoor: tr('Outdoors', 'Al aire libre'), indoor: tr('Likely indoors', 'Probablemente interior'), unknown: tr('Setting unknown', 'Sin especificar'), music: tr('Music', 'Música'), theatre: tr('Theatre and shows', 'Teatro y espectáculos'), culture: tr('Culture', 'Cultura'), other: tr('Other', 'Otros'),
  towns: tr('All towns', 'Todos los municipios'), anysetting: tr('Indoors or outdoors', 'Interior o exterior'), anyPrice: tr('Any price', 'Cualquier precio'), free: tr('Free', 'Gratis'),
  recommended: tr('Best order', 'Orden recomendado'), name: tr('Name A–Z', 'Nombre A–Z'),
  map: tr('Map', 'Mapa'), hidemap: tr('Hide map', 'Ocultar mapa'), save: tr('Save', 'Guardar'), unsave: tr('Remove from saved', 'Quitar de guardados'),
  booking: tr('Book ahead', 'Con reserva'), also: tr('Also', 'También'), until: tr('Until', 'Hasta el'), seeSite: tr('Check time', 'Ver hora'),
  ongoing: tr('Running over a longer period', 'Abiertos durante más tiempo'),
  ongoingdesc: tr('These have no confirmed opening days in our data. Check with the organizer before you travel.', 'No tenemos confirmados los días de apertura. Consulta al organizador antes de ir.'),
  noresults: tr('No plans match these filters', 'No hay planes con estos filtros'), fallback: tr('Clear the filters, or look at the next seven days.', 'Limpia los filtros o mira los próximos siete días.'),
  nosaved: tr('Nothing saved yet', 'Todavía no hay nada guardado'), savehint: tr('Tap the bookmark next to any plan and it will wait for you here.', 'Toca el marcador junto a cualquier plan y lo encontrarás aquí.'),
  reset: tr('Clear filters', 'Limpiar filtros'), loading: tr('Loading the forecast…', 'Cargando la previsión…'),
  weatherfail: tr('The forecast is unavailable, so results are ordered by distance only.', 'La previsión no está disponible; los resultados se ordenan solo por distancia.'),
  rain: tr('Rain possible, so indoor plans come first', 'Posible lluvia: primero los planes de interior'), dry: tr('No significant rain expected', 'No se espera lluvia significativa'), rainchance: tr('chance of rain', 'prob. de lluvia'),
  km: tr('km away in a straight line', 'km en línea recta'), error: tr('The plans could not be loaded. Reload the page, or use the local calendars listed below.', 'No se han podido cargar los planes. Recarga la página o usa las agendas locales de abajo.'),
  maperror: tr('The map could not be loaded.', 'No se ha podido cargar el mapa.'), updated: tr('Updated', 'Actualizado el'), stale: tr('may be out of date', 'puede estar desactualizado')
};
const SOURCES = {ivc: 'IVC / GVA', alicante: 'Ayuntamiento de Alicante', agenda_rss: 'Agenda Cultural Alicante', tourism: 'Costa Blanca Tourism', heritage: 'Generalitat Valenciana', trails: 'Generalitat Valenciana', beaches: 'Generalitat Valenciana'};
const EVENT_CATS = ['discovery', 'market', 'festival', 'family', 'workshop', 'visit', 'experience', 'sports', 'food', 'shows', 'allAgenda'];
const ICONS = {save: '<path d="M6 3.5h12v17l-6-4.6-6 4.6z"/>'};

const $ = id => document.getElementById(id);
const norm = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const num = n => n.toLocaleString(NL);
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
function icon(name) { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('class', 'i'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = ICONS[name]; return s; }
function link(text, url) { const a = el('a', '', text); try { const u = new URL(url, location.href); a.href = ['https:', 'http:'].includes(u.protocol) ? u.href : '#sources'; } catch { a.href = '#sources'; } a.target = '_blank'; a.rel = 'noopener noreferrer'; return a; }
function option(value, label) { const o = el('option', '', label); o.value = value; return o; }

/* Dates: always Alicante's calendar day, whatever the visitor's time zone. */
const today = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Madrid'}).format(new Date());
const noon = s => new Date(s + 'T12:00:00Z');
const shift = (s, n) => { const d = noon(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const fmt = s => new Intl.DateTimeFormat(NL, {day: 'numeric', month: 'short', year: s.slice(0, 4) !== today.slice(0, 4) ? 'numeric' : undefined, timeZone: 'UTC'}).format(noon(s));
const fmtDay = s => { const x = new Intl.DateTimeFormat(NL, {weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC'}).format(noon(s)); return x[0].toUpperCase() + x.slice(1); };
const FAR = '9999-12-31';
function weekend() { const wd = noon(today).getUTCDay(); const sat = wd === 0 ? today : shift(today, 6 - wd); return [sat, wd === 0 ? today : shift(sat, 1)]; }
function span() { return {today: [today, today], tomorrow: [shift(today, 1), shift(today, 1)], next7: [today, shift(today, 6)], weekend: weekend()}[dateFilter] || [today, FAR]; }
const onDates = (r, from, to) => r.end >= from && r.start <= to && (!r.days || r.days.some(d => d >= from && d <= to));
const firstDay = (r, from) => r.days ? r.days.find(d => d >= from) || r.end : r.start > from ? r.start : from;
const isOngoing = r => !!r.program || (!r.days && (noon(r.end) - noon(r.start)) / 864e5 > 14);
const startTime = r => (String(r.time || '').match(/\d{1,2}:\d{2}/) || ['99:99'])[0].padStart(5, '0');
const isShow = r => ['theatre', 'music'].includes(r.category) || /\b(musical|ballet|concierto|recital|orquesta|mago|kids stories|teatro|espectaculo)\b/.test(norm(r.title));

/* Tidy titles from the feeds for display; the record itself is untouched. */
function titleOf(r) {
  if (!ES && r.title_en) return r.title_en;
  let s = r.title.replace(/\s+/g, ' ').replace(/\s+-\s+(lunes|martes|miércoles|jueves|viernes|sábado|domingo)\s+\d.*$/i, '').trim();
  if (/^[“"][^“”"]*[”"]$/.test(s)) s = s.slice(1, -1);
  const letters = s.replace(/[^\p{L}]/gu, '');
  if (letters.length > 5 && letters === letters.toUpperCase()) {
    s = s.toLowerCase().replace(/(^|[:.]\s+)(\p{L})/gu, (m, a, b) => a + b.toUpperCase());
    for (const w of ['Calp', 'Calpe', 'Navidad', 'La Merced', 'Baños de la Reina', ...Object.keys(data.towns)]) s = s.replace(new RegExp(`(?<!\\p{L})${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?!\\p{L})`, 'giu'), w);
  }
  return s;
}
function sourceOf(r) { const s = SOURCES[r.source] || r.source; return ES ? s.replace(/^(.*) City Council$/, 'Ayuntamiento de $1').replace(/^(.*) Tourist Information$/, 'Turismo de $1').replace('Costa Blanca Tourism', 'Turismo Costa Blanca') : s; }
function distance(a, b) { if (!a || !b) return null; const q = d => d * Math.PI / 180; const x = Math.sin(q(a[0] - b[0]) / 2) ** 2 + Math.cos(q(a[0])) * Math.cos(q(b[0])) * Math.sin(q(a[1] - b[1]) / 2) ** 2; return 12742 * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x)); }
const mapURL = r => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(r.precision === 'registered' && r.coord ? r.coord.join(',') : [r.venue || r.title, r.town, 'Alicante, Spain'].filter(Boolean).join(', '));

/* State */
const PAGE = 24, MODES = ['events', 'explore', 'plan', 'saved'];
let data = null, mode = 'events', dateFilter = 'weekend', cat = 'discovery', limit = PAGE, forecast = null, request = 0;
let map = null, layer = null, mapOn = false, rows = [];
let saved = new Set(); try { saved = new Set(JSON.parse(localStorage.getItem('cb-saved-v1') || '[]')); } catch {}

function inCategory(r, c) {
  if (mode === 'explore') return c === 'allKinds' || r.kind === c;
  if (mode !== 'events' || c === 'allAgenda') return true;
  if (c === 'discovery') return !!r.discovery;
  if (c === 'shows') return isShow(r) && !r.discovery;
  return r.category === c && !!r.discovery;
}
function matchesInterest(r, i) { return i === 'all' || i === r.category || i === 'outdoor' && r.setting === 'outdoor' || i === 'culture' && ['culture', 'visit', 'theatre', 'music'].includes(r.category) || i === 'family' && ['workshop', 'experience'].includes(r.category); }

/* Everything except the category, so that each category can show its count. */
function base() {
  const q = norm($('search').value.trim()), town = $('townFilter').value, setting = $('settingFilter').value, [from, to] = span();
  const origin = data.towns[$('origin').value], radius = +$('radius').value, day = $('planDate').value || today, interest = $('interest').value;
  return data.records.filter(r => {
    const ev = r.kind === 'event';
    if (mode === 'events' && (!ev || !onDates(r, from, to) || $('priceFilter').value === 'free' && r.free !== true)) return false;
    if (mode === 'explore' && ev) return false;
    if (mode === 'saved' && !saved.has(r.id)) return false;
    if (mode === 'plan') {
      if (r.kind === 'heritage' || ev && (!r.discovery || !onDates(r, day, day)) || !matchesInterest(r, interest)) return false;
      const d = distance(origin, r.coord); if (d === null || d > radius) return false;
    }
    if (town !== 'all' && r.town !== town || setting !== 'all' && r.setting !== setting) return false;
    return !q || norm([r.title, r.title_en, r.town, r.venue, r.code, r.municipalities, r.heritage_type, T[r.category]].join(' ')).includes(q);
  });
}
function order(list) {
  const byName = (a, b) => titleOf(a).localeCompare(titleOf(b), NL);
  if ($('sort').value === 'name') return list.sort(byName);
  if (mode === 'plan') {
    const origin = data.towns[$('origin').value], wet = forecast && (forecast.rain >= 45 || forecast.precip > 2);
    const score = r => (wet ? ({indoor: -60, outdoor: 50}[r.setting] || 0) : 0) + (r.kind === 'event' ? (isOngoing(r) ? -6 : -12) : -5) + (distance(origin, r.coord) || 0);
    return list.sort((a, b) => score(a) - score(b) || byName(a, b));
  }
  if (mode === 'explore') { const k = {beach: 0, trail: 1, heritage: 2}; return list.sort((a, b) => k[a.kind] - k[b.kind] || byName(a, b)); }
  const key = r => r.kind === 'event' ? firstDay(r, span()[0]) + startTime(r) : FAR;
  return list.sort((a, b) => key(a).localeCompare(key(b)) || byName(a, b));
}

/* One plan */
function whenText(r) {
  if (r.days) { const d = r.days.filter(x => x >= today); return d.slice(0, 4).map(fmt).join(', ') + (d.length > 4 ? '…' : ''); }
  if (r.start === r.end) return fmt(r.start);
  return r.start <= today ? `${T.until} ${fmt(r.end)}` : `${fmt(r.start)} – ${fmt(r.end)}`;
}
function saveButton(r) {
  const b = el('button', 'save'); b.type = 'button'; b.append(icon('save'));
  const paint = () => { const on = saved.has(r.id); b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', `${T.save}: ${titleOf(r)}`); b.title = on ? T.unsave : T.save; };
  b.addEventListener('click', () => {
    saved.has(r.id) ? saved.delete(r.id) : saved.add(r.id);
    try { localStorage.setItem('cb-saved-v1', JSON.stringify([...saved])); } catch {}
    if (mode === 'saved') render(); else document.querySelectorAll('.save').forEach(x => x.paint());
  });
  b.paint = paint; paint(); return b;
}
function row(r, timed) {
  const ev = r.kind === 'event', x = el('article', 'row k-' + r.category), body = el('div');
  const slots = String(r.time || '').split(' / ').filter(Boolean), [start, end] = (slots[0] || '').split('–');
  if (timed) { const t = el('div', 'time', start || ''); if (end || !start) t.append(el('small', '', end ? tr('to ', 'a ') + end : T.seeSite)); x.append(t); }
  const h = el('h3'), a = link(titleOf(r), r.url); if (!ES && !r.title_en) a.lang = 'es'; h.append(a); body.append(h);
  const where = el('p', 'where'); where.append(el('b', '', r.town)); if (r.venue && norm(r.venue) !== norm(r.town)) where.append(', ' + r.venue.replace(` (${r.town})`, '')); body.append(where);
  const facts = [];
  if (ev) {
    if (!timed) facts.push(whenText(r) + (r.time ? ', ' + r.time : ''));
    else { if (slots.length > 1) facts.push(`${T.also} ${slots.slice(1).join(', ')}`); if (r.start !== r.end && dateFilter !== 'weekend') facts.push(whenText(r)); }
    const note = ES ? r.note_es || r.note : r.note; if (note) facts.push(note);
  } else if (r.kind === 'trail') facts.push([r.code, num(Math.round(r.length / 100) / 10) + ' km', r.duration, r.difficulty && tr('difficulty: ', 'dificultad: ') + (tr({Baja: 'easy', Media: 'moderate', Alta: 'hard'}[r.difficulty], '') || r.difficulty.toLowerCase())].filter(Boolean).join(', '));
  else if (r.kind === 'heritage' && r.heritage_type) facts.push(r.heritage_type);
  if (mode === 'plan') { const d = distance(data.towns[$('origin').value], r.coord); if (d >= 1) facts.push(`${Math.round(d)} ${T.km}`); }
  for (const f of facts) body.append(el('p', 'info', f));
  const tags = el('div', 'tagline'); tags.append(el('span', 'kind', T[r.kind === 'trail' ? 'trail' : r.category] || r.category));
  if (r.booking) tags.append(el('span', 'flag', T.booking));
  if (r.free) tags.append(el('span', 'flag', T.free)); else if (r.price) tags.append(el('span', '', r.price));
  tags.append(link(sourceOf(r), r.url), link(T.map, mapURL(r))); body.append(tags);
  x.append(body, saveButton(r)); return x;
}

/* Rendering */
function buttons(id, keys, selected, pick, counts) {
  const box = $(id), left = box.scrollLeft, focus = document.activeElement?.dataset?.key, had = box.contains(document.activeElement);
  box.hidden = !keys.length;
  box.replaceChildren(...keys.map(k => { const b = el('button', '', T[k]); b.type = 'button'; b.dataset.key = k; b.setAttribute('aria-pressed', k === selected); if (counts) b.append(el('span', '', num(counts[k]))); b.addEventListener('click', () => pick(k)); return b; }));
  box.scrollLeft = left; if (had) box.querySelector(`[data-key="${focus}"]`)?.focus({preventScroll: true});
}
function grid(list, cls = 'grid') { const g = el('div', cls); g.append(...list.map(r => row(r, false))); return g; }
function group(title, list) { const s = el('section', 'group'), h = el('h2', '', title); h.append(' ', el('small', '', num(list.length) + ' ' + (list.length === 1 ? 'plan' : tr('plans', 'planes')))); s.append(h, ...list.map(r => row(r, true))); return s; }

function render() {
  if (!data) return;
  const pool = base(), keys = mode === 'events' ? EVENT_CATS : mode === 'explore' ? ['allKinds', 'beach', 'trail', 'heritage'] : [];
  const counts = Object.fromEntries(keys.map(k => [k, pool.filter(r => inCategory(r, k)).length]));
  buttons('dateTabs', mode === 'events' ? ['weekend', 'today', 'tomorrow', 'next7', 'allDates'] : [], dateFilter, k => { dateFilter = k; limit = PAGE; render(); });
  buttons('categoryTabs', keys.filter(k => counts[k] || k === cat || k === keys[0]), cat, k => { cat = k; limit = PAGE; render(); }, counts);
  rows = order(pool.filter(r => inCategory(r, cat)));

  const [from, to] = span(), towns = new Set(rows.map(r => r.town)).size;
  $('title').textContent = mode === 'events' ? T['h_' + dateFilter] : T[mode];
  $('intro').textContent = mode !== 'events' ? T[mode + 'desc'] : !rows.length ? '' : (to === FAR ? '' : (from === to ? fmtDay(from) : new Intl.DateTimeFormat(NL, {day: 'numeric', month: 'long', timeZone: 'UTC'}).formatRange(noon(from), noon(to))) + ': ') + tr(`${rows.length} ${rows.length === 1 ? 'plan' : 'plans'} in ${towns} ${towns === 1 ? 'town' : 'towns'} across Alicante province.`, `${rows.length} ${rows.length === 1 ? 'plan' : 'planes'} en ${towns} ${towns === 1 ? 'municipio' : 'municipios'} de la provincia de Alicante.`);
  $('resultCount').textContent = `${num(rows.length)} ${mode === 'events' ? (rows.length === 1 ? 'plan' : tr('plans', 'planes')) : (rows.length === 1 ? tr('result', 'resultado') : tr('results', 'resultados'))}`;
  $('priceNote').hidden = mode !== 'events';
  $('reset').hidden = !(cat !== keys[0] && keys.length || $('search').value || ['townFilter', 'settingFilter', 'priceFilter'].some(i => $(i).value !== 'all') || $('sort').value !== 'recommended');

  const out = $('results'); let hidden = false; out.replaceChildren();
  if (!rows.length) {
    const box = el('div', 'wrap'), e = el('div', 'empty'); e.append(el('h2', '', mode === 'saved' ? T.nosaved : T.noresults), el('p', '', mode === 'saved' ? T.savehint : T.fallback)); box.append(e); out.append(box);
  } else if (mode === 'events' && $('sort').value !== 'name') {
    const dated = rows.filter(r => !isOngoing(r)), ongoing = rows.filter(isOngoing), days = new Map();
    const each = from !== to && to === shift(from, 1); // a weekend shows a plan on both of its days
    const put = (d, r) => { if (!days.has(d)) days.set(d, []); days.get(d).push(r); };
    const shown = to === FAR ? dated.slice(0, limit) : dated; hidden = shown.length < dated.length;
    for (const r of shown) if (each) { for (const d of [from, to]) if (onDates(r, d, d)) put(d, r); } else put(firstDay(r, from), r);
    if (days.size) {
      const box = el('div', 'wrap'), g = el('div', 'days' + (days.size === 1 ? ' single' : ''));
      for (const d of [...days.keys()].sort()) g.append(group(fmtDay(d), days.get(d).sort((a, b) => startTime(a).localeCompare(startTime(b)))));
      box.append(g); out.append(box);
    }
    if (ongoing.length && !hidden) { const band = el('section', 'band'), box = el('div', 'wrap'); box.append(el('h2', '', T.ongoing), el('p', '', T.ongoingdesc), grid(ongoing)); band.append(box); out.append(band); }
  } else { const box = el('div', 'wrap'); box.append(grid(rows.slice(0, limit), 'grid plain')); out.append(box); hidden = rows.length > limit; }
  $('more').parentNode.hidden = !hidden;
  if (mapOn) drawMap();
}

function setMode(m) {
  mode = m; cat = m === 'explore' ? 'allKinds' : 'discovery'; dateFilter = 'weekend'; limit = PAGE; forecast = null; request++;
  $('search').value = ''; for (const i of ['settingFilter', 'priceFilter', 'townFilter']) $(i).value = 'all'; $('sort').value = 'recommended';
  const towns = [...new Set(data.records.filter(r => r.town && (m === 'events' ? r.kind === 'event' && r.end >= today : m !== 'explore' || r.kind !== 'event')).map(r => r.town))].sort((a, b) => a.localeCompare(b, NL));
  $('townFilter').replaceChildren(option('all', T.towns), ...towns.map(x => option(x, x)));
  document.querySelectorAll('.nav a').forEach(a => a.hash === '#' + m ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  $('hero').classList.toggle('compact', m !== 'events'); $('planner').hidden = m !== 'plan'; $('finder').hidden = m === 'plan'; $('priceFilter').hidden = m !== 'events'; $('weather').hidden = true;
  render();
}
function route(first) { const m = location.hash.slice(1); if (MODES.includes(m) || first) { setMode(MODES.includes(m) ? m : 'events'); if (!first) window.scrollTo({top: 0, behavior: 'instant'}); } }

/* Map: Leaflet is only downloaded when someone opens it. */
let leaflet = null;
function loadLeaflet() { return leaflet ||= new Promise((ok, fail) => { const c = el('link'); c.rel = 'stylesheet'; c.href = 'leaflet.css'; document.head.prepend(c); const s = el('script'); s.src = 'leaflet.js'; s.onload = ok; s.onerror = () => { leaflet = null; fail(); }; document.head.append(s); }); }
async function drawMap() {
  try { await loadLeaflet(); } catch { $('map').textContent = T.maperror; return; }
  if (!mapOn) return;
  if (!map) { map = L.map('map', {scrollWheelZoom: false}).setView([38.49, -.43], 9); L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'}).addTo(map); layer = L.layerGroup().addTo(map); }
  layer.clearLayers(); const spots = new Map();
  for (const r of rows) if (r.coord) { const k = r.coord.join(','); if (!spots.has(k)) spots.set(k, []); spots.get(k).push(r); }
  for (const list of spots.values()) {
    const p = el('div'); p.append(el('h3', '', list.length > 1 ? `${list[0].town}: ${list.length}` : list[0].town));
    for (const r of list.slice(0, 6)) { const line = el('p'); line.append(link(titleOf(r), r.url)); p.append(line); }
    if (list.length > 6) p.append(el('small', '', `+${list.length - 6}`));
    L.circleMarker(list[0].coord, {radius: list.length > 1 ? Math.min(18, 8 + Math.log2(list.length) * 2) : 7, color: '#fff', weight: 2, fillColor: '#cf2f25', fillOpacity: 1}).bindPopup(p).addTo(layer);
  }
  map.invalidateSize(); const c = [...spots.values()].map(l => l[0].coord); if (c.length) map.fitBounds(c, {padding: [30, 30], maxZoom: 14});
}

/* Planner weather */
const cache = new Map();
async function weather() {
  const mine = ++request, town = $('origin').value, day = $('planDate').value, [lat, lon] = data.towns[town], box = $('weather');
  box.hidden = false; box.textContent = T.loading;
  try {
    let d = cache.get(town);
    if (!d) { const p = new URLSearchParams({latitude: lat, longitude: lon, daily: 'temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum', timezone: 'Europe/Madrid', forecast_days: 7}); const res = await fetch('https://api.open-meteo.com/v1/forecast?' + p, {signal: AbortSignal.timeout(12000)}); if (!res.ok) throw 0; d = (await res.json()).daily; cache.set(town, d); }
    if (mine !== request) return;
    const i = d.time.indexOf(day); if (i < 0) throw 0;
    forecast = {rain: d.precipitation_probability_max[i], precip: d.precipitation_sum[i]};
    box.replaceChildren(el('strong', '', `${Math.round(d.temperature_2m_max[i])}° / ${Math.round(d.temperature_2m_min[i])}°`), el('span', '', `${town}, ${fmt(day)}: ${forecast.rain ?? '–'}% ${T.rainchance}`), el('span', '', forecast.rain >= 45 || forecast.precip > 2 ? T.rain : T.dry), link('Open-Meteo', 'https://open-meteo.com/'));
    render();
  } catch { if (mine === request) box.textContent = T.weatherfail; }
}

/* Start */
$('settingFilter').replaceChildren(option('all', T.anysetting), ...['indoor', 'outdoor', 'unknown'].map(k => option(k, T[k])));
$('priceFilter').replaceChildren(option('all', T.anyPrice), option('free', T.free));
$('sort').replaceChildren(...['recommended', 'name'].map(k => option(k, T[k])));
const again = () => { limit = PAGE; render(); };
$('search').addEventListener('input', again);
for (const i of ['townFilter', 'settingFilter', 'priceFilter', 'sort']) $(i).addEventListener('change', again);
for (const i of ['origin', 'radius', 'interest', 'planDate']) $(i).addEventListener('change', () => { forecast = null; request++; $('weather').hidden = true; again(); });
$('makePlan').addEventListener('click', () => { if (data) weather(); });
$('reset').addEventListener('click', () => { const d = dateFilter; setMode(mode); dateFilter = d; render(); });
$('more').addEventListener('click', () => { limit += PAGE; render(); });
$('filterToggle').addEventListener('click', e => { const on = $('moreFilters').classList.toggle('open'); e.currentTarget.setAttribute('aria-expanded', on); });
$('mapToggle').addEventListener('click', e => { mapOn = !mapOn; $('mapPanel').hidden = !mapOn; e.currentTarget.setAttribute('aria-pressed', mapOn); $('mapLabel').textContent = mapOn ? T.hidemap : T.map; if (mapOn) drawMap(); });
addEventListener('hashchange', () => { if (data) route(false); });
fetch('data.json').then(r => { if (!r.ok) throw 0; return r.json(); }).then(j => {
  data = j;
  $('origin').replaceChildren(...Object.keys(j.towns).sort((a, b) => a.localeCompare(b, NL)).map(x => option(x, x))); $('origin').value = 'Alicante';
  $('planDate').min = $('planDate').value = today; $('planDate').max = shift(today, 6);
  $('freshness').textContent = `${T.updated} ${fmt(j.updated)}${j.updated < shift(today, -3) ? ', ' + T.stale : ''}`;
  route(true);
}).catch(() => { const b = el('div', 'wrap'); b.append(el('p', 'empty', T.error)); $('results').replaceChildren(b); });
