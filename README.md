# Costa Blanca Explorer

A bilingual, independent, non-commercial public-data explorer for Alicante province: dated event links, walking routes, catalogued beach names and registered cultural heritage. [Open the site](https://cromaniuc.github.io/costa-blanca-explorer/).

## Run locally

`python -m http.server 8000 --directory site` (development layout) or `python -m http.server 8000` (flat published repository). Visit http://localhost:8000. No user account, proprietary map API, or API key is required. Saved items are browser-local. The optional weather forecast uses Open-Meteo's free non-commercial API, with attribution. The optional map uses Leaflet and OpenStreetMap tiles; Google Maps search links are provided for individual listings. No visitor location is requested or stored.

## Refresh

`python refresh.py` fetches official sources sequentially, validates basic structures, deduplicates factual records, converts registered heritage coordinates from UTM 30N, and atomically replaces `data.json`. A failed refresh exits nonzero and the deployment workflow must not replace the live data. GitHub Actions refreshes the data on every code push, daily and on manual dispatch. If a refresh fails on a code push, the checked-in snapshot is deployed instead. Schedule delays or upstream format changes are possible; check the displayed last updated date. The snapshot can still be browsed if weather or maps are unavailable.

## Attribution / data quality

- Generalitat Valenciana / Institut Valencià de Cultura: [cultural agenda](https://dadesobertes.gva.es/es/dataset/cul-agc-ivc), CC BY.
- Ayuntamiento de Alicante [municipal agenda](https://www.alicante.es/es/agenda), [Agenda Cultural Alicante](https://www.agendacultural.org/es), [Costa Blanca Tourism](https://www.costablanca.org/es/inspire/events-agenda): factual event titles, dates, locations and original source links only. Full descriptions, posters, ticketing information and images are not republished. Website content remains with the respective rights holders; consult source conditions and obtain any needed permission before commercial reuse or broader republication.
- Generalitat Valenciana: [Cultural Heritage Registry](https://dadesobertes.gva.es/dataset/hac-bie-inmuebles), CC BY. Registry entries are not verified visitor attractions; private, closed and archaeological sites may be present. Coordinates are normalized and approximate or malformed locations are excluded.
- Generalitat Valenciana / Institut Cartogràfic Valencià: [official walking routes](https://dadesobertes.gva.es/dataset/red-de-senderos-de-la-comunitat-valenciana), CC BY. Some routes are stages or extend into another province. Difficulty and length are as reported. Route condition, access, weather and safety must be checked independently.
- Generalitat Valenciana: [PATIVEL beaches catalogue](https://datos.gob.es/es/catalogo/a10002983-pativel-catalogo-de-playas-de-la-comunitat-valenciana), CC BY. Beach names are extracted from classified coastline sections and known Alicante coastal municipality labels, not an independently verified beach inventory. Some labels are grouped or historical. No claim is made about lifeguards or bathing safety.
- Weather: [Open-Meteo](https://open-meteo.com/), CC BY 4.0 data. Public API free for non-commercial usage within published limits, queried only on request for a selected town.
- Basemap: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Leaflet 1.9.4 BSD-2-Clause, see leaflet-license.txt.
- Hero illustration, icon and og.png: drawn for this project (Penyal d'Ifac and the wave mosaic of the Explanada in Alicante). Fonts: Familjen Grotesk and Figtree, SIL Open Font License, self-hosted in fonts/.

Event taxonomy, approximate town coordinates, duration windows and setting are heuristic. Listings spanning several dates are not necessarily open each day. Event prices and age suitability are not generally available; missing price is unknown, never free. The planner uses straight-line distance (not road routes or travel time) and a preference for likely indoor records during rain. It is not a ticket recommendation, weather safety system or verified itinerary. Every listing links to its source; map searches are convenience links and may require correcting the destination. Event coverage is uneven and strongest in Alicante city. More municipal data sources and verified price/age/opening-hour information are planned. No analytics, account tracking or payments are implemented. External links, weather and the optional map are third-party services.

## Weekend-first version

The default view starts on the upcoming weekend with a narrow, prioritized discovery category: markets, traditions, hands-on workshops, family activities, guided visits, sports and food events. Theatre, concerts and the complete agenda remain opt-in. The planner no longer presents the raw heritage register as an outing recommendation.

On top of the original daily feeds, the refresh reads limited factual activity listings from the official Calpe and Benidorm municipal agendas. Benidorm's [transparency ordinance](https://contenidos.benidorm.org/sites/default/files/documentos/ordenanza_de_transparencia_benidorm.pdf) describes reuse of public information subject to its conditions. These are source links and selected facts, not copied posters or promotional descriptions. If either additional source fails, it is marked unavailable without blocking the other sources. Longer calendars are labelled as programmes, not guaranteed daily openings.

Selected editorial plans in weekend.py were individually checked on 25 December 2026 against municipal programmes and museum schedules. They expire automatically and must be reviewed or replaced manually; there is no automated editorial verification or guaranteed comprehensive coverage. The regional tourism portal explicitly limits reproduction; the site links to it rather than ingesting its full feed. Free and booking tags only indicate known source facts, not availability.

## Municipal agendas

`municipal.py` reads dated activities from the public agendas of [Torrevieja](https://turismo.torrevieja.es/es/eventos/agenda-de-eventos) and [El Campello](https://elcampello.es/index.php?s=agenda) during the daily refresh. It keeps only facts (title, dates, start time, place, price) and never descriptions or images. If either page fails or changes format, that source is skipped and the rest of the refresh continues. Neither town publishes an open licence for its agenda: Torrevieja's notice allows downloads for private, non-commercial use, and El Campello reserves its rights and allows links to its home page only, so its activities link there. Ask both councils before any commercial use.

The Museo del Mar in Santa Pola and Dénia's tourism site are not read automatically, because their legal notices forbid reusing content without written permission. `python -m unittest` tests the readers.
