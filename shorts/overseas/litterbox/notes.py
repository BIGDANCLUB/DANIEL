"""Generate the bilingual continuity sheet directly from the recording script."""

from script import LINES
from studio import HERE


def write(start=None):
    report = HERE / "REPORT.md"
    header = (
        report.read_text().split("## 台本と場面")[0]
        if report.exists()
        else "# LB-007　ただのプラスチックの箱を、猫のトイレにする方法\n\n"
    )
    rows = [
        "## 台本と場面",
        "",
        "英語は読み上げ順です。番号は [事実の表](FACTS.md) に対応します。場面名は部分描画に使います。\n",
        "|開始秒|場面|英語|日本語の意味|FACTS|",
        "|---:|---|---|---|---|",
    ]
    for j, row in enumerate(LINES):
        stamp = f"{start[j]/30:.2f}" if start is not None else "—"
        rows.append("|" + stamp + "|{scene}|{text}|{meaning}|{facts}|".format(**row))
    report.write_text(header + "\n".join(rows) + "\n")


if __name__ == "__main__":
    if (HERE / "timing.json").exists():
        from film import START

        write(START)
    else:
        write()
