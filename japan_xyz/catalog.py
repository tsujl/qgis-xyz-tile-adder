# SPDX-License-Identifier: GPL-2.0-or-later

from dataclasses import dataclass
from math import asinh, pi, radians, tan


GSI_SOURCE = "https://maps.gsi.go.jp/development/ichiran.html"
GSJ_SOURCE = "https://gbank.gsj.jp/seamless/use.html"


@dataclass(frozen=True)
class Tile:
    name: str
    category: str
    url: str
    min_zoom: int
    max_zoom: int
    source: str
    source_url: str
    preview_zoom: int
    preview_place: str = "東京"
    credit: str = ""
    english_name: str = ""
    region: str = "JP"
    publisher: str = "GSI"
    tags: tuple = ()
    english_credit: str = ""
    description: str = ""
    english_description: str = ""

    def display_name(self, language):
        return self.name if language == "ja" else self.english_name

    def display_description(self, language):
        if language == "ja":
            return self.description
        return self.english_description

    def preview_url(self):
        latitude, longitude = PLACES[self.preview_place][:2]
        scale = 2 ** self.preview_zoom
        x = int((longitude + 180) / 360 * scale)
        y = int((1 - asinh(tan(radians(latitude))) / pi) / 2 * scale)
        return self.url.format(z=self.preview_zoom, x=x, y=y, **{"-y": scale - 1 - y})


def gsi(name, english, category, path, minimum, maximum, zoom, place="東京", credit="", english_credit="", tags=()):
    return Tile(
        f"地理院｜{name}", category,
        "https://cyberjapandata.gsi.go.jp/xyz/" + path,
        minimum, maximum, "国土地理院", GSI_SOURCE, zoom, place, credit,
        f"GSI | {english}", tags=tags, english_credit=english_credit,
    )


TILES = (
    gsi("標準地図", "Standard Map", "地図", "std/{z}/{x}/{y}.png", 2, 18, 15),
    gsi("淡色地図", "Pale Map", "地図", "pale/{z}/{x}/{y}.png", 2, 18, 15),
    gsi("白地図", "Blank Map", "地図", "blank/{z}/{x}/{y}.png", 5, 14, 14),
    gsi("写真", "Seamless Imagery", "空中写真", "seamlessphoto/{z}/{x}/{y}.jpg", 2, 18, 15,
        credit="衛星画像の追加出典は、利用範囲に応じて地理院タイル一覧を参照",
        english_credit="See the GSI catalog for additional satellite imagery credits."),
    gsi("空中写真 1987～1990年", "Aerial Imagery 1987–1990", "空中写真", "gazo4/{z}/{x}/{y}.jpg", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1984～1986年", "Aerial Imagery 1984–1986", "空中写真", "gazo3/{z}/{x}/{y}.jpg", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1979～1983年", "Aerial Imagery 1979–1983", "空中写真", "gazo2/{z}/{x}/{y}.jpg", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1974～1978年", "Aerial Imagery 1974–1978", "空中写真", "gazo1/{z}/{x}/{y}.jpg", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1961～1969年", "Aerial Imagery 1961–1969", "空中写真", "ort_old10/{z}/{x}/{y}.png", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1945～1950年", "Aerial Imagery 1945–1950", "空中写真", "ort_USA10/{z}/{x}/{y}.png", 10, 17, 15, tags=("archive",)),
    gsi("空中写真 1936～1942年頃", "Aerial Imagery c. 1936–1942", "空中写真",
        "ort_riku10/{z}/{x}/{y}.png", 13, 18, 15, tags=("archive",)),
    gsi("空中写真 1928年頃（大阪）", "Aerial Imagery c. 1928 (Osaka)", "空中写真",
        "ort_1928/{z}/{x}/{y}.png", 13, 18, 15, "大阪", tags=("archive",)),
    gsi("電子国土基本図 オルソ画像", "Digital Japan Basic Map Orthophotos", "空中写真",
        "ort/{z}/{x}/{y}.jpg", 14, 18, 15),
    gsi("治水地形分類図", "Flood Control Landform Classification Map", "地形",
        "lcmfc2/{z}/{x}/{y}.png", 11, 16, 14, "荒川"),
    gsi("明治期の低湿地", "Meiji-era Low Wetlands", "地形",
        "swale/{z}/{x}/{y}.png", 10, 16, 14, "荒川", tags=("archive",)),
    gsi("数値地図25000（土地条件）", "1:25,000 Land Condition Map", "地形",
        "lcm25k_2012/{z}/{x}/{y}.png", 10, 16, 14, "荒川"),
    gsi("火山基本図", "Volcano Base Map", "地形",
        "vbmd_bm/{z}/{x}/{y}.png", 11, 18, 14, "箱根"),
    gsi("色別標高図", "Color-coded Elevation Map", "地形", "relief/{z}/{x}/{y}.png", 5, 15, 12, "箱根",
        "海域部は海上保安庁海洋情報部の資料を使用して作成",
        "Offshore areas use data from the Hydrographic and Oceanographic Department, Japan Coast Guard."),
    gsi("陰影起伏図", "Hillshade", "地形", "hillshademap/{z}/{x}/{y}.png", 2, 16, 12, "箱根"),
    gsi("傾斜量図", "Slope Map", "地形", "slopemap/{z}/{x}/{y}.png", 3, 15, 12, "箱根"),
    Tile("産総研｜20万分の1日本シームレス地質図V2", "地質",
         "https://gbank.gsj.jp/seamless/v2/api/1.2.1/tiles/{z}/{y}/{x}.png",
         0, 13, "産総研 地質調査総合センター", GSJ_SOURCE, 11, "箱根",
         english_name="GSJ | Seamless Digital Geological Map of Japan V2", publisher="GSJ"),
)

PLACES = {
    "珠洲": (37.440, 137.302, "Suzu"),
    "輪島": (37.396, 136.895, "Wajima"),
    "門前": (37.287, 136.766, "Monzen"),
    "穴水": (37.231, 136.906, "Anamizu"),
    "七尾": (37.043, 136.966, "Nanao"),
    "プラハ": (50.087, 14.421, "Prague"),
    "ブエノスアイレス": (-34.604, -58.382, "Buenos Aires"),
    "シドニー": (-33.859, 151.208, "Sydney"),
    "大阪": (34.687, 135.526, "Osaka"),
    "荒川": (35.768, 139.825, "Arakawa River"),
    "マドリード": (40.417, -3.704, "Madrid"),
    "バルセロナ": (41.403, 2.174, "Barcelona"),
    "アムステルダム": (52.373, 4.893, "Amsterdam"),
    "オスロ": (59.914, 10.743, "Oslo"),
    "台北": (25.043, 121.518, "Taipei"),
    "東京": (35.682, 139.757, "Tokyo"),
    "箱根": (35.232, 139.029, "Hakone"),
    "ロンドン": (51.507, -0.128, "London"),
    "ニュージーランド": (-43.7, 170.2, "New Zealand"),
    "ヨセミテ": (37.745, -119.59, "Yosemite"),
    "パリ": (48.855, 2.346, "Paris"),
    "ツェルマット": (46.021, 7.747, "Zermatt"),
    "ウィーン": (48.208, 16.374, "Vienna"),
    "キャンベラ": (-35.282, 149.128, "Canberra"),
    "ベルリン": (52.520, 13.405, "Berlin"),
}

REGIONS = {
    "CZ": ("チェコ", "Czechia"),
    "AR": ("アルゼンチン", "Argentina"),
    "ES": ("スペイン", "Spain"),
    "NL": ("オランダ", "Netherlands"),
    "NO": ("ノルウェー", "Norway"),
    "TW": ("台湾", "Taiwan"),
    "JP": ("日本", "Japan"),
    "global": ("全世界", "Global"),
    "US": ("米国", "United States"),
    "FR": ("フランス", "France"),
    "CH": ("スイス", "Switzerland"),
    "AT": ("オーストリア", "Austria"),
    "AU": ("オーストラリア", "Australia"),
    "DE": ("ドイツ", "Germany"),
}

PUBLISHERS = {
    "CUZK": ("チェコ測量地籍局（ČÚZK）", "Czech Office for Surveying, Mapping and Cadastre (ČÚZK)"),
    "IGN-AR": ("アルゼンチン国土地理院（IGN）", "National Geographic Institute of Argentina (IGN)"),
    "NSW": ("ニューサウスウェールズ州 Spatial Services", "NSW Spatial Services"),
    "IGN-ES": ("スペイン国土地理院（IGN）", "National Geographic Institute of Spain (IGN)"),
    "ICGC": ("カタルーニャ地図地質研究所（ICGC）", "Cartographic and Geological Institute of Catalonia (ICGC)"),
    "PDOK": ("オランダ公共地理情報サービス（PDOK）", "PDOK Netherlands"),
    "Kartverket": ("ノルウェー地図庁（Kartverket）", "Norwegian Mapping Authority (Kartverket)"),
    "NLSC": ("台湾国土測絵中心（NLSC）", "National Land Surveying and Mapping Center (NLSC)"),
    "GSI": ("国土地理院", "Geospatial Information Authority of Japan (GSI)"),
    "GSJ": ("産総研 地質調査総合センター", "Geological Survey of Japan (GSJ), AIST"),
    "OSMF": ("OpenStreetMap財団", "OpenStreetMap Foundation"),
    "NASA": ("NASA Earthdata", "NASA Earthdata"),
    "USGS": ("米国地質調査所（USGS）", "U.S. Geological Survey (USGS)"),
    "IGN": ("フランス国土地理院（IGN）", "IGN France"),
    "swisstopo": ("swisstopo", "swisstopo"),
    "basemap.at": ("basemap.at", "basemap.at"),
    "GA": ("オーストラリア地球科学機構", "Geoscience Australia"),
    "BKG": ("ドイツ連邦地図測地庁（BKG）", "German Federal Agency for Cartography and Geodesy (BKG)"),
    "Esri": ("Esri", "Esri"),
    "EOX": ("EOX IT Services", "EOX IT Services"),
    "OpenTopoMap": ("OpenTopoMap", "OpenTopoMap"),
    "OSM-FR": ("OpenStreetMap France", "OpenStreetMap France"),
}

TAGS = {
    "地図": ("地図", "Basemap"),
    "空中写真": ("空中・衛星画像", "Aerial and satellite imagery"),
    "地形": ("地形", "Terrain"),
    "地質": ("地質", "Geology"),
    "disaster": ("災害記録", "Disaster imagery"),
    "archive": ("年代別・歴史資料", "Historical maps and imagery"),
    "osm": ("OpenStreetMap（OSM）", "OpenStreetMap (OSM)"),
    "satellite": ("衛星画像", "Satellite imagery"),
    "overlay": ("透過オーバーレイ", "Transparent overlay"),
    "cycling": ("自転車", "Cycling"),
    "ocean": ("海洋・海底地形", "Ocean and bathymetry"),
    "light": ("明色", "Light style"),
    "dark": ("暗色", "Dark style"),
    "open": ("オープンライセンス", "Open licence"),
    "noncommercial": ("非商用向け", "Non-commercial use"),
    "terms": ("配信元の利用条件を確認", "Check provider terms"),
}

OSM_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
NASA_SOURCE = "https://nasa-gibs.github.io/gibs-api-docs/"
USGS = "https://basemap.nationalmap.gov/arcgis/rest/services/"
IGN = "https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0"
IGN_GRID = "&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}"
SWISS = "https://wmts.geo.admin.ch/1.0.0/"


def worldwide(name, english, category, url, zooms, publisher, region, source, place, credit,
              tags=(), description="", english_description=""):
    minimum, maximum, preview = zooms
    return Tile(name, category, url, minimum, maximum, PUBLISHERS[publisher][0], source,
                preview, place, credit, english, region, publisher, tags, credit,
                description, english_description)


TILES += (
    worldwide("OpenStreetMap 標準地図", "OpenStreetMap Standard", "地図", OSM_URL,
              (0, 19, 14), "OSMF", "global", "https://www.openstreetmap.org/copyright",
              "ロンドン", "© OpenStreetMap contributors", ("osm",)),
    worldwide("NASA | ブルーマーブル", "NASA | Blue Marble", "空中写真",
              "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/"
              "default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg",
              (0, 8, 7), "NASA", "global", NASA_SOURCE, "ニュージーランド", "NASA EOSDIS GIBS"),
    worldwide("USGS | 地形図", "USGS | Topographic Map", "地形",
              USGS + "USGSTopo/MapServer/tile/{z}/{y}/{x}", (0, 16, 13), "USGS", "US",
              USGS + "USGSTopo/MapServer", "ヨセミテ", "USGS The National Map"),
    worldwide("USGS | 空中写真", "USGS | Imagery Only", "空中写真",
              USGS + "USGSImageryOnly/MapServer/tile/{z}/{y}/{x}", (0, 19, 14), "USGS", "US",
              USGS + "USGSImageryOnly/MapServer", "ヨセミテ", "USGS The National Map"),
    worldwide("IGN | フランス標準地図", "IGN | Plan IGN", "地図",
              IGN + "&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&FORMAT=image%2Fpng" + IGN_GRID,
              (0, 18, 15), "IGN", "FR", "https://cartes.gouv.fr/explorer-les-cartes/",
              "パリ", "© IGN France"),
    worldwide("IGN | フランス空中写真", "IGN | Aerial Imagery", "空中写真",
              IGN + "&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&FORMAT=image%2Fjpeg" + IGN_GRID,
              (0, 18, 15), "IGN", "FR", "https://cartes.gouv.fr/explorer-les-cartes/",
              "パリ", "© IGN France"),
    worldwide("swisstopo | スイス国土基本図", "swisstopo | National Map", "地図",
              SWISS + "ch.swisstopo.pixelkarte-farbe/default/current/3857/{z}/{x}/{y}.jpeg",
              (2, 18, 14), "swisstopo", "CH", "https://docs.geo.admin.ch/visualize-data/xyz.html",
              "ツェルマット", "© swisstopo"),
    worldwide("swisstopo | SWISSIMAGE", "swisstopo | SWISSIMAGE", "空中写真",
              SWISS + "ch.swisstopo.swissimage/default/current/3857/{z}/{x}/{y}.jpeg",
              (2, 19, 15), "swisstopo", "CH", "https://docs.geo.admin.ch/visualize-data/xyz.html",
              "ツェルマット", "© swisstopo"),
    worldwide("basemap.at | オーストリア背景地図", "basemap.at | Austria Basemap", "地図",
              "https://mapsneu.wien.gv.at/basemap/geolandbasemap/normal/google3857/{z}/{y}/{x}.png",
              (0, 19, 15), "basemap.at", "AT", "https://basemap.at/", "ウィーン", "© basemap.at"),
    worldwide("Geoscience Australia | オーストラリア地形図", "Geoscience Australia | Topographic Map", "地形",
              "https://services.ga.gov.au/gis/rest/services/Topographic_Base_Map/MapServer/tile/{z}/{y}/{x}",
              (0, 16, 12), "GA", "AU", "https://services.ga.gov.au/gis/rest/services/Topographic_Base_Map/MapServer",
              "キャンベラ", "© Commonwealth of Australia (Geoscience Australia) · CC BY 4.0"),
    worldwide("BKG | TopPlusOpen グレー", "BKG | TopPlusOpen Grayscale", "地図",
              "https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web_grau/default/"
              "WEBMERCATOR/{z}/{y}/{x}.png", (0, 18, 15), "BKG", "DE",
              "https://sgx.geodatenzentrum.de/web_public/gdz/dokumentation/deu/topplusopen.pdf",
              "ベルリン", "© BKG · TopPlusOpen"),
)

ICGC_RELIEF = "https://geoserveis.icgc.cat/icgc_ombres_muntanya/noutm/wmts/"
ICGC_SOURCE = (
    "https://www.icgc.cat/en/Geoinformation-and-Maps/Online-services-Geoservices/"
    "WMS-and-tiles-Reference-cartography/Fast-WMSWMTS-shaded-relief/"
    "WMTS-shaded-relief-non-UTM-coordinates"
)
PDOK_SOURCE = "https://www.pdok.nl/ogc-webservices/-/article/pdok-luchtfoto-rgb-open-"
NLSC_SOURCE = "https://maps.nlsc.gov.tw/S09SOA/pro/Wmts_ajax_main.jsp"

TILES += (
    worldwide("IGN España | PNOA 最新オルソ画像", "IGN Spain | PNOA Current Orthophotos", "空中写真",
              "https://tms-pnoa-ma.idee.es/1.0.0/pnoa-ma/{z}/{x}/{-y}.jpeg",
              (0, 19, 15), "IGN-ES", "ES", "https://pnoa.ign.es/pnoa-imagen/visualizadores-y-servicios-web",
              "マドリード", "PNOA provided by © National Geographic Institute of Spain"),
    worldwide("ICGC | カタルーニャ地形図", "ICGC | Catalonia Topographic Map", "地形",
              "https://geoserveis.icgc.cat/icc_mapesmultibase/noutm/wmts/topo/GRID3857/{z}/{x}/{y}.jpeg",
              (7, 18, 14), "ICGC", "ES", "https://www.icgc.cat/", "バルセロナ", "© ICGC"),
    worldwide("ICGC | カタルーニャオルソ画像", "ICGC | Catalonia Orthophotos", "空中写真",
              "https://geoserveis.icgc.cat/icc_mapesmultibase/noutm/wmts/orto/GRID3857/{z}/{x}/{y}.jpeg",
              (7, 19, 15), "ICGC", "ES", "https://www.icgc.cat/", "バルセロナ", "© ICGC"),
    worldwide("ICGC | カタルーニャ陰影起伏図", "ICGC | Catalonia Hillshade", "地形",
              ICGC_RELIEF + "ombres_tclar/GRID3857/{z}/{x}/{y}.jpeg",
              (7, 17, 12), "ICGC", "ES", ICGC_SOURCE, "バルセロナ", "© ICGC"),
    worldwide("PDOK | オランダ空中写真 25 cm", "PDOK | Netherlands Aerial Imagery 25 cm", "空中写真",
              "https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_ortho25/EPSG:3857/{z}/{x}/{y}.jpeg",
              (6, 19, 15), "PDOK", "NL", PDOK_SOURCE, "アムステルダム", "Beeldmateriaal via PDOK"),
    worldwide("Kartverket | ノルウェー地形図", "Kartverket | Norway Topographic Map", "地形",
              "https://cache.kartverket.no/v1/wmts/1.0.0/topo/default/webmercator/{z}/{y}/{x}.png",
              (0, 18, 14), "Kartverket", "NO", "https://cache.kartverket.no/", "オスロ", "© Kartverket"),
    worldwide("Kartverket | ノルウェー地形図 グレー", "Kartverket | Norway Topographic Map Grayscale", "地形",
              "https://cache.kartverket.no/v1/wmts/1.0.0/topograatone/default/webmercator/{z}/{y}/{x}.png",
              (0, 18, 14), "Kartverket", "NO", "https://cache.kartverket.no/", "オスロ", "© Kartverket"),
    worldwide("NLSC | 台湾電子地図", "NLSC | Taiwan e-Map Open Data", "地図",
              "https://wmts.nlsc.gov.tw/wmts/EMAP6_OPENDATA/default/GoogleMapsCompatible/{z}/{y}/{x}",
              (0, 15, 14), "NLSC", "TW", NLSC_SOURCE, "台北", "© NLSC"),
    worldwide("NLSC | 台湾電子地図 等高線付き", "NLSC | Taiwan e-Map with Contours Open Data", "地形",
              "https://wmts.nlsc.gov.tw/wmts/EMAP5_OPENDATA/default/GoogleMapsCompatible/{z}/{y}/{x}",
              (0, 15, 14), "NLSC", "TW", NLSC_SOURCE, "台北", "© NLSC"),
)

ARGENMAP_SOURCE = "https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/ServiciosOGC"
ARGENMAP_TMS = "https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/"
NATIONAL_MAP_SOURCE = "https://www.usgs.gov/faqs/what-are-base-map-services-or-urls-used-national-map"

TILES += (
    worldwide("ČÚZK | チェコ オルソ画像", "ČÚZK | Czech Orthophotos", "空中写真",
              "https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer/tile/{z}/{y}/{x}",
              (0, 20, 15), "CUZK", "CZ", "https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer",
              "プラハ", "© ČÚZK"),
    worldwide("NSW | ニューサウスウェールズ州 空中写真", "NSW | New South Wales Imagery", "空中写真",
              "https://portal.spatial.nsw.gov.au/aid/tile/rest/services/NSWWebImagery/MapServer/tile/{z}/{y}/{x}",
              (0, 19, 15), "NSW", "AU", "https://portal.spatial.nsw.gov.au/aid/tile/rest/services/NSWWebImagery/MapServer",
              "シドニー", "NSW Spatial Services"),
    worldwide("USGS | 陰影起伏図", "USGS | Shaded Relief", "地形",
              USGS + "USGSShadedReliefOnly/MapServer/tile/{z}/{y}/{x}", (0, 16, 13), "USGS", "US",
              NATIONAL_MAP_SOURCE, "ヨセミテ", "USGS The National Map"),
    worldwide("USGS | 水系図", "USGS | Hydrography", "地図",
              USGS + "USGSHydroCached/MapServer/tile/{z}/{y}/{x}", (0, 16, 13), "USGS", "US",
              NATIONAL_MAP_SOURCE, "ヨセミテ", "USGS The National Map"),
)

TILES += tuple(
    worldwide(f"IGN Argentina | Argenmap {japanese}", f"IGN Argentina | Argenmap {english}", category,
              ARGENMAP_TMS + layer + "@EPSG%3A3857@png/{z}/{x}/{-y}.png",
              (0, 18, 13), "IGN-AR", "AR", ARGENMAP_SOURCE, "ブエノスアイレス",
              "© Instituto Geográfico Nacional de la República Argentina")
    for japanese, english, category, layer in (
        ("標準地図", "Standard", "地図", "capabaseargenmap"),
        ("グレー", "Grayscale", "地図", "mapabase_gris"),
        ("地形図", "Topographic", "地形", "mapabase_topo"),
        ("ダーク", "Dark", "地図", "argenmap_oscuro"),
        ("ハイブリッド", "Hybrid", "地図", "mapabase_hibrido"),
    )
)


def tile_search_text(tile):
    """Return a bilingual, normalized search index for a catalog entry."""
    tag_keys = (tile.category, *tile.tags)
    values = [
        tile.name,
        tile.english_name,
        tile.source,
        tile.credit,
        tile.english_credit,
        tile.description,
        tile.english_description,
        *REGIONS.get(tile.region, (tile.region, tile.region)),
        *PUBLISHERS.get(tile.publisher, (tile.publisher, tile.publisher)),
    ]
    for key in tag_keys:
        values.extend(TAGS.get(key, (key, key)))
    return " ".join(str(value).casefold() for value in values if value)


ESRI_SOURCE = "https://www.arcgis.com/home/group.html?id=702026e41f6641fb85da88efe79dc166"
ESRI_BASE = "https://server.arcgisonline.com/ArcGIS/rest/services/"
EOX_SOURCE = "https://maps.eox.at/"
OSM_FR_TERMS = "https://www.openstreetmap.fr/fonds-de-carte/"

TILES += (
    worldwide(
        "OpenStreetMap France", "OpenStreetMap France", "地図",
        "https://a.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png", (0, 20, 14),
        "OSM-FR", "global", OSM_FR_TERMS, "パリ",
        "© OpenStreetMap contributors, tiles by OpenStreetMap France",
        ("osm", "noncommercial"),
        "フランス語圏を意識したOSM背景地図。公開・非営利での適度な利用向け。",
        "An OSM basemap with a French-oriented style; intended for moderate public, non-profit use.",
    ),
    worldwide(
        "Humanitarian OpenStreetMap", "Humanitarian OpenStreetMap", "地図",
        "https://a.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png", (0, 20, 14),
        "OSM-FR", "global", OSM_FR_TERMS, "ロンドン",
        "© OpenStreetMap contributors, Humanitarian OpenStreetMap Team, OpenStreetMap France",
        ("osm", "noncommercial"),
        "道路や建物を強調した人道支援向けのOSMスタイル。",
        "A humanitarian OSM style emphasizing roads and buildings.",
    ),
    worldwide(
        "CyclOSM 自転車地図", "CyclOSM Cycling Map", "地図",
        "https://a.tile-cyclosm.openstreetmap.fr/cyclosm/{z}/{x}/{y}.png", (0, 20, 14),
        "OSM-FR", "global", OSM_FR_TERMS, "ロンドン",
        "CyclOSM, map data © OpenStreetMap contributors",
        ("osm", "cycling", "noncommercial"),
        "自転車経路、道路種別、地形表現を重視したOSM背景地図。",
        "An OSM basemap focused on cycling routes, road classes, and terrain.",
    ),
    worldwide(
        "OpenTopoMap 地形図", "OpenTopoMap Topographic Map", "地形",
        "https://a.tile.opentopomap.org/{z}/{x}/{y}.png", (0, 17, 14),
        "OpenTopoMap", "global", "https://opentopomap.org/about", "ツェルマット",
        "Map data © OpenStreetMap contributors, SRTM; map style © OpenTopoMap (CC BY-SA)",
        ("osm", "open"),
        "OSMとSRTMを用いた等高線・陰影付きの世界地形図。",
        "A global topographic map with contours and hillshade based on OSM and SRTM.",
    ),
)

TILES += (
    worldwide(
        "Esri | World Imagery", "Esri | World Imagery", "空中写真",
        ESRI_BASE + "World_Imagery/MapServer/tile/{z}/{y}/{x}", (0, 19, 14),
        "Esri", "global", ESRI_SOURCE, "東京",
        "Esri, Vantor, Earthstar Geographics, and the GIS User Community",
        ("satellite", "terms"),
        "世界を覆う高解像度の衛星・空中写真。利用時はEsriの条件と表示クレジットを確認。",
        "Global high-resolution satellite and aerial imagery; check Esri terms and service credits.",
    ),
    worldwide(
        "Esri | World Street Map", "Esri | World Street Map", "地図",
        ESRI_BASE + "World_Street_Map/MapServer/tile/{z}/{y}/{x}", (0, 19, 14),
        "Esri", "global", ESRI_SOURCE, "東京", "Sources: Esri and data providers",
        ("terms",), "道路と地名を中心とした世界標準地図。", "A global street and place-name basemap.",
    ),
    worldwide(
        "Esri | World Topographic Map", "Esri | World Topographic Map", "地形",
        ESRI_BASE + "World_Topo_Map/MapServer/tile/{z}/{y}/{x}", (0, 19, 14),
        "Esri", "global", ESRI_SOURCE, "ツェルマット", "Sources: Esri and data providers",
        ("terms",), "地形、土地被覆、道路、水系を組み合わせた世界地形図。",
        "A global topographic basemap combining terrain, land cover, roads, and hydrography.",
    ),
    worldwide(
        "Esri | World Hillshade", "Esri | World Hillshade", "地形",
        ESRI_BASE + "Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}", (0, 16, 13),
        "Esri", "global", ESRI_SOURCE, "ツェルマット", "Sources: Esri and elevation data providers",
        ("terms",), "注記を含まない世界陰影起伏図。", "An unlabeled global hillshade layer.",
    ),
    worldwide(
        "Esri | Light Gray Canvas", "Esri | Light Gray Canvas", "地図",
        ESRI_BASE + "Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}", (0, 16, 13),
        "Esri", "global", ESRI_SOURCE, "ロンドン", "Esri, HERE, Garmin, © OpenStreetMap contributors",
        ("light", "terms"), "主題図の背景に向く淡いグレーの地図。", "A light-gray canvas for thematic mapping.",
    ),
    worldwide(
        "Esri | Dark Gray Canvas", "Esri | Dark Gray Canvas", "地図",
        ESRI_BASE + "Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}", (0, 16, 13),
        "Esri", "global", ESRI_SOURCE, "ロンドン", "Esri, HERE, Garmin, © OpenStreetMap contributors",
        ("dark", "terms"), "明るい主題データを重ねやすい暗色背景地図。", "A dark canvas for bright thematic overlays.",
    ),
    worldwide(
        "Esri | Transportation", "Esri | Transportation Overlay", "地図",
        ESRI_BASE + "Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}", (0, 19, 14),
        "Esri", "global", ESRI_SOURCE, "東京", "Esri, HERE, Garmin, © OpenStreetMap contributors",
        ("overlay", "terms"), "衛星画像などに重ねる透過道路オーバーレイ。", "A transparent road overlay for imagery basemaps.",
    ),
    worldwide(
        "Esri | Boundaries and Places", "Esri | Boundaries and Places Overlay", "地図",
        ESRI_BASE + "Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}", (0, 19, 14),
        "Esri", "global", ESRI_SOURCE, "東京", "Esri, HERE, Garmin, © OpenStreetMap contributors",
        ("overlay", "terms"), "衛星画像などに重ねる境界・地名の透過オーバーレイ。", "A transparent boundaries and labels overlay.",
    ),
    worldwide(
        "Esri | Ocean Basemap", "Esri | Ocean Basemap", "地形",
        ESRI_BASE + "Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}", (0, 16, 9),
        "Esri", "global", ESRI_SOURCE, "ニュージーランド", "Sources: Esri and ocean data providers",
        ("ocean", "terms"), "海底地形と海洋注記を中心とした世界海洋図。", "A global ocean and bathymetric basemap.",
    ),
    worldwide(
        "Esri | National Geographic World Map", "Esri | National Geographic World Map", "地形",
        ESRI_BASE + "NatGeo_World_Map/MapServer/tile/{z}/{y}/{x}", (0, 16, 9),
        "Esri", "global", ESRI_SOURCE, "ニュージーランド", "Sources: Esri and data providers",
        ("terms",), "自然地理を強調したアトラス調の世界地図。", "An atlas-style world map emphasizing physical geography.",
    ),
)

TILES += (
    worldwide(
        "EOX | Sentinel-2 Cloudless 2016", "EOX | Sentinel-2 Cloudless 2016", "空中写真",
        "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg",
        (0, 14, 10), "EOX", "global", EOX_SOURCE, "ニュージーランド",
        "EOxCloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016)",
        ("satellite", "open"), "雲を抑えた2016年のSentinel-2世界モザイク（約10 m）。",
        "A cloud-reduced 2016 global Sentinel-2 mosaic at about 10 m resolution.",
    ),
    worldwide(
        "EOX | Sentinel-2 Cloudless 2025", "EOX | Sentinel-2 Cloudless 2025", "空中写真",
        "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg",
        (0, 14, 10), "EOX", "global", "https://cloudless.eox.at/documentation/license", "ニュージーランド",
        "EOxCloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)",
        ("satellite", "noncommercial"), "雲を抑えた2025年のSentinel-2世界モザイク。無償利用は非商用向け。",
        "A cloud-reduced 2025 global Sentinel-2 mosaic; free use is for non-commercial purposes.",
    ),
    worldwide(
        "EOX | Terrain Light", "EOX | Terrain Light", "地形",
        "https://tiles.maps.eox.at/wmts/1.0.0/terrain-light_3857/default/g/{z}/{y}/{x}.jpg",
        (0, 16, 13), "EOX", "global", EOX_SOURCE, "ツェルマット",
        "Terrain data © OpenStreetMap contributors and others; rendering © EOX",
        ("light",), "地形表現を残した淡色の世界背景地図。", "A light global basemap retaining terrain context.",
    ),
    worldwide(
        "PDOK | BRT 標準", "PDOK | BRT Standard", "地図",
        "https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/standaard/EPSG:3857/{z}/{x}/{y}.png",
        (0, 19, 14), "PDOK", "NL", "https://www.pdok.nl/achtergrondkaarten1", "アムステルダム", "Kadaster",
        ("open",), "オランダの標準背景地図。", "The standard national basemap of the Netherlands.",
    ),
    worldwide(
        "PDOK | BRT グレー", "PDOK | BRT Grayscale", "地図",
        "https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/grijs/EPSG:3857/{z}/{x}/{y}.png",
        (0, 19, 14), "PDOK", "NL", "https://www.pdok.nl/achtergrondkaarten1", "アムステルダム", "Kadaster",
        ("open",), "オランダのグレー背景地図。", "A grayscale national basemap of the Netherlands.",
    ),
    worldwide(
        "PDOK | BRT パステル", "PDOK | BRT Pastel", "地図",
        "https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/pastel/EPSG:3857/{z}/{x}/{y}.png",
        (0, 19, 14), "PDOK", "NL", "https://www.pdok.nl/achtergrondkaarten1", "アムステルダム", "Kadaster",
        ("open", "light"), "主題図に重ねやすいオランダの淡色背景地図。", "A pastel Dutch basemap for thematic overlays.",
    ),
    worldwide(
        "PDOK | BRT 水域", "PDOK | BRT Water", "地図",
        "https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/water/EPSG:3857/{z}/{x}/{y}.png",
        (0, 19, 14), "PDOK", "NL", "https://www.pdok.nl/achtergrondkaarten1", "アムステルダム", "Kadaster",
        ("open",), "水域を強調したオランダの背景地図。", "A Dutch basemap emphasizing water features.",
    ),
    worldwide(
        "basemap.at | オーストリアオルソ画像", "basemap.at | Austria Orthophoto", "空中写真",
        "https://mapsneu.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/{z}/{y}/{x}.jpeg",
        (0, 19, 15), "basemap.at", "AT", "https://basemap.at/", "ウィーン", "Data source: basemap.at",
        ("open",), "オーストリア全域のオルソ画像。", "National orthophotography for Austria.",
    ),
    worldwide(
        "BKG | TopPlusOpen カラー", "BKG | TopPlusOpen Color", "地図",
        "https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web/default/WEBMERCATOR/{z}/{y}/{x}.png",
        (0, 18, 14), "BKG", "DE",
        "https://sgx.geodatenzentrum.de/web_public/gdz/dokumentation/deu/topplusopen.pdf",
        "ベルリン", "© BKG · TopPlusOpen", ("open",),
        "ドイツを中心に欧州を表示するカラー背景地図。", "A color basemap centered on Germany and Europe.",
    ),
)

TILES += tuple(
    gsi(f"能登半島地震 {district} 正射画像（2024-01-{day}）",
        f"Noto Peninsula Earthquake – {english} Orthophotos (2024-01-{day})", "空中写真",
        layer + "/{z}/{x}/{y}.png", 10, 18, 15, place, tags=("disaster",))
    for district, english, place, day, layer in (
        ("輪島東", "East Wajima", "輪島", "02", "20240102noto_wazimahigashi_0102do"),
        ("珠洲", "Suzu", "珠洲", "05", "20240102_noto_suzu_0105do"),
        ("輪島中", "Central Wajima", "輪島", "05", "20240102_noto_wazimanaka_0105do"),
        ("穴水", "Anamizu", "穴水", "05", "20240102_noto_anamizu_0105do"),
        ("七尾", "Nanao", "七尾", "05", "20240102_noto_nanao_0105do"),
        ("輪島中", "Central Wajima", "輪島", "11", "20240102noto_wazimanaka_0111do"),
        ("輪島西", "West Wajima", "門前", "11", "20240102noto_wazimanishi_0111do"),
        ("穴水", "Anamizu", "穴水", "11", "20240102noto_anamizu_0111do"),
        ("輪島東", "East Wajima", "輪島", "14", "20240102noto_wazimahigashi_0114do"),
        ("穴水", "Anamizu", "穴水", "14", "20240102noto_anamizu_0114do"),
        ("穴水", "Anamizu", "穴水", "17", "20240102noto_anamizu_0117do"),
    )
)
