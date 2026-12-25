import datetime as dt
import html
import json
import re
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo
from refresh import TOWNS, record_id, get
from collector import norm

CALP='https://www.calpe.es/es/eventos/calendario'
BENI_AGENDA='https://benidorm.org/es/agenda'
TORRE='https://torrevieja.es/es/noticias/2026-12-16-torrevieja-celebra-navidad-conciertos-espectaculos-infantiles-drones-desfiles'
MUT='https://ayto.mutxamel.org/mutxamel-amplia-su-programacion-navidena-para-llevar-la-ilusion-de-estas-fiestas-a-todos-los-rincones-del-municipio/'
CAMP='https://www.elcampello.es/upload/noticias_ficheros/progama_navidad__2026.pdf'
BENI='https://benidorm.org/es/agenda/beninadal-2026-2027'
SANTA='https://museodelmarsantapola.com/eventos/ano-2026/'
SANT='https://www.santjoandalacant.es/wp-content/uploads/2026/12/PROGRAMA-OK-NAVIDAD-2026-SANT-JOAN.pdf'
DENIA='https://denia.net/agenda/visita-en-familia-2/'
IBI='https://www.agendacultural.org/es'
SOURCES={
 TORRE:'Torrevieja City Council',MUT:'Mutxamel City Council',CAMP:'El Campello City Council',
 BENI:'Benidorm City Council',SANTA:'Museo del Mar Santa Pola',SANT:'Sant Joan City Council',
 DENIA:'Dénia Tourist Information',CALP:'Calpe Tourist Information',BENI_AGENDA:'Benidorm City Council',IBI:'Agenda Cultural Alicante'
}
CHECKED='2026-12-25'

def make(town,en,es,day,category,url,venue='',time=None,end=None,free=False,reserve=False,setting='unknown',note=None,note_es=None,pick=True,program=False,days=None,checked=CHECKED):
    return dict(id=record_id('weekend',town,en,day),kind='event',title=es,title_en=en,town=town,venue=venue,
        start=day,end=end or day,time=time,price='0 €' if free else None,category=category,setting=setting,
        coord=TOWNS.get(town),precision='town',source=SOURCES[url],url=url,featured=pick,
        booking=reserve,free=free,note=note,note_es=note_es,program=program,days=days,checked=checked)

def editorial():
    m=make
    rows=[
      m('Torrevieja','Christmas drone light show','Espectáculo nocturno con drones','2026-12-27','festival',TORRE,'Paseo Juan Aparicio','18:30 / 19:30',setting='outdoor'),
      m('Torrevieja','Seafront Christmas market','Mercado navideño junto al mar','2026-12-26','market',TORRE,'Paseo Vista Alegre','12:00–00:00',end='2026-12-27',setting='outdoor'),
      m('Torrevieja','Ice skating in La Mata','Patinaje sobre hielo en La Mata','2026-12-26','experience',TORRE,'Plaza Encarnación Puchol','11:00',end='2027-01-01',days=['2026-12-26','2026-12-27','2026-12-28','2026-12-30','2026-12-31','2027-01-01']),
      m('Torrevieja','Kids’ San Silvestre race','Carrera infantil San Silvestre','2026-12-30','sports',TORRE,'Plaza Encarnación Puchol, La Mata','11:30',setting='outdoor'),
      m('Mutxamel','Family Christmas party in the park','Fiesta familiar de Navidad en el parque','2026-12-26','family',MUT,'Parque El Canyar de les Portelles','11:00',setting='outdoor'),
      m('Mutxamel','Festive San Silvestre run','Carrera popular San Silvestre','2026-12-27','sports',MUT,'Av. Carlos Soler','18:00',setting='outdoor'),
      m('Mutxamel','Circus skills for children','Escuela de circo infantil','2026-12-29','workshop',MUT,'Parque El Canyar de les Portelles','11:00',setting='outdoor'),
      m('Mutxamel','Family New Year celebration','Celebración familiar de Nochevieja','2026-12-31','festival',MUT,'Zona Lúdico-Deportiva La Verónica','11:00–20:30',reserve=True),
      m('El Campello','Seafront games for children','Actividades infantiles en el paseo marítimo','2026-12-26','family',CAMP,'Paseo Marítimo, C/ San Vicente 100','11:30–13:30',setting='outdoor'),
      m('El Campello','San Silvestre town run','Carrera popular San Silvestre','2026-12-26','sports',CAMP,'Plaza Saint Christol Lez Alès','17:00',setting='outdoor'),
      m('El Campello','Family activities at the municipal park','Actividades familiares en el parque municipal','2026-12-27','family',CAMP,'Parque Municipal, zona de juegos','11:30–13:30',setting='outdoor'),
      m('El Campello','LEGO workshop and exhibition','Taller y exposición de LEGO','2026-12-28','workshop',CAMP,'Sala Enric Valor, Casa de Cultura','10:00–14:00 / 17:00–21:00',setting='indoor'),
      m('El Campello','Japanese culture and tabletop games','Juegos de mesa y cultura japonesa','2026-12-29','workshop',CAMP,'Sala Enric Valor, Casa de Cultura','17:00–21:00',setting='indoor'),
      m('El Campello','Cosplay workshop','Taller de cosplay','2026-12-30','workshop',CAMP,'Sala Enric Valor, Casa de Cultura','17:00–20:30',setting='indoor'),
      m('El Campello','Family New Year and children’s mascletà','Fin de año familiar y mascletà infantil','2026-12-31','festival',CAMP,'Cofradía de Pescadores / Plaza Juan Pablo II','10:30–13:00',setting='outdoor'),
      m('Benidorm','Christmas fair and ice rink','Feria navideña y pista de hielo','2026-11-28','market',BENI,'Plaza de la Navidad',end='2027-01-10',setting='outdoor',program=True),
      m('Benidorm','Christmas virtual reality experience','Experiencia de Navidad en realidad virtual','2026-12-26','experience',BENI,'Casa-Museu l’Hort de Colón','11:00–14:00 / 17:00–20:00',end='2026-12-30',setting='indoor'),
      m('Benidorm','Children’s face-painting workshop','Taller infantil de pintacaras','2026-12-26','workshop',BENI,'Plaza de la Navidad','12:00–13:30',end='2026-12-27',setting='outdoor'),
      m('Benidorm','Traditional fairground games','Juegos tradicionales de feria','2026-12-27','family',BENI,'Plaza de la Navidad','12:00–14:00',setting='outdoor'),
      m('Benidorm','New Year celebration on the beach','Fin de año en la playa','2026-12-31','festival',BENI,'Playa de Levante','23:00',setting='outdoor'),
      m('Santa Pola','Roman harbour and house archaeology tour','Visita arqueológica al puerto y casa romana','2026-12-26','visit',SANTA,'Portus Ilicitanus','11:30 / 12:30 / 16:00 / 17:00',reserve=True,setting='outdoor',note='Saturday tours visit different sections; book ahead.',note_es='Las visitas del sábado recorren distintas zonas; reserva previa.'),
      m('Santa Pola','Roman harbour and house archaeology tour','Visita arqueológica al puerto y casa romana','2026-12-27','visit',SANTA,'Portus Ilicitanus','11:30',reserve=True,setting='outdoor'),
      m('Santa Pola','Renaissance fortress guided visit','Visita guiada a la fortaleza renacentista','2026-12-26','visit',SANTA,'Castillo Fortaleza','10:30 / 11:30 / 12:30 / 18:30 / 19:30',reserve=True),
      m('Santa Pola','Virtual reality: explore the fortress','Realidad virtual: explora el castillo','2026-12-30','experience',SANTA,'Museo del Mar, Castillo Fortaleza','18:00–20:00',free=True,reserve=True,setting='indoor',note='Age recommendation: 12+; 30-minute individual session.',note_es='Edad recomendada: 12+; sesión individual de 30 minutos.'),
      m('Santa Pola','Family art workshop','Taller de arte en familia','2027-01-12','workshop',SANTA,'Museo del Mar, Castillo Fortaleza','17:30–18:30',free=True,reserve=True,setting='indoor',end='2027-02-16',days=['2027-01-12','2027-01-19','2027-01-26','2027-02-02','2027-02-09','2027-02-16']),
      m('Sant Joan d’Alacant','Children’s Christmas games at the market','Juegos infantiles de Navidad en el mercado','2026-12-28','family',SANT,'Mercado Municipal','10:30–13:30 / 17:00–19:00',end='2026-12-30',setting='indoor'),
      m('Sant Joan d’Alacant','Three Kings’ camps','Campamentos de los Reyes Magos','2027-01-03','festival',SANT,'L’Alqueria / Nou Nazareth / Plaça Josep Carreras','11:00–13:00',setting='outdoor'),
      m('Dénia','Guided hike: Peña del Águila','Excursión guiada: Peña del Águila','2027-01-17','outdoor',DENIA,'Carretera Dénia–Xàbia, cruce Jesús Pobre','10:30',reserve=True,setting='outdoor',note='High difficulty — not an easy family walk.',note_es='Dificultad alta; no es una ruta familiar fácil.'),
    ]
    for weekday,time in [(5,'11:30 / 12:30 / 16:00 / 17:00'),(6,'11:30')]:
        days=[str(dt.date(2027,1,d)) for d in range(1,32) if dt.date(2027,1,d).weekday()==weekday]
        rows.append(m('Santa Pola','Roman harbour and house archaeology tour','Visita arqueológica al puerto y casa romana',days[0],'visit',SANTA,'Portus Ilicitanus',time,reserve=True,setting='outdoor',end=days[-1],days=days))
    return rows

def calpe(raw,today):
    match=re.search(rb'<script[^>]*data-drupal-selector="drupal-settings-json"[^>]*>(.*?)</script>',raw,re.S)
    if not match: raise ValueError('calendar data missing')
    settings=json.loads(match[1])
    events=json.loads(settings['fullCalendarView'][0]['calendar_options'])['events']
    if not events: return []
    out=[]
    for e in events:
        title=html.unescape(e['title']).strip()
        n=norm(title); url=urllib.parse.urljoin(CALP,e['url'])
        cat=None
        if re.search(r'visitas? guiadas?',n): cat='visit'
        elif re.search(r'ruta de luces|calle del arte|belen',n): cat='festival'
        elif re.search(r'mercad|feria|rastro',n): cat='market'
        elif re.search(r'gastronom|tapas|degustacion',n):cat='food'
        elif re.search(r'taller|manualidad',n):cat='workshop'
        elif re.search(r'excursion|senderismo|ruta',n):cat='outdoor'
        elif re.search(r'carrera|zumba|deporte',n):cat='sports'
        if not cat:continue
        start=e['start'][:10];end=e.get('end',e['start'])[:10]
        if e.get('allDay') and end>start:end=str(dt.date.fromisoformat(end)-dt.timedelta(days=1))
        if end<today:continue
        p=dt.date.fromisoformat(end)>dt.date.fromisoformat(start)
        x=make('Calpe',None,title,start,cat,CALP,end=end,program=p,pick=False,free='gratuit' in n,checked=today)
        x['id']=record_id('calpe',e['eid'],start);x['url']=url
        out.append(x)
    return out

def benidorm(raw,today):
    page=raw.decode('utf-8')
    from html.parser import HTMLParser
    class Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.rows=[];self.row=None;self.field=None
        def handle_starttag(self,tag,attrs):
            a=dict(attrs);classes=a.get('class','').split()
            if tag=='a' and 'article-title' in classes:
                self.row={'url':a.get('href',''),'title':'','date':'','venue':''};self.rows.append(self.row);self.field='title'
            if self.row and tag=='div':
                if 'article-fecha' in classes:self.field='date'
                elif 'article-lugar' in classes:self.field='venue'
        def handle_data(self,data):
            if self.row and self.field:self.row[self.field]+=data
        def handle_endtag(self,tag):
            if tag in ('a','div'):self.field=None
    parser=Parser();parser.feed(page)
    if not parser.rows:raise ValueError('Benidorm agenda missing')
    months={v:i for i,v in enumerate(['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'],1)}
    result=[]
    for r in parser.rows:
        title=r['title'].strip();name=norm(title);category=None
        if re.search(r'mercado|mercadillo|feria|rastro',name):category='market'
        elif re.search(r'taller|curso|juegos|manualidades',name):category='workshop'
        elif re.search(r'ruta|visita guiada|excursion',name):category='visit'
        elif re.search(r'esqui|carrera|senderismo|deport',name):category='sports'
        elif re.search(r'gastronom|tapas|degustacion',name):category='food'
        if not category:continue
        dates=[]
        for day,month,year in re.findall(r'(\d{1,2})\s+([a-z]+)\s+(\d{4})',norm(r['date'])):
            if month in months: dates.append(str(dt.date(int(year),months[month],int(day))))
        if not dates or dates[-1]<today:continue
        if re.search(r'concurso|curso de monitor|campana de esqui',name):continue
        x=make('Benidorm',None,title,dates[0],category,BENI_AGENDA,venue=r['venue'].strip(),end=dates[-1],pick=False,program=dates[-1]!=dates[0],checked=today)
        x['url']=urllib.parse.urljoin(BENI_AGENDA,r['url']);result.append(x)
    return result

def selected_base(r):
    if r['kind']!='event':return None
    n=norm(r['title'])
    if re.search(r'concierto|recital|musical|ballet|teatro|espectaculo|kids stories|mago|opera|orquesta',n):return None
    if re.search(r'taller|espacio maker',n):return 'workshop'
    if re.search(r'gastronom|culinari|cata|degustaci',n):return 'food'
    if re.search(r'arcade|retromarcianitos|consolas|zelda|cinemaware|microinformatica|aventura inmersiva',n):return 'experience'
    if re.search(r'visita guiada|rutas y visitas|ruta de arte|cova del rull',n):return 'visit'
    if re.search(r'marcha nordica|senderismo|carrera',n):return 'sports'
    if re.search(r'mercadillo|mercado|feria',n):return 'market'
    return None

def enhance(data,raw=None,beni_raw=None,fetch=get):
    import municipal
    today=data['updated']
    old=[r for r in data['records'] if not r.get('weekend_record')]
    for r in old:
        if r.get('time'):r['time']=municipal.single_time(r)
        c=selected_base(r)
        if c:
            r['category']=c
            r['discovery']=True
            r['program']=r['start']!=r['end']
        else:r.pop('discovery',None)
    picks=[r for r in editorial() if r['end']>=today]
    status={'editorial':CHECKED}
    try:
        extra=calpe(raw if raw is not None else get(CALP),today)
        picks+=extra;status['calpe']=today
    except Exception as e:
        print('Calpe source unavailable:',e)
        status['calpe']=None
    try:
        extra=benidorm(beni_raw if beni_raw is not None else get(BENI_AGENDA),today)
        picks+=extra;status['benidorm']=today
    except Exception as e:
        print('Benidorm source unavailable:',e)
        status['benidorm']=None
    for r in picks:
        r['weekend_record']=True;r['discovery']=True
    for key,read in (('torrevieja',municipal.torrevieja),('campello',municipal.campello)):
        try:
            extra=municipal.new_only(read(fetch,today),old+picks)
            picks+=extra;status[key]=today
            print(key,'activities added:',len(extra))
        except Exception as e:
            print(key,'source unavailable:',e)
            status[key]=None
    data['records']=old+picks
    data['counts']['event']=sum(x['kind']=='event' for x in data['records'])
    data['weekend']={'editorial_checked':CHECKED,'sources':status}
    return data

if __name__=='__main__':
    import sys
    p=Path(__file__).with_name('data.json')
    data=json.loads(p.read_text())
    raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else None
    data=enhance(data,raw,Path(sys.argv[2]).read_bytes() if len(sys.argv)>2 else None)
    p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    print('Discovery activities:',sum(bool(r.get('discovery')) for r in data['records']))
