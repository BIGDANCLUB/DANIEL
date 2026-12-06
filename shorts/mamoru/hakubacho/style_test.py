"""絵柄の試し：参考元と同じような構図を3枚（1：女性の全身、2：男のうしろから、3：ホームの引き）。
usage: python3 style_test.py 出力フォルダ"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film as F  # noqa: E402

S, K = F.S, F.K
W0 = F.W0

if __name__ == "__main__":
    out = sys.argv[1]
    F.base()
    w = S.person(W0, 0, S.WOMAN, "w")
    S.phone(w)
    S.look_phone(w, 1)
    m = S.person((W0[0] + 0.9, W0[1] - 1.1, 0), 20, S.SHADOW, "m")
    m.stand(1, shL=(2, 4), shR=(2, 4))
    F.extras([(W0[0] - 4.0, -1.4, 0), (W0[0] - 6.5, -1.5, 0), (W0[0] - 9.0, -1.3, 0)], seed=0)
    nf = 4
    K.campath([(0, (W0[0] + 3.2, -0.6, 1.45), (W0[0] - 0.4, -1.5, 0.95), 28),
               (1 / 30, (W0[0] + 2.0, -3.6, 1.55), (W0[0] - 0.5, -0.4, 1.1), 26),
               (2 / 30, (W0[0] + 6.0, -1.0, 1.9), (W0[0] - 6.0, -1.6, 0.8), 24),
               (3 / 30, (W0[0] + 0.5, 0.2, 1.5), (W0[0], -1.25, 1.25), 40)], nf, cuts=[1 / 30, 2 / 30, 3 / 30])
    S.render(out, nf, 1)
