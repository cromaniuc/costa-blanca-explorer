# Costa Blanca Explorer

A bilingual, independent, non-commercial guide to what is on in Alicante province: events by day, a map, beaches, walking routes and heritage sites. [Open the site](https://cromaniuc.github.io/costa-blanca-explorer/).

## Which sources are used

Only sources that do not ask for permission are read, and only facts are kept: title, dates, time, place, price and a link.

| Source | Basis |
| --- | --- |
| [Institut Valencià de Cultura](https://dadesobertes.gva.es/es/dataset/cul-agc-ivc), [heritage](https://dadesobertes.gva.es/dataset/hac-bie-inmuebles), [walking routes](https://dadesobertes.gva.es/dataset/red-de-senderos-de-la-comunitat-valenciana), [beaches](https://datos.gob.es/es/catalogo/a10002983-pativel-catalogo-de-playas-de-la-comunitat-valenciana) | Open data, CC BY |
| [Benidorm agenda](https://benidorm.org/es/agenda) | The town's [transparency ordinance](https://contenidos.benidorm.org/sites/default/files/documentos/ordenanza_de_transparencia_benidorm.pdf) (chapter V) allows reuse without prior authorization, citing the source and update date |
| [Agenda Cultural de Alicante](https://www.agendacultural.org/es) | Public RSS feed; no conditions of use found on the site (checked 25 December 2026) |
| [Calpe agenda](https://www.calpe.es/es/eventos/calendario) | Its legal notice sets no conditions on reuse (checked 25 December 2026) |

These sites reserve their rights, ask for permission, or have terms that could not be read, so nothing is taken from them: Ayuntamiento de Alicante, Torrevieja, El Campello, Sant Joan d'Alacant, Mutxamel, Museo del Mar de Santa Pola, Dénia, Costa Blanca Tourism and Comunitat Valenciana Tourism. `NEEDS_PERMISSION` in `refresh.py` lists their domains, and a refresh fails if any record points to one. Remove a domain from that list only with written permission.

An absence of conditions is not an open licence. Ask before any commercial use.

## Run and refresh

`python -m http.server 8000` serves the site. `python refresh.py` rebuilds `data.json`, and `python -m unittest` runs the tests. GitHub Actions refreshes the data every morning, on every push and on demand. If a refresh fails on a push, the checked-in snapshot is deployed. If it fails on a scheduled run, the live site stays as it is. Benidorm and Calpe are optional: if one fails, the rest continues.

`weekend.py` also holds a few Benidorm Christmas activities, checked by hand on 25 December 2026. They expire by themselves.

## Limits of the data

- Event positions on the map are town centres. Distances are straight lines, not driving times.
- Listings that span many dates may not be open every day.
- A missing price is unknown, never free.
- Heritage entries are not verified visitor attractions and may be private or closed.
- Some beach names arrive with broken accents. `BEACH_NAMES` in `refresh.py` corrects the ones that are certain.

## Credits

Weather by [Open-Meteo](https://open-meteo.com/) (CC BY 4.0, free non-commercial API). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), shown with Leaflet 1.9.4 (BSD-2-Clause, see `leaflet-license.txt`). Typeface: Geist, SIL Open Font License. No accounts, analytics or tracking; saved items stay in the browser.
