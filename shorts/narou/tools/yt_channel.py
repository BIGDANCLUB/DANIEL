#!/usr/bin/env python3
"""チャンネルの動画一覧（題名・再生数・長さ・概要欄・サムネ）を YouTube Data API で集める。
使い方: python3 yt_channel.py @isekaibara
キーは環境変数 YOUTUBE_API_KEY（値は表示しない）。結果は ../ref/channel.json と channel.md
"""
import json, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "ref")
KEY = os.environ["YOUTUBE_API_KEY"]


def api(path, **q):
    q["key"] = KEY
    url = f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def secs(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def main():
    handle = sys.argv[1]
    ch = api("channels", part="snippet,statistics,contentDetails", forHandle=handle)["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        q = dict(part="contentDetails", playlistId=uploads, maxResults=50)
        if tok:
            q["pageToken"] = tok
        r = api("playlistItems", **q)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vids = []
    for i in range(0, len(ids), 50):
        r = api("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for v in r["items"]:
            sn = v["snippet"]
            th = sn["thumbnails"]
            vids.append({
                "id": v["id"], "title": sn["title"], "published": sn["publishedAt"][:10],
                "views": int(v["statistics"].get("viewCount", 0)),
                "likes": int(v["statistics"].get("likeCount", 0)),
                "comments": int(v["statistics"].get("commentCount", 0)),
                "sec": secs(v["contentDetails"]["duration"]),
                "tags": sn.get("tags", []),
                "description": sn.get("description", ""),
                "thumb": (th.get("maxres") or th.get("high") or th.get("default"))["url"],
            })
    os.makedirs(REF, exist_ok=True)
    info = {"channel": {"id": ch["id"], "title": ch["snippet"]["title"],
                        "description": ch["snippet"]["description"],
                        "published": ch["snippet"]["publishedAt"][:10],
                        **{k: ch["statistics"].get(k) for k in ("subscriberCount", "viewCount", "videoCount")}},
            "videos": vids}
    json.dump(info, open(os.path.join(REF, "channel.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(REF, "channel.md"), "w") as f:
        c = info["channel"]
        f.write(f"# {c['title']}（{handle}）\n\n登録者 {c['subscriberCount']} / 総再生 {c['viewCount']} / 動画 {c['videoCount']} / 開設 {c['published']}\n\n{c['description']}\n\n")
        f.write("| # | 公開 | 再生数 | 長さ | 題名 | ID |\n|---|---|---|---|---|---|\n")
        for n, v in enumerate(sorted(vids, key=lambda v: -v["views"]), 1):
            f.write(f"| {n} | {v['published']} | {v['views']:,} | {v['sec']//60}:{v['sec']%60:02d} | {v['title']} | {v['id']} |\n")
    print(len(vids), "本")


main()
