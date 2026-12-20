"""24fps。字幕・効果音・演出時刻は各カットの先頭を0秒とする。"""

from dataclasses import dataclass
from pathlib import Path

FPS = 24
OUT = Path(__file__).resolve().parent / "out"
FONT = OUT.parents[2] / "fonts/MPLUSRounded1c-ExtraBold.ttf"


@dataclass(frozen=True)
class Shot:
    name: str
    frames: int
    place: str
    actor: str | None
    fx: str
    captions: tuple = ()  # (start, end, speaker, text) 改行は字幕用
    sounds: tuple = ()  # (time, effect)
    blinks: tuple = ()

    def lines(self):
        for i, cue in enumerate(self.captions, 1):
            yield (f"{self.name}_{i:02}", *cue)

    def cue(self, effect):
        return next(t for t, name in self.sounds if name == effect)

    @property
    def seconds(self):
        return self.frames / FPS


ROOF = "夕やけの屋上"
NIGHT = "自分の部屋"
DAY = "朝の台所"
GIRL = "まどか"
BOY = "あなた"
APP = "アプリ"
MOM = "母"
SHOTS = [
    Shot(
        "s01",
        96,
        ROOF,
        GIRL,
        "gold",
        ((0.35, 3.8, "N", "その数字は、最初からおかしかった。"),),
        ((0, "gleam"),),
        (3.12,),
    ),
    Shot("s02", 72, ROOF, BOY, "lookup", sounds=((0.64, "hit"),), blinks=(0.48, 2.45)),
    Shot("s03", 96, ROOF, None, "crack", sounds=((1.08, "crack"), (2.49, "tick"))),
    Shot("s04", 72, ROOF, BOY, "doubt", ((0.43, 2.72, BOY, "え……こわれた？"),), blinks=(1.16,)),
    Shot(
        "s05",
        120,
        ROOF,
        GIRL,
        "infinity",
        sounds=((0.32, "shatter"), (1.44, "gather"), (3.14, "hit"), (3.18, "gleam")),
        blinks=(0.46,),
    ),
    Shot(
        "s06",
        120,
        ROOF,
        GIRL,
        "smile",
        ((1.37, 3.64, GIRL, "やっと気づいた？"),),
        ((4.32, "wash"),),
        (0.79, 3.92),
    ),
    Shot(
        "s07",
        96,
        "時間転換",
        None,
        "title",
        ((0.08, 3.95, "N", "これは、ぼくが数字にふり回された、\n1か月の話だ。"),),
        ((0.48, "gleam"),),
    ),
    Shot(
        "s08",
        144,
        NIGHT,
        BOY,
        "install",
        (
            (0.82, 3.68, APP, "「スキメーター」を\nインストールしました。"),
            (3.74, 5.92, BOY, "え？　なにも押してないけど。"),
        ),
        ((0.62, "ping"),),
        (0.24, 1.09, 3.57, 5.6),
    ),
    Shot(
        "s09",
        120,
        NIGHT,
        None,
        "delete",
        (
            (0.03, 2.10, "N", "消せない。あやしい。"),
            (2.10, 4.97, "N", "でも、ねむかったので、そのままねた。"),
        ),
        ((0.74, "deny"), (2.08, "deny")),
    ),
    Shot("s10", 144, DAY, MOM, "pop", ((3.04, 5.55, BOY, "……なんだ、あれ。"),), ((1.58, "pop"),)),
    Shot(
        "s11",
        192,
        DAY,
        BOY,
        "explain",
        (
            (0.24, 2.31, APP, "好感度を表示します。"),
            (2.31, 6.48, APP, "数字は、その人が「あなた」を\nどれくらい好きか。"),
            (6.48, 7.96, APP, "0から100まで。"),
        ),
        ((0.12, "ping"), (6.47, "pop")),
        (0.75, 2.09, 5.87, 7.4),
    ),
    Shot(
        "s12",
        168,
        DAY,
        MOM,
        "sway",
        (
            (0.10, 2.50, "N", "母さんが78。"),
            (2.50, 5.05, "N", "高いのか低いのか分からないけど、"),
            (5.05, 6.95, "N", "ちょっと安心した。"),
        ),
        ((4.81, "gleam"),),
    ),
]
BY_NAME = {s.name: s for s in SHOTS}


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)
