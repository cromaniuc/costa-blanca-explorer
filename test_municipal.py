"""Run with: python -m unittest. Fixtures mirror the structure of the public agendas, not their texts."""
import unittest
import municipal as m
from refresh import split_names

TODAY = '2026-12-25'
CARD = '<article><a href="/es/evento/{0}"><img alt="x"><span>{1}</span><h3>{2}</h3><time>{3}</time> - <time>{4}</time><p>texto</p></a></article>'
DETAIL = '<h3>Información general y contacto</h3><div><div>Dirección</div><p>{0}</p></div><div><div>Contacto</div><a>Web</a></div><div><div>Horarios</div><p>{1}</p></div><button>Tarifas</button><div><div>Tarifas</div><p>{2}</p></div><button>Canal de reserva</button>'
T0 = CARD.format('nav', 'Fiestas y tradiciones', 'Navidad en Torrevieja 2026-2027', '11 Diciembre 2026', '5 Enero 2027') + CARD.format('mercado', '', 'Mercado Navideño de Torrevieja', '18 Diciembre 2026', '27 Diciembre 2026') + '<a href="?page=1">2</a>'
T1 = CARD.format('eco', 'Naturaleza', 'Ecoruta guiada · La laguna', '7 Febrero 2027', '7 Febrero 2027') + CARD.format('ost', 'Música', 'Concierto de Año Nuevo y Reyes', '9 Enero 2027', '9 Enero 2027')


def block(date, title, body):
    return f'<dl><dd>{date}</dd><dt>{title}</dt><dd><img alt="foto"></dd><dd>{body}</dd></dl>'


C0 = ''.join([block('4 diciembre al 10 enero', 'PROGRAMACION NAVIDAD EN EL CAMPELLO', '<p>Texto</p>'),
              block('17 diciembre al 28 febrero', 'EXPOSICIÓN 50 AÑOS', '<p>Inauguración: 17/12/2026 - 20:00 horas.</p><p>Lugar: Sala de exposiciones.</p>'),
              block('Sábado, 26 de diciembre', 'UNIENDO', '<p>Hora: 18:30 horas.</p><p>Lugar: Teatro-Auditorio en Casa Cultura.</p><p>Entrada: 6 €</p>'),
              block('Lunes, 28 de diciembre', 'Jornada Lego', '<p>10:00h - 14:00h y 17:00h - 21:00h</p>'),
              block('Domingo, 3 de enero', 'CARTERO REAL 2027', '<p>11:00h - 13:00h — Paseo de Muchavista, Oficina de turismo.</p>'),
              block('Martes, 5 de enero', 'Cabalgata de Reyes Magos', '17:00h — Desde el Club Náutico hasta finalizar en la Casa'),
              block('Domingo, 10 de enero', 'XII Carrera de Reyes', '<p><strong>Hora:</strong> a partir de las 10:00 h.</p><p><strong>Lugar:</strong> Plaza Juan Pablo II.</p>')])


class Tests(unittest.TestCase):
    def test_torrevieja(self):
        pages = {'?page=0': T0, '?page=1': T1, '/eco': DETAIL.format('Laguna de La Mata, Parque Natural', '10:00h', 'Actividad gratuita con reserva previa.'),
                 '/ost': DETAIL.format('Auditorio Internacional (Partida de la Loma, s/n)', '20:30 h. Duración aprox. 95 min', '20 €'), '/mercado': DETAIL.format('Paseo Vista Alegre', 'De 12:00 a 00:00', '')}
        r = m.torrevieja(lambda u: next(v for k, v in pages.items() if u.endswith(k)).encode(), TODAY, 0)
        self.assertEqual([x['category'] for x in r], ['market', 'visit', 'music'])
        market, eco, ost = r
        self.assertEqual((eco['start'], eco['time'], eco['venue'], eco['free'], eco['booking'], eco['discovery']), ('2027-02-07', '10:00', 'Laguna de La Mata', True, True, True))
        self.assertEqual((ost['time'], ost['venue'], ost['free'], ost['discovery'], ost['setting']), ('20:30', 'Auditorio Internacional', False, False, 'indoor'))
        self.assertEqual((market['time'], market['program']), ('12:00–00:00', True))

    def test_campello(self):
        r = {x['title']: x for x in m.campello(lambda u: C0.encode('cp1252'), TODAY, 0)}
        self.assertNotIn('PROGRAMACION NAVIDAD EN EL CAMPELLO', r)
        self.assertEqual((r['UNIENDO']['time'], r['UNIENDO']['price'], r['UNIENDO']['category']), ('18:30', '6 €', 'theatre'))
        self.assertEqual(r['Jornada Lego']['time'], '10:00–14:00 / 17:00–21:00')
        c = r['CARTERO REAL 2027']
        self.assertEqual((c['start'], c['time'], c['venue'], c['category']), ('2027-01-03', '11:00–13:00', 'Paseo de Muchavista, Oficina de turismo', 'festival'))
        self.assertEqual(r['Cabalgata de Reyes Magos']['venue'], 'Club Náutico')
        self.assertEqual((r['XII Carrera de Reyes']['time'], r['XII Carrera de Reyes']['venue'], r['XII Carrera de Reyes']['category']), ('10:00', 'Plaza Juan Pablo II', 'sports'))
        self.assertEqual((r['EXPOSICIÓN 50 AÑOS']['start'], r['EXPOSICIÓN 50 AÑOS']['end'], r['EXPOSICIÓN 50 AÑOS']['time']), ('2026-12-17', '2027-02-28', None))

    def test_changed_layout_is_an_error(self):
        for read in (m.torrevieja, m.campello):
            with self.assertRaises(ValueError):
                read(lambda u: b'<html></html>', TODAY, 0)

    def test_dates_around_new_year(self):
        self.assertEqual(m.loose_dates('Del 29 al 30 diciembre', TODAY), ('2026-12-29', '2026-12-30'))
        self.assertEqual(m.loose_dates('4 diciembre al 10 enero', '2027-01-08'), ('2026-12-04', '2027-01-10'))

    def test_times_and_closed_groups(self):
        one = dict(time=', S - 18:30 h.', start='2026-12-26', end='2026-12-26')
        self.assertEqual(m.single_time(one), '18:30')
        self.assertIsNone(m.single_time(dict(one, time='20:00 h, S 17:00 h', end='2026-12-27')))
        self.assertEqual(m.classify('GRAN NOCHEVIEJA DE MAYORES'), 'other')

    def test_duplicates(self):
        known = [dict(kind='event', title='Carrera popular San Silvestre', town='El Campello', start='2026-12-26', end='2026-12-26')]
        same = dict(known[0], title='XII San Silvestre Nocturna Villa de El Campello 2026')
        other = dict(known[0], title='Cabalgata')
        self.assertEqual(m.new_only([same, other], known), [other])

    def test_beach_names(self):
        self.assertEqual(split_names('El Moj, Playa de la Glea (Aguamarina, Campoamor),  Vista Mar'), ['El Moj', 'Playa de la Glea (Aguamarina, Campoamor)', 'Vista Mar'])


if __name__ == '__main__':
    unittest.main()
