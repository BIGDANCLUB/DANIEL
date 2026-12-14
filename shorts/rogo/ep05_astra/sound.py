"""Mix at 48 kHz. All effects are synthesized here, no external sound library."""
import json
import wave

import numpy as np
from scipy import signal
from scipy.io import wavfile

from build import WORK, HERE
from render import decode

SR = 48000
rng = np.random.default_rng(5)
cfg = json.loads((HERE / 'config.json').read_text())
edit = json.loads((WORK / 'edit.json').read_text())
cuts = edit['cuts']
N = round(edit['duration'] * SR)
mix = np.zeros((N, 2), np.float32)


def at(i, j=0):
    return cuts[i]['items'][j]['t']


def record(t, mono, balance=0):
    s = round(t*SR)
    mix[s:s+len(mono), 0] += mono*(1-balance)
    mix[s:s+len(mono), 1] += mono*(1+balance)


def speech():
    hp = signal.butter(2, 64, 'highpass', fs=SR, output='sos')
    for c in cuts:
        for it in c['items']:
            with wave.open(str(WORK/it['wav'])) as w:
                assert w.getnchannels()==1 and w.getsampwidth()==2
                x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
                x = signal.resample_poly(x, SR, w.getframerate())
            x = signal.sosfilt(hp, x)
            rms = np.sqrt((x[:len(x)//4800*4800].reshape(-1,4800)**2).mean(axis=1))
            db = 20*np.log10(np.percentile(rms,85)+1e-8)
            gain = np.clip(((-16)-db)*.72, -5, 5)
            x[:240] *= np.linspace(0,1,240)
            x[-240:] *= np.linspace(1,0,240)
            record(it['t'], x * 10**(gain/20))


def music():
    n = round(cfg['bgm_xfade']*SR)
    for k, part in enumerate(cfg['bgm_plan']):
        song = decode(str(HERE.parents[1] / 'bgm' / part['file']))
        song *= 10**((-16+cfg['bgm_rel_db'])/20)/np.sqrt((song**2).mean())
        cross = round(.03 * SR)
        song[:cross] *= np.linspace(0, 1, cross)[:, None]
        song[-cross:] *= np.linspace(1, 0, cross)[:, None]
        start = next((at(i)-.42 for i,c in enumerate(cuts) if c['chapter']=='島の値段'))
        mid = round(start * SR)
        begin, end = (0,mid+n//2) if not k else (mid-n//2,N)
        for s in range(begin, end, len(song)-cross):
            e = min(end, s+len(song))
            a = song[:e-s].copy()
            idx = np.arange(s,e)
            angle = np.clip((idx-mid)/n+.5, 0, 1)*np.pi/2
            fade = np.sin(angle) if k else np.cos(angle)
            # Let the number, blackout, and quiet exchanges land.
            levels = np.interp(idx/SR, [
                0, 1.3, 8.6, 10.0, 12.6, 14.2,
                at(26)-1, at(26)+1, at(27)-2, at(27)+1,
                at(39,1)-.3, at(39,1)+.25, at(40), at(41),
                at(54)-1, at(54)+1, at(55), at(56),
                at(60,2), at(60,3), at(62,1), at(63)+1,
                edit['duration']-5, edit['duration']-.15],
                [0,1,1,.24,.24,1, 1,.6,.6,1, 1,.13,.13,1,
                 1,.58,.58,1, 1,.5,.5,1, 1,0])
            mix[s:e] += a*(levels*fade)[:,None]


def hit(t, hz, strength, length=.09, pan=0):
    x = np.arange(round(SR*length))/SR
    ring = (np.sin(2*np.pi*x*hz) + .52*np.sin(np.pi*x*hz) + .13*np.sin(4.6*np.pi*x*hz))
    record(t, strength*ring*np.exp(-x*9/length), pan)


def noise(t, length, band, peak, pan=0):
    size = round(length*SR)
    x = rng.standard_normal(size)
    x = signal.sosfilt(signal.butter(3,band,'bandpass',fs=SR,output='sos'), x)
    x *= peak/np.max(np.abs(x))
    record(t, x*np.sin(np.linspace(0,np.pi,size))**2, pan)


def foley():
    for k in range(4):
        hit(.39+k, cfg['clock_hz'], cfg['clock_gain']*(1-k/4))
    hit(at(0,1)+4.1, 218, .074, .22)
    for i, j in [(6,2),(10,1),(17,1),(68,3)]:
        for k in range(3):
            hit(at(i,j)-.32+.125*k, 690-56*k, .036, pan=-.09)
    for i, j in [(7,0),(31,0),(33,0),(68,0)]:
        for d in [-.32, -.11]:
            noise(at(i,j)+d, .09, [1200,6300], .041, .12)
            hit(at(i,j)+d+.068, 1800, .022, .04, .12)
    for i, j in [(3,0),(35,2),(43,1),(57,0),(58,0),(62,1),(66,2)]:
        noise(at(i,j)-.38, .29, [440,3650], .044)
        noise(at(i,j)-.19, .19, [280,2550], .04)
    for i in [0,12,26,55,69]:
        for k in range(3 if i!=26 else 7):
            noise(at(i)-.62+4.3*k, 5.4, [120,1380], .031, .16*(-1)**k)
    for k in range(8):
        noise(at(38)-1.65+k*3.8, 7.1, [80,620], .046, .19*(-1)**k)
    for k in range(3):
        hit(at(40)-.76+.208*k, 242+9*k, .135, .146)
    for k in range(3):
        hit(at(48,2)-.39+k*.41, 158, .069, .28)
    hit(at(54)-.09, 1230, .026, .37)
    for i in (63,64):
        for j in range(1,len(cuts[i]['items'])):
            hit(at(i,j)-.13, 375, .041)


if __name__=='__main__':
    speech()
    music()
    foley()
    # Leave headroom for the final lookahead limiter.
    wavfile.write(WORK/'mix.wav', SR, np.rint(mix*16384).clip(-32768,32767).astype(np.int16))
