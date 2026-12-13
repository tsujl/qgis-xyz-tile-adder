# XYZ Tile Adder

[日本語のREADME](README.md)

Preview raster map tiles from Japan and around the world, then register selected sources as XYZ Tiles connections in the QGIS Browser. The catalog includes Japanese maps and historical aerial imagery, OpenStreetMap, NASA Blue Marble, and national mapping services from the United States, France, Switzerland, Austria, Germany, Australia, Spain, the Netherlands, Norway, Taiwan, Czechia, and Argentina.

## Install and use

1. Download the [plugin ZIP](https://github.com/tsujl/qgis-xyz-tile-adder/releases/latest). In QGIS, open **Manage and Install Plugins → Install from ZIP** and select the file. The plugin targets QGIS 3.44–4.x.
2. Open **Plugins → XYZ Tile Adder → XYZ Tile Adder**. You can also open it from the map-and-plus toolbar icon. Switch between English and Japanese from the language menu in the upper-right corner.
3. Filter the catalog using the **Country / region**, **Publisher**, and **Tags** tabs. Filters on different tabs combine. For OpenStreetMap, choose **Tags → OpenStreetMap (OSM)**.
4. Check the tiles you want and click **Add**. Checked items remain selected when a filter hides them.
5. In the QGIS Browser, expand **XYZ Tiles** and double-click a connection to load it into the current project.

Connections are saved to the current QGIS profile. The plugin skips URLs that are already registered and adds a number to a new connection when its name is taken. Changing the interface language does not rename saved connections.

## Sources and attribution

Preview images are requested as rows come into view. Each row links to the publisher and shows where the preview was taken. Coverage varies by source, especially for historical aerial imagery.

Show the publisher’s required attribution on maps that use these tiles. For OpenStreetMap, display **© OpenStreetMap contributors** and follow the [tile usage policy](https://operations.osmfoundation.org/policies/tiles/). Some GSI imagery and parts of the color-coded elevation map require additional credits.

- [GSI Japan](https://maps.gsi.go.jp/development/ichiran.html) and [Geological Survey of Japan](https://gbank.gsj.jp/seamless/use.html)
- [OpenStreetMap](https://www.openstreetmap.org/copyright), [NASA Earthdata](https://nasa-gibs.github.io/gibs-api-docs/), and [USGS](https://www.usgs.gov/faqs/what-are-base-map-services-or-urls-used-national-map)
- [IGN France](https://cartes.gouv.fr/explorer-les-cartes/), [swisstopo](https://docs.geo.admin.ch/visualize-data/xyz.html), [basemap.at](https://basemap.at/), [BKG](https://sgx.geodatenzentrum.de/web_public/gdz/dokumentation/deu/topplusopen.pdf), and [Geoscience Australia](https://www.ga.gov.au/scientific-topics/national-location-information/topographic-maps)
- [IGN Spain / PNOA](https://pnoa.ign.es/pnoa-imagen/visualizadores-y-servicios-web), [ICGC Catalonia](https://www.icgc.cat/), [PDOK Netherlands](https://www.pdok.nl/ogc-webservices/-/article/pdok-luchtfoto-rgb-open-), [Kartverket Norway](https://cache.kartverket.no/), and [Taiwan NLSC](https://maps.nlsc.gov.tw/S09SOA/pro/Wmts_ajax_main.jsp)
- [ČÚZK Czechia](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer), [IGN Argentina](https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/ServiciosOGC), and [NSW Spatial Services](https://portal.spatial.nsw.gov.au/aid/tile/rest/services/NSWWebImagery/MapServer)

## License

The plugin source code is licensed under GPL-2.0-or-later. See [LICENSE](LICENSE) and [Third-party notices](THIRD_PARTY_NOTICES.md).
