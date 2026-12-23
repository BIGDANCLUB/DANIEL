"""Check old action ranges separately from constrained playback and verify the MP4s."""

from joint_tests import *
import cv2


def verify(name):
    reset()
    r = load(name)
    rows = []
    for f in sorted(J.glob('pose_*.json')):
        for c in json.loads(f.read_text())['cast']:
            if c['actor'] != name:
                continue
            neutral(r)
            for k, m in c['bones'].items():
                r.pose.bones[k].matrix_basis = Matrix(m)
            before = limit_joints(r, False, False)
            limit_joints(r, True, False)
            after = limit_joints(r, False, False)
            assert not after, (name, after)
            rows.append((f.stem[5:], before))
    movie = J / f'rom_{name}.mp4'
    cap = cv2.VideoCapture(str(movie))
    assert cap.get(cv2.CAP_PROP_FPS) == 12
    diffs = []
    prev = None
    allframes = []
    while True:
        ok, img = cap.read()
        if not ok:
            break
        assert img.shape == (854, 480, 3)
        if prev is not None:
            diffs.append(cv2.absdiff(img, prev).mean())
        prev = img
        allframes.append(cv2.resize(img, (110, 196), interpolation=cv2.INTER_AREA))
    assert len(allframes) == 72 and min(diffs) > 0.01
    cap.release()
    cv2.imwrite(
        str(TMP / f'joint_{name}_72.jpg'),
        np.vstack([np.hstack(allframes[i : i + 12]) for i in range(0, 72, 12)]),
    )
    checks = json.loads((J / f'rom_{name}.json').read_text())
    assert len(checks) == 72
    result = dict(
        actor=name,
        source=rows,
        overshoot=sum(len(e) for _, e in rows),
        rom=sum(map(len, checks)),
        maxDelta=round(float(max(diffs)), 3),
        frame=int(np.argmax(diffs)) + 1,
    )
    if name == 'mike':
        rigidity = {}
        for label in ['Belt', 'Red hair tie', 'Watchband', 'Chronograph']:
            o = part(r, label)
            values = []
            for a, t in [(0, 0), (135, -80), (135, 80)]:
                neutral(r)
                for side in ['Left', 'Right']:
                    flex(r, side + 'ForeArm', a, t)
                    flex(r, side + 'UpLeg', a)
                ob = o.evaluated_get(update())
                q = array(ob) @ np.array(ob.matrix_world)[:3, :3].T
                values.append(np.linalg.norm(q - np.roll(q, len(q) // 2, axis=0), axis=1))
            rigidity[label] = float(np.max(abs(np.array(values) - values[0]))) * 10
        result['rigid_mm'] = rigidity
        assert max(rigidity.values()) < 0.01
    print(name, len(rows), result['overshoot'], result['rom'], result.get('rigid_mm'), flush=True)
    return result


def angle_table(results):
    rows = []
    for actor in results:
        for t, errors in actor['source']:
            items = []
            for bone, channel, value, limit in errors:
                kind = '曲げ' if channel == 'swing' else 'ひねり'
                items.append(f"{bone} {kind} {value:+.1f}°（上限 {limit:.1f}°）")
            rows.append((float(t), actor['actor'], len(items), '、'.join(items) or '範囲内'))
    lines = [
        '# 旧映像の姿勢で確認した角度',
        '',
        '既存の骨の回転を再生し、モデル用の上限と照合した。左と右は本人から見た側。'
        'ひねりは符号付きで、上限は絶対値。映像内の人物やカメラは変更していない。',
        '',
        '|秒|人物|超過数|対象と角度|',
        '|---:|---|---:|---|',
    ]
    lines.extend(f'|{t:.1f}|{name}|{count}|{detail}|' for t, name, count, detail in sorted(rows))
    (J / 'angles.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    audit = [verify(n) for n in HEIGHT]
    (J / 'audit.json').write_text(json.dumps(audit, indent=2))
    angle_table(audit)
