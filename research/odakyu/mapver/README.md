# 小田急線 MAP 版の作り方

1. 地図：`video/tools/near_all.sh` → `ov_convert.py` → `tokaido_prepare.py` → `tokaido_city.py`、`tokaido_atlas.py`、`tokaido_wide.py`、`tokaido_near.py`、`tokaido_fringe.py`、`tokaido_styles.py`、`route_make.py`
2. `mapver/tools/inset_map.py`（ワイプの下地）
3. 声：`tools/voice_dict.py` → `tools/tts_voicevox.py`（VOICEVOX 青山龍星、1.12 倍）
4. `make_map.py`（時刻・数字・字幕） → `tools/map_audio.py`（声＋効果音＋BGM。`se/` と `bgm/` は公開しない）
5. `tools/render.py --still 秒…`／`--range 始 終`／`--all`
   - GPU の無い Linux では 1 露光＋4 倍の輪郭処理になる。`RENDER_FPS=30` で毎秒 30 コマ。
   - Windows（GPU あり）では前作と同じ 16 露光・毎秒 60 コマ。

`graphics/channel_icon_ekimachi3d.png` は仮のもの。本物に差し替える。
