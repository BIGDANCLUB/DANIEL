"""都内23駅（一次資料）の増減を人数順に出す"""
import sys;sys.argv=['x','']
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build_dataset import T
for s,d in sorted(T.items(),key=lambda x:-(x[1][2024]-x[1][2001])):
    pk=max(d,key=d.get);print(f"{s}\t{d[2001]:,}\t{d[2019]:,}\t{d[2024]:,}\t{d[2024]-d[2001]:+,}\t{(d[2024]/d[2001]-1)*100:+.1f}%\tピーク{pk}\t{len(d)}年分")
