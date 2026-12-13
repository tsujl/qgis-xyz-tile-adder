# XYZ Tile Adder

[English README](README.en.md)

日本と海外のラスタータイルをプレビューし、QGISのブラウザにXYZタイル接続としてまとめて登録するプラグインです。地理院タイルと日本シームレス地質図V2に加え、OpenStreetMap、NASA、米国、フランス、スイス、オーストリア、ドイツ、オーストラリア、スペイン、オランダ、ノルウェー、台湾、チェコ、アルゼンチンの配信元を収録しています。

## インストールと使い方

1. [配布ZIP](https://github.com/tsujl/qgis-xyz-tile-adder/releases/latest)をダウンロードし、QGISの「プラグインの管理とインストール」→「ZIPからインストール」で選びます。対象はQGIS 3.44～4.xです。
2. 「プラグイン」→「XYZ Tile Adder」→「XYZ Tile Adder」を開きます。ツールバーの地図と＋のアイコンからも開けます。右上で日本語と英語を切り替えられます。
3. 「国・地域」「配信元」「タグ」のタブで絞り込みます。複数タブの条件を組み合わせられます。OSMは「タグ」→「OpenStreetMap（OSM）」で表示できます。
4. タイルにチェックを入れて「追加」を押します。絞り込みで一時的に非表示になった項目も、チェックしていれば追加対象です。
5. ブラウザの「XYZ Tiles」から接続をダブルクリックすると、現在のプロジェクトに表示できます。

同じURLの接続は重複登録せず、同名でURLが異なる場合は連番を付けます。既存接続の名前は言語を切り替えても変わりません。

## 配信元と出典

プレビューは表示中の行について配信元から読み込みます。プレビュー地点と配信元のリンクは各項目で確認できます。日本の年代別空中写真は年代によって収録範囲が異なります。

地図を利用する際は、地図上に配信元指定の出典を表示してください。OpenStreetMapは「© OpenStreetMap contributors」を表示し、[公開タイルの利用方針](https://operations.osmfoundation.org/policies/tiles/)に従ってください。地理院の写真や色別標高図では範囲によって追加の出典表記が必要です。

- [国土地理院](https://maps.gsi.go.jp/development/ichiran.html)・[産総研 地質調査総合センター](https://gbank.gsj.jp/seamless/use.html)
- [OpenStreetMap](https://www.openstreetmap.org/copyright)・[NASA Earthdata](https://nasa-gibs.github.io/gibs-api-docs/)・[USGS](https://www.usgs.gov/faqs/what-are-base-map-services-or-urls-used-national-map)
- [IGN France](https://cartes.gouv.fr/explorer-les-cartes/)・[swisstopo](https://docs.geo.admin.ch/visualize-data/xyz.html)・[basemap.at](https://basemap.at/)・[BKG](https://sgx.geodatenzentrum.de/web_public/gdz/dokumentation/deu/topplusopen.pdf)・[Geoscience Australia](https://www.ga.gov.au/scientific-topics/national-location-information/topographic-maps)
- [スペイン IGN / PNOA](https://pnoa.ign.es/pnoa-imagen/visualizadores-y-servicios-web)・[カタルーニャ ICGC](https://www.icgc.cat/)・[オランダ PDOK](https://www.pdok.nl/ogc-webservices/-/article/pdok-luchtfoto-rgb-open-)・[ノルウェー Kartverket](https://cache.kartverket.no/)・[台湾 NLSC](https://maps.nlsc.gov.tw/S09SOA/pro/Wmts_ajax_main.jsp)
- [チェコ ČÚZK](https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer)・[アルゼンチン IGN](https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/ServiciosOGC)・[ニューサウスウェールズ州 Spatial Services](https://portal.spatial.nsw.gov.au/aid/tile/rest/services/NSWWebImagery/MapServer)

## ライセンス

プラグインのソースコードは GPL-2.0-or-later です。[ライセンス全文](LICENSE)・[第三者素材と地図タイルの出典](THIRD_PARTY_NOTICES.md)
