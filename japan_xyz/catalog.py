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

    def preview_url(self):
        latitude, longitude = {"東京": (35.682, 139.757), "箱根": (35.232, 139.029)}[
            self.preview_place
        ]
        scale = 2 ** self.preview_zoom
        x = int((longitude + 180) / 360 * scale)
        y = int((1 - asinh(tan(radians(latitude))) / pi) / 2 * scale)
        return self.url.format(z=self.preview_zoom, x=x, y=y)


def gsi(name, category, path, minimum, maximum, zoom, place="東京", credit=""):
    return Tile(
        f"地理院｜{name}", category,
        "https://cyberjapandata.gsi.go.jp/xyz/" + path,
        minimum, maximum, "国土地理院", GSI_SOURCE, zoom, place, credit,
    )


TILES = (
    gsi("標準地図", "地図", "std/{z}/{x}/{y}.png", 2, 18, 15),
    gsi("淡色地図", "地図", "pale/{z}/{x}/{y}.png", 2, 18, 15),
    gsi("白地図", "地図", "blank/{z}/{x}/{y}.png", 5, 14, 14),
    gsi("写真", "空中写真", "seamlessphoto/{z}/{x}/{y}.jpg", 2, 18, 15,
        credit="衛星画像の追加出典は、利用範囲に応じて地理院タイル一覧を参照"),
    gsi("空中写真 1987～1990年", "空中写真", "gazo4/{z}/{x}/{y}.jpg", 10, 17, 15),
    gsi("空中写真 1984～1986年", "空中写真", "gazo3/{z}/{x}/{y}.jpg", 10, 17, 15),
    gsi("空中写真 1979～1983年", "空中写真", "gazo2/{z}/{x}/{y}.jpg", 10, 17, 15),
    gsi("空中写真 1974～1978年", "空中写真", "gazo1/{z}/{x}/{y}.jpg", 10, 17, 15),
    gsi("空中写真 1961～1969年", "空中写真", "ort_old10/{z}/{x}/{y}.png", 10, 17, 15),
    gsi("空中写真 1945～1950年", "空中写真", "ort_USA10/{z}/{x}/{y}.png", 10, 17, 15),
    gsi("色別標高図", "地形", "relief/{z}/{x}/{y}.png", 5, 15, 12, "箱根",
        "海域部は海上保安庁海洋情報部の資料を使用して作成"),
    gsi("陰影起伏図", "地形", "hillshademap/{z}/{x}/{y}.png", 2, 16, 12, "箱根"),
    gsi("傾斜量図", "地形", "slopemap/{z}/{x}/{y}.png", 3, 15, 12, "箱根"),
    Tile("産総研｜20万分の1日本シームレス地質図V2", "地質",
         "https://gbank.gsj.jp/seamless/v2/api/1.2.1/tiles/{z}/{y}/{x}.png",
         5, 13, "産総研 地質調査総合センター", GSJ_SOURCE, 11, "箱根"),
)
