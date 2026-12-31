"""Pull a finished composition back and slide it up or down, so feet and faces clear the app's buttons.

FRAME = {shot: (zoom, up)}: zoom < 1 pulls back about the picture centre, up is film pixels (of 1920) towards the top."""

import bpy


def reframed(go, zoom, up):
    last = [None]

    def run(t, u, n):
        r = go(t, u, n)
        d = bpy.context.scene.camera.data
        if d.lens != last[0]:  # cam() set a fresh lens this frame
            d.lens *= zoom
            last[0] = d.lens
        d.shift_y = -up / 1920
        return r

    return run
