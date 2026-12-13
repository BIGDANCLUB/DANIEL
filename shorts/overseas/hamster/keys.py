from shots import *


def keys():
    atlas = Image.new("RGB", (1080, 1920), CREAM)
    d = ImageDraw.Draw(atlas)
    title(d, 540, 98, 33, "PAWS & PLANS    /    HM-002", TEAL)
    title(d, 540, 193, 76, "A Syrian hamster’s home")
    for i, (fn, head, label, word) in enumerate(
        [
            (lambda: overview(0, 0.4, 0.92, 1080), "PET STORE", "", "cage"),
            (lambda: cut(0.11, 0.98, 1080), "UNDERGROUND", "DEEP BEDDING", "bedding"),
            (lambda: compare(0.05, 0.5, 1080), "SIDE VIEW", "BIGGER WHEEL", "wheel"),
            (lambda: den(0.13, 0.65, 1080), "DAYTIME", "HIDEOUT", "hideout"),
            (lambda: plan(0.05, 0.96, 1080), "FLOOR SPACE", "", "centimeters"),
            (lambda: overview(8, 0.1, 0.7, 1080), "NIGHTTIME", "ROOM TO ROAM", "roam"),
        ]
    ):
        c = fn()
        c.label(head, "heading", (540, 206 if i == 2 else 249))
        if label:
            c.label(label, "name", (540, 305 if i == 2 else 418))
        c.label(word)
        c.image.save(LOOK / f"k{i+1}.png")
        atlas.paste(
            c.image.resize((360, 640), Image.Resampling.LANCZOS),
            (360 * (i % 3), 310 + 772 * (i // 3)),
        )
        title(
            d,
            180 + 360 * (i % 3),
            1005 + 772 * (i // 3),
            30,
            [
                "Pet store cage",
                "Burrow",
                "Back position",
                "Inside the hide",
                "Floor space",
                "New home",
            ][i],
            TEAL,
        )
    atlas.save(LOOK / "keys.png")


if __name__ == "__main__":
    keys()
