"""公開されている動画の数字を読む（YouTube Data API。キーは環境変数 YOUTUBE_API_KEY。値は表示しない）。 yt.py チャンネルID|@ハンドル|検索:名前"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
def get(path, **p):
    q = urllib.parse.urlencode({**p, "key": os.environ["YOUTUBE_API_KEY"]})
    try: return json.load(urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/{path}?{q}", timeout=20))
    except urllib.error.HTTPError as e: raise SystemExit(f"{path} {e.code} " + json.loads(e.read()).get("error", {}).get("message", "")[:200].replace(os.environ["YOUTUBE_API_KEY"], "***"))
def channel(a):
    if a.startswith("検索:"): return [(i["id"]["channelId"], i["snippet"]["title"]) for i in get("search", part="snippet", type="channel", q=a[3:], maxResults=8)["items"]]
    d = get("channels", part="snippet,statistics,contentDetails", **({"forHandle": a} if a[0] == "@" else {"id": a}))
    return d["items"][0]
def videos(c):
    ids, tok = [], ""
    while True:
        d = get("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, **({"pageToken": tok} if tok else {})); ids += [i["contentDetails"]["videoId"] for i in d["items"]]; tok = d.get("nextPageToken")
        if not tok: break
    out = []
    for i in range(0, len(ids), 50): out += get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]
    return out
if __name__ == "__main__":
    a = sys.argv[1]
    if a.startswith("検索:"): [print(*x) for x in channel(a)]
    else:
        c = channel(a); print(c["snippet"]["title"], c["statistics"]); V = videos(c); json.dump(dict(channel=c, videos=V), open("youtube.json", "w"), ensure_ascii=False, indent=1)
        for v in sorted(V, key=lambda v: v["snippet"]["publishedAt"]): print(v["id"], v["snippet"]["publishedAt"][:16], v["contentDetails"]["duration"], *(v["statistics"].get(k, "-") for k in ("viewCount", "likeCount", "commentCount")), v["snippet"]["title"][:60])
