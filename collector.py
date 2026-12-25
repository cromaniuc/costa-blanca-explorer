import argparse
import csv
import datetime as dt
import html
import io
import json
import re
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'ivc': 'https://dadesobertes.gva.es/dataset/25cc4d21-e1dd-4d05-b057-dbcc44d4338c/resource/15084e00-c416-4b4d-b229-7a06f4bf07b0/download/lista-de-actividades-culturales-programadas-por-el-ivc.json',
    'agenda_rss': 'https://www.agendacultural.org/es/rss/eventos.rss',
    'heritage_0': 'https://dadesobertes.gva.es/dataset/da443c69-9c66-4e25-bdd7-8fdb8fe7cda9/resource/0619adb1-e458-4b2a-ae6a-6bad5f00b6c9/download/bienes_inmuebles_relevancia_local.csv',
    'heritage_1': 'https://dadesobertes.gva.es/dataset/da443c69-9c66-4e25-bdd7-8fdb8fe7cda9/resource/2271efdd-d0cc-4126-a9a0-dd11d56acbde/download/bienes_inmuebles_interes_cultural.csv',
}
for layer in (50, 51, 52):
    SOURCES[f'traildata{layer}'] = f'https://carto.icv.gva.es/arcgis/rest/services/tm_medio_ambiente/forestal/MapServer/{layer}/query?' + urllib.parse.urlencode({'where':'1=1','outFields':'denominaci,tipo,nombre,municipio,provincia,longitud,tiempo_est,dificultad,hyperlink','returnGeometry':'false','f':'json'})

ATTRIBUTION = {'ivc': 'Institut Valencià de Cultura / Generalitat Valenciana (CC BY)', 'agenda_rss': 'Agenda Cultural de Alicante, RSS; factual fields only, reuse conditions to confirm', 'heritage_0': 'Generalitat Valenciana, Inventario General del Patrimonio Cultural (CC BY)', 'heritage_1': 'Generalitat Valenciana, Inventario General del Patrimonio Cultural (CC BY)', **{f'traildata{x}': 'Generalitat Valenciana / Institut Cartogràfic Valencià (CC BY)' for x in (50,51,52)}}


def norm(value):
    value = unicodedata.normalize('NFKD', str(value or '').casefold())
    return ' '.join(re.findall(r'[a-z0-9]+', ''.join(c for c in value if not unicodedata.combining(c))))


def plain(value):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', value or '')).split())


def date_es(value):
    try:
        return dt.datetime.strptime(value.strip(), '%d/%m/%Y').date().isoformat()
    except (AttributeError, ValueError):
        return None


def times(text):
    """'11:00h - 13:00h y 17:00h' -> '11:00–13:00 / 17:00'."""
    out = []
    for m in re.finditer(r'(\d{1,2})[:.](\d{2})\s*h?(?:oras)?\.?(?:\s*(?:-|–|a)\s*(?:las\s*)?(\d{1,2})[:.](\d{2}))?', text or ''):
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
    when = times(record.get('time'))
    return None if when and ' / ' in when and record['start'] != record['end'] and not record.get('days') else when


def tag(title, location):
    t = norm(title)
    if re.search(r'\b(ab[oó]nament|abono|abonament)\b', t):
        return 'subscription'
    if re.search(r'orientacion|formacion y empleo|orientacion educativa|educacion y ocupacion|habilidades docentes|simulacion clinica|mediacion y gestion emocional|contratacion publica|canva o no canva|curso unidiversidad|conferencia en defensa', t):
        return 'academic_or_professional'
    if re.search(r'cancelad|suspendid|cancel lat|anul lad', t):
        return 'cancelled'
    return 'candidate'


def source_link(source, url):
    return {'source': source, 'url': url or SOURCES[source], 'attribution': ATTRIBUTION[source]}


def read_sources(cache, offline):
    cache.mkdir(parents=True, exist_ok=True)
    data, status = {}, {}
    for key, url in SOURCES.items():
        try:
            if offline:
                payload = (cache / key).read_bytes()
            else:
                request = urllib.request.Request(url, headers={'User-Agent':'CostaBlancaDiscovery/0.1 (public data validation)'})
                with urllib.request.urlopen(request, timeout=40) as response:
                    payload = response.read(25_000_001)
                if len(payload) > 25_000_000:
                    raise ValueError('Response exceeds size limit')
            if key == 'agenda_rss':
                ET.fromstring(payload)
            elif key.startswith('heritage'):
                if not payload.decode('utf-8-sig').startswith('igpcv;'):
                    raise ValueError('Unexpected heritage schema')
            else:
                parsed = json.loads(payload)
                if parsed.get('error') or parsed.get('exceededTransferLimit'):
                    raise ValueError('Upstream error or truncated result')
            if not offline:
                (cache / key).write_bytes(payload)
            data[key] = payload
            status[key] = {'status':'ok','bytes':len(payload),'url':url}
        except Exception as error:
            status[key] = {'status':'error','error':str(error),'url':url}
    return data, status


def collect(data, as_of):
    events, heritage, trails, coverage = [], {}, {}, {}
    for key in ('ivc','agenda_rss'):
        if key not in data:
            continue
        records = []
        if key == 'ivc':
            for field in json.loads(data[key])['data']:
                if 'titulo_evento' in field:
                    records.append({})
                records[-1].update(field)
            parsed = []
            for row in records:
                if norm(row.get('provincia')) not in ('alicante','alacant'):
                    continue
                title = plain(row.get('titulo_evento'))
                parsed.append({'title': title,'start':date_es(row.get('fecha_inicio')),'end':date_es(row.get('fecha_fin')),'location':plain(row.get('lugar_evento')),'municipality':plain(row.get('municipio')),'time':plain(row.get('hora')) or None,'price_text':plain(row.get('precio')) or None,'language':plain(row.get('idioma')) or None,'classification':tag(title,row.get('lugar_evento')),'sources':[source_link(key,row.get('web'))]})
        else:
            records = ET.fromstring(data[key]).findall('.//item')
            parsed = []
            for item in records:
                description = item.findtext('description','')
                title = plain(item.findtext('title'))
                location_match = re.search(r'Lugar de realización:\s*([^<\n]+)',description)
                location = plain(location_match.group(1)) if location_match else None
                if location and re.search(r'\b(murcia|albacete)\b',norm(location)):
                    continue
                dates = sorted(set(re.findall(r'(?:content|datetime)="(\d{4}-\d{2}-\d{2})[^" ]*"',description)))
                time_match = re.search(r'Hora:\s*([^<\n]+)',description)
                time = plain(time_match.group(1)) if time_match else None
                if time and time.startswith('Lugar de realización'):
                    time = None
                parsed.append({'title':title,'start':dates[0] if dates else None,'end':dates[-1] if dates else None,'location':location,'municipality':None,'time':time,'price_text':None,'language':None,'classification':tag(title,location),'sources':[source_link(key,item.findtext('link'))]})
        active = [r for r in parsed if r['start'] and r['end'] and r['end'] >= as_of and r['classification'] != 'cancelled']
        coverage[key] = {'downloaded':len(records),'regional':len(parsed),'active':len(active)}
        events.extend(active)
    unique = {}
    for item in events:
        k = (norm(item['title']),item['start'],item['end'])
        if k not in unique:
            unique[k] = item
        else:
            existing = unique[k]
            for field in ['location','municipality','time','price_text','language']:
                if not existing[field] and item[field]:
                    existing[field] = item[field]
            for source in item['sources']:
                if source not in existing['sources']:
                    existing['sources'].append(source)
    events = sorted(unique.values(),key=lambda x:(x['start'],x['title']))
    for key in ('heritage_0','heritage_1'):
        if key not in data:
            continue
        rows = list(csv.DictReader(io.StringIO(data[key].decode('utf-8-sig')),delimiter=';'))
        regional = [r for r in rows if norm(r['provincia'])=='alicante']
        coverage[key] = {'downloaded':len(rows),'regional':len(regional),'distinct_ids':len({r['igpcv'] for r in regional})}
        for row in regional:
            ref = row['igpcv']
            try:
                x,y = float(row['utmeste']),float(row['utmnorte'])
                if x>1_000_000 and y<1_000_000:
                    x,y = y,x
                if not (600000<x<900000 and 4100000<y<4400000):
                    x=y=None
            except (TypeError,ValueError):
                x=y=None
            heritage.setdefault(ref,{'id':ref,'title':row['denominacion'],'municipality':row['municipio'],'category':row['categoria'] or None,'easting':x,'northing':y,'crs':'ETRS89 / UTM 30N','visitability':'unverified','sources':[]})['sources'].append(source_link(key,'https://dadesobertes.gva.es/dataset/hac-bie-inmuebles'))
    for layer in (50,51,52):
        key=f'traildata{layer}'
        if key not in data:
            continue
        rows=[f['attributes'] for f in json.loads(data[key])['features']]
        regional=[r for r in rows if 'alicante' in norm(r['provincia'])]
        coverage[key]={'downloaded':len(rows),'regional':len(regional)}
        for row in regional:
            ref=row['denominaci'].strip()
            if not ref:
                continue
            trails.setdefault(ref,{'id':ref,'title':row['nombre'],'municipalities':row['municipio'],'province':row['provincia'],'type':row['tipo'],'length_m':row['longitud'],'duration_text':row['tiempo_est'],'difficulty':row['dificultad'],'route_status':'unverified','sources':[source_link(key,'https://dadesobertes.gva.es/dataset/red-de-senderos-de-la-comunitat-valenciana')]})
    as_date = dt.date.fromisoformat(as_of)
    candidates=[e for e in events if e['classification']=='candidate']
    next_7=(as_date+dt.timedelta(days=6)).isoformat()
    next_30=(as_date+dt.timedelta(days=29)).isoformat()
    counts={'active_rows_before_dedup':sum(v.get('active',0) for v in coverage.values()),'unique_event_listings':len(events),'event_classifications':dict(Counter(e['classification'] for e in events)),'candidate_intersects_next_7_days':sum(e['start']<=next_7 for e in candidates),'candidate_intersects_next_30_days':sum(e['start']<=next_30 for e in candidates),'candidate_location_present':sum(bool(e['location']) for e in candidates),'candidate_price_present':sum(bool(e['price_text']) for e in candidates),'unique_heritage_records':len(heritage),'heritage_valid_utm':sum(r['easting'] is not None for r in heritage.values()),'unique_trail_codes':len(trails)}
    return {'as_of':as_of,'source_coverage':coverage,'counts':counts,'events':events,'heritage':list(heritage.values()),'trails':list(trails.values())}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--as-of',default=dt.datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat())
    parser.add_argument('--offline',action='store_true')
    parser.add_argument('--cache',type=Path,default=ROOT/'raw')
    parser.add_argument('--out',type=Path,default=ROOT/'snapshot.json')
    args=parser.parse_args()
    dt.date.fromisoformat(args.as_of)
    data,status=read_sources(args.cache,args.offline)
    result=collect(data,args.as_of)
    result['source_status']=status
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('as_of','source_coverage','counts')},ensure_ascii=False,indent=2))
    if not all(s['status']=='ok' for s in status.values()):
        raise SystemExit(1)

if __name__=='__main__':
    main()
