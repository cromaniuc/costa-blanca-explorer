import datetime as dt
import hashlib
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from html.parser import HTMLParser
from zoneinfo import ZoneInfo
import collector as c

ROOT=Path(__file__).resolve().parent
SITE=ROOT/'site' if (ROOT/'site').exists() else ROOT
TOURISM='https://www.costablanca.org/es/inspire/events-agenda'
BEACHES='https://carto.icv.gva.es/arcgis/rest/services/tm_infraestructuras/ordenacion_territorial/MapServer/33/query?'+urllib.parse.urlencode({'where':'1=1','outFields':'id,nomb,playas,nr_tramo','returnGeometry':'false','f':'json'})
COAST={'Alacant':'Alicante','Torrevieja':'Torrevieja','La Vila':'Villajoyosa','Denia':'Dénia','Orihuela':'Orihuela','Campello':'El Campello','Altea':'Altea','Calp':'Calpe','Santa Pola':'Santa Pola','Xabia':'Jávea','Pilar de la Horadada':'Pilar de la Horadada','Guardamar del Segura':'Guardamar del Segura','Teulada':'Teulada','Elx':'Elche','Alfas':"L’Alfàs del Pi",'Benissa':'Benissa','Benidorm':'Benidorm','Denia_Els Poblets':'Els Poblets / Dénia','Tabarca':'Tabarca'}
TOWNS={'Alicante':[38.345,-0.483],'El Campello':[38.427,-0.397],'Sant Joan d’Alacant':[38.400,-0.436],'San Vicente del Raspeig':[38.397,-0.525],'Mutxamel':[38.415,-0.445],'Elche':[38.267,-0.698],'Santa Pola':[38.192,-0.556],'Guardamar del Segura':[38.09,-0.655],'Torrevieja':[37.978,-0.682],'Orihuela':[38.085,-0.946],'Pilar de la Horadada':[37.864,-0.792],'Benidorm':[38.54,-0.13],'Villajoyosa':[38.508,-0.232],'Altea':[38.598,-0.052],'Calpe':[38.645,0.043],'Benissa':[38.714,0.052],'Teulada':[38.729,0.103],'Jávea':[38.789,0.164],'Dénia':[38.84,0.105],'Els Poblets':[38.854,-0.010],"L’Alfàs del Pi":[38.579,-0.104],'Ibi':[38.626,-0.571],'Alcoy':[38.699,-0.474],'Elda':[38.477,-0.791],'Petrer':[38.486,-0.773],'Villena':[38.638,-0.865],'Sax':[38.538,-0.817],'Busot':[38.481,-0.419],'Pedreguer':[38.794,0.034],"Vall d’Ebo":[38.805,-0.158],'Benijófar':[38.079,-0.738],'Catral':[38.161,-0.802],'Guadalest':[38.677,-0.198],'Pinoso':[38.402,-1.041],'Tabarca':[38.166,-0.476]}
ALIASES={'alacant':'Alicante','alicante alacant':'Alicante','alacant alicante':'Alicante','campello el':'El Campello','campello':'El Campello','sant joan d alacant':'Sant Joan d’Alacant','san juan de alicante':'Sant Joan d’Alacant','sant vicent del raspeig':'San Vicente del Raspeig','san vicente del raspeig':'San Vicente del Raspeig','elx':'Elche','elche elx':'Elche','elx elche':'Elche','calp':'Calpe','xაბia':'Jávea','xabia':'Jávea','javea xabia':'Jávea','xabia javea':'Jávea','vila joiosa la':'Villajoyosa','vila joiosa':'Villajoyosa','la vila joiosa':'Villajoyosa','alcoi':'Alcoy','alcoy alcoi':'Alcoy','vall d ebo la':'Vall d’Ebo','els poblets denia':'Els Poblets / Dénia','pinos el':'Pinoso','alfas del pi l':"L’Alfàs del Pi"}
for town in TOWNS: ALIASES.setdefault(c.norm(town),town)


def town_name(value):
    n=c.norm(value)
    return ALIASES.get(n, value.strip().title() if value else '')


def inferred_town(location):
    v=c.norm(location)
    if not v: return None
    if 'teatro principal de alicante' in v or 'cigarreras' in v or 'espacio seneca' in v or 'lonja del pescado' in v or 'bibliotecas' in v: return 'Alicante'
    for alias,town in sorted(ALIASES.items(),key=lambda x:-len(x[0])):
        if alias!='alicante' and re.search(r'\b'+re.escape(alias)+r'\b',v): return town
    if 'alicante' in v or 'alacant' in v: return 'Alicante'
    return None


def get(url):
    r=urllib.request.Request(url,headers={'User-Agent':'CostaBlancaExplorer/1.0 (public data; one daily refresh)'})
    for attempt in (1,2):
        try:
            with urllib.request.urlopen(r,timeout=45) as response:
                return response.read(25_000_001)
        except urllib.error.HTTPError:raise
        except OSError:
            if attempt==2:raise
            time.sleep(5)


class TourismCards(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.cards=[]; self.card=None; self.field=None
    def handle_starttag(self,tag,attrs):
        klass=(dict(attrs).get('class') or '').split()
        if tag=='article' and 'event-button' in klass: self.card={}
        if self.card is not None and tag=='div':
            self.field=next((x for x in ('subtitle','title','type','dates') if x in klass),None)
    def handle_data(self,data):
        if self.card is not None and self.field: self.card[self.field]=self.card.get(self.field,'')+data
    def handle_endtag(self,tag):
        if tag=='div': self.field=None
        if tag=='article' and self.card is not None:
            if all(x in self.card for x in ('subtitle','title','dates')): self.cards.append(self.card)
            self.card=None


def utm(x,y):
    if x is None or y is None:return None
    a=6378137.0; e=0.08181919084262149; ep=e*e/(1-e*e); k=.9996
    M=y/k; mu=M/(a*(1-e*e/4-3*e**4/64-5*e**6/256)); e1=(1-math.sqrt(1-e*e))/(1+math.sqrt(1-e*e))
    p=mu+(3*e1/2-27*e1**3/32)*math.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*math.sin(4*mu)+151*e1**3/96*math.sin(6*mu)+1097*e1**4/512*math.sin(8*mu)
    N=a/math.sqrt(1-e*e*math.sin(p)**2); R=a*(1-e*e)/(1-e*e*math.sin(p)**2)**1.5; T=math.tan(p)**2; C=ep*math.cos(p)**2; D=(x-500000)/(N*k)
    lat=p-N*math.tan(p)/R*(D*D/2-(5+3*T+10*C-4*C*C-9*ep)*D**4/24+(61+90*T+298*C+45*T*T-252*ep-3*C*C)*D**6/720)
    lon=-3+math.degrees((D-(1+2*T+C)*D**3/6+(5-2*C+28*T-3*C*C+8*ep+24*T*T)*D**5/120)/math.cos(p))
    return [round(math.degrees(lat),5),round(lon,5)] if 37.75<=math.degrees(lat)<=39.05 and -1.2<=lon<=.35 else None


def category(title,location,rawtype=''):
    n=c.norm(' '.join([title,location or '',rawtype])); t=c.norm(title)
    if re.search(r'kids stories|musical|infantil|caperucita|familia|vaiana|coco el|libro de la selva|titeres|mago|imagilusion',t):return 'family','indoor' if any(x in n for x in ('teatro','teatre','auditorio','museo')) else 'unknown'
    if re.search(r'navidad|nadal|fiesta|mercado|tradicion|belen|festiv',t):return 'festival','unknown'
    if re.search(r'exposicion|museo|arte|arcade|visita guiada|cova|jardin',t):return 'culture','indoor' if any(x in n for x in ('museo','archivo','centro cultural','exposicion','espacio seneca')) else 'unknown'
    if re.search(r'marcha|carrera|sender|deporte|ruta|nordica',t):return 'outdoor','outdoor'
    if re.search(r'concierto|recital|piano|orquesta|jazz|music|symphonic|ballet',t):return 'music','indoor' if any(x in n for x in ('teatro','teatre','auditorio','paraninfo')) else 'unknown'
    if re.search(r'teatro|teatre|artes escenicas|ballet|show|paraninfo',n):return 'theatre','indoor'
    return 'other','unknown'


# Accents that arrive broken in the PATIVEL layer. Only names that are certain are corrected.
BEACH_NAMES={'Segundo Montaoar':'Segundo Montañar','El Andragr':'El Andragó','El Asparallc':'El Asparalló','Calas del Cabo Peaas':'Calas del Cabo Peñas','Cala Capitcn':'Cala Capitán','El Moj':'El Mojón','Cala del Mojan':'Cala del Mojón','Playa del R o':'Playa del Río','Tno Ximo':'Tío Ximo','Carabassn':'Carabassí','Mar azil':'Mar Azul','Playa de los Nrufragos (Playa de Poniente)':'Playa de los Náufragos (Playa de Poniente)','Platja del Rac':'Platja del Racó','Platja del RacS':'Platja del Racó','Cala del Mallorque':'Cala del Mallorquí','El Torres (Playa del Rao Torres)':'El Torres (Playa del Río Torres)','El Acequian':'El Acequión','Morelll':'Morelló','Cala del Rincon (Los Jesuatas, El Conde)':'Cala del Rincón (Los Jesuitas, El Conde)','Platja del Molins (Rac de la Alberca, L\'Estanyo)':'Platja del Molins (Racó de la Alberca, L\'Estanyo)'}


def split_names(value):
    """Split on commas, except inside parentheses."""
    return [n for n in (' '.join(x.split()) for x in re.split(r',(?![^(]*\))',value or '')) if n]


def record_id(kind,*parts):return kind+'-'+hashlib.sha256('|'.join(map(str,parts)).encode()).hexdigest()[:14]


def main():
    today=dt.datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat()
    if len(sys.argv)>1 and sys.argv[1]=='--snapshot':
        base=Path(sys.argv[2]); data=json.loads((base/'snapshot.json').read_text()); today=data['as_of']; tourism=(ROOT/'tourism.html').read_bytes(); beaches=(base/'raw/beachdata').read_bytes()
    else:
        raw,status=c.read_sources(ROOT/'raw',False)
        if not all(s['status']=='ok' for s in status.values()):raise RuntimeError('Refresh failed; keep last deployed snapshot: '+str(status))
        data=c.collect(raw,today); data['source_status']=status; tourism=get(TOURISM); beaches=get(BEACHES)
    records=[]
    for r in data['events']:
        if r['classification']!='candidate':continue
        town=town_name(r['municipality']) if r.get('municipality') else inferred_town(r.get('location'))
        cat,setting=category(r['title'],r.get('location'))
        records.append(dict(id=record_id('event',c.norm(r['title']),r['start'],r['end']),kind='event',title=r['title'],town=town or '',venue=r.get('location') or '',start=r['start'],end=r['end'],time=r.get('time'),price=r.get('price_text'),language=r.get('language'),category=cat,setting=setting,coord=TOWNS.get(town),precision='town' if town in TOWNS else 'unknown',source=r['sources'][0]['source'],url=r['sources'][0]['url']))
    parser=TourismCards();parser.feed(tourism.decode('utf-8')); 
    if not parser.cards:raise RuntimeError('Tourism calendar format changed; keeping last snapshot')
    for r in parser.cards:
        dates=re.findall(r'\d{2}/\d{2}/\d{4}',r['dates']);start=c.date_es(dates[0]) if dates else None;end=c.date_es(dates[-1]) if dates else None
        if not start or not end or end<today:continue
        title=r['title'].strip();town=town_name(r['subtitle']);cat,setting=category(title,'',r.get('type',''))
        if any(c.norm(e['title'])==c.norm(title) and e['start']==start for e in records):continue
        records.append(dict(id=record_id('event',c.norm(title),start,end),kind='event',title=title,town=town,venue='',start=start,end=end,time=None,price=None,language=None,category=cat,setting=setting,coord=TOWNS.get(town),precision='town',source='tourism',url=TOURISM))
    for r in data['heritage']:
        coord=utm(r['easting'],r['northing']);town=town_name(r['municipality']);cat=c.norm(r['category'])
        if not coord or not r['title'] or cat in ('individual mueble','fondo de museo primera','archivo'):continue
        records.append(dict(id=record_id('heritage',r['id']),kind='heritage',title=r['title'],town=town,category='heritage',setting='unknown',coord=coord,precision='registered',heritage_type=r['category'],source='heritage',url='https://dadesobertes.gva.es/dataset/hac-bie-inmuebles'))
    for r in data['trails']:
        towns=r['municipalities'].split(',');town=town_name(towns[0]);coord=TOWNS.get(town)
        records.append(dict(id=record_id('trail',r['id']),kind='trail',title=r['title'],town=town,municipalities=r['municipalities'],code=r['id'],length=r['length_m'],duration=r['duration_text'],difficulty=r['difficulty'],category='outdoor',setting='outdoor',coord=coord,precision='town' if coord else 'unknown',source='trails',url='https://dadesobertes.gva.es/dataset/red-de-senderos-de-la-comunitat-valenciana'))
    b=json.loads(beaches)
    if b.get('error') or b.get('exceededTransferLimit') or not b.get('features'):raise RuntimeError('Beach source unavailable')
    seen=set()
    for item in b['features']:
        r=item['attributes'];mun=re.sub(r'_\d+.*$','',r['nomb']);town=COAST.get(mun)
        if not town:continue
        for name in split_names(r['playas']):
            key=(town,c.norm(name))
            if not name or key in seen:continue
            seen.add(key);records.append(dict(id=record_id('beach',town,c.norm(name)),kind='beach',title=BEACH_NAMES.get(name,name),town=town,category='beach',setting='outdoor',coord=TOWNS.get(town),precision='town',source='beaches',url='https://datos.gob.es/es/catalogo/a10002983-pativel-catalogo-de-playas-de-la-comunitat-valenciana'))
    counts={kind:sum(r['kind']==kind for r in records) for kind in ('event','heritage','trail','beach')}
    if counts['heritage']<800 or counts['trail']<80 or counts['beach']<50:raise RuntimeError('Unexpected incomplete snapshot: '+str(counts))
    output={'updated':today,'counts':counts,'towns':TOWNS,'records':records}
    from weekend import enhance
    output=enhance(output)
    dest=SITE/'data.json'; temp=dest.with_suffix('.tmp');temp.write_text(json.dumps(output,ensure_ascii=False,separators=(',',':')),encoding='utf-8');temp.replace(dest)
    print(counts)

if __name__=='__main__':main()
