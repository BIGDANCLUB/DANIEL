#!/bin/bash
# MakeHuman の人体データ（CC0）を /home/user/mh/mh に取ってくる（human.py が使う）
set -e
mkdir -p /home/user/mh && cd /home/user/mh
[ -d mh ] || git clone -q --depth 1 --filter=blob:none --sparse https://github.com/makehumancommunity/makehuman mh
cd mh && git sparse-checkout set makehuman/data/3dobjs makehuman/data/rigs makehuman/data/targets/macrodetails
