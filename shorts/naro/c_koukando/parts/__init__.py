"""24fps。字幕・効果音・演出時刻は各カットの先頭を0秒とする。"""

from dataclasses import dataclass
from pathlib import Path

FPS = 24
OUT = Path(__file__).resolve().parents[1] / "out"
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

    @property
    def part(self):
        prefix, sep, _ = self.name.partition("_")
        return prefix if sep else "p01"

    @property
    def timing(self):
        return [
            self.frames,
            [[start, end, who] for start, end, who, _ in self.captions],
        ]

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


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)
