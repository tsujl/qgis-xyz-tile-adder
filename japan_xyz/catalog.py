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

    def display_name(self, language):
        return self.name if language == "ja" else self.english_name

    def preview_url(self):
        latitude, longitude = PLACES[self.preview_place][:2]
        scale = 2 ** self.preview_zoom
        x = int((longitude + 180) / 360 * scale)
        y = int((1 - asinh(tan(radians(latitude))) / pi) / 2 * scale)
        return self.url.format(z=self.preview_zoom, x=x, y=y)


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
}

TAGS = {
    "地図": ("地図", "Basemap"),
    "空中写真": ("空中・衛星画像", "Aerial and satellite imagery"),
    "地形": ("地形", "Terrain"),
    "地質": ("地質", "Geology"),
    "archive": ("年代別・歴史資料", "Historical imagery"),
    "osm": ("OpenStreetMap（OSM）", "OpenStreetMap (OSM)"),
}

OSM_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
NASA_SOURCE = "https://nasa-gibs.github.io/gibs-api-docs/"
USGS = "https://basemap.nationalmap.gov/arcgis/rest/services/"
IGN = "https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0"
IGN_GRID = "&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}"
SWISS = "https://wmts.geo.admin.ch/1.0.0/"


def worldwide(name, english, category, url, zooms, publisher, region, source, place, credit, tags=()):
    minimum, maximum, preview = zooms
    return Tile(name, category, url, minimum, maximum, PUBLISHERS[publisher][0], source,
                preview, place, credit, english, region, publisher, tags, credit)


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
