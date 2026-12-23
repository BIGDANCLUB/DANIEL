"""Cache authored joint transforms and lens, without rendering or modifying the film."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'bus'))
from plates import configure
from stage import W, SHOTS, state, bpy
from script import shot
from pose import part


def matrix(m):
    return [list(row) for row in m]


def snapshot(r):
    skin = part(r, 'Skin').data.shape_keys
    return dict(
        actor=r['actor'],
        world=matrix(r.matrix_world),
        bones={b.name: matrix(b.matrix_basis) for b in r.pose.bones},
        face={b.name: b.value for b in skin.key_blocks if b.value} if skin else {},
    )


if __name__ == '__main__':
    for time in [
        73.0,
        81.0,
        83.0,
        103.5,
        27.5,
        57.5,
        65.0,
        79.8,
        87.0,
        92.5,
        99.5,
        101.0,
        90.0,
        59.8,
        62.5,
        1.0,
        20.5,
        41.5,
        46.0,
        83.6,
    ]:
        path = W.parent / 'joints' / f'pose_{time}.json'
        if path.exists():
            continue
        t = round(time * 24) / 24
        name = shot(t)
        print(time, name, flush=True)
        s, animate = configure(name)
        a, b = SHOTS[name]
        state.t = t
        animate(t, (t - a) / (b - a), name)
        bpy.context.view_layer.update()
        c = s.camera
        obs = [o for o in s.objects if o.type == 'ARMATURE' and o.get('actor')]
        print([o.name for o in obs], flush=True)
        path.write_text(
            json.dumps(
                dict(
                    time=t,
                    shot=name,
                    camera=matrix(c.matrix_world),
                    lens={
                        k: getattr(c.data, k)
                        for k in (
                            'type',
                            'lens',
                            'sensor_fit',
                            'sensor_width',
                            'sensor_height',
                            'shift_x',
                            'shift_y',
                            'ortho_scale',
                        )
                    },
                    cast=[snapshot(r) for r in obs],
                )
            )
        )
