"""game/sound.py: the sounds for the map, from the film's own sound.py, but with the carol as it comes out of our score (xmas/music/no-address-daw.wav) -> game/out/sound/*.mp3, game/work/tape.wav"""
import os, sys, pathlib, subprocess, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT); sys.path.insert(0, str(ROOT)); OUT = ROOT / 'game/out/sound'; OUT.mkdir(parents=True, exist_ok=True); (ROOT / 'game/work').mkdir(exist_ok=True)
import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
s = open('sound.py', encoding='utf-8').read(); s = s[:s.index('# ---- together')].replace('no-address.wav', 'no-address-daw.wav'); G = {'__name__': 'parts', '__file__': str(ROOT / 'sound.py')}; exec(compile(s, 'sound.py', 'exec'), G)
import soundfile as sf; R = G['R']; P = G['PART']; print({k: v.shape for k, v in P.items()})
def loop(x, a, b, x_=1.5):
    """a piece that goes on without a seam: its end is laid over what comes before its start"""
    n, m = int((b - a) * R), int(x_ * R); i = int(a * R); y = x[i:i + n].copy(); w = np.sin(np.linspace(0, np.pi / 2, m))[:, None]; y[-m:] = y[-m:] * np.sqrt(1 - w * w) + x[i - m:i] * w; return y
def out(name, y, peak=.5, rate='112k'):
    f = ROOT / f'game/work/{name}.wav'; y = y * peak / np.abs(y).max(); sf.write(f, y, R); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(f), '-c:a', 'libmp3lame', '-b:a', rate, str(OUT / f'{name}.mp3')], check=True); print(name, round(len(y) / R, 2), 's', (OUT / f'{name}.mp3').stat().st_size >> 10, 'KB')
out('fire', loop(P['fire'], 112., 134.), .5); out('hall', loop(P['air'], 2., 9., 1.), .3)
song, near, far = G['song'], G['near_b'], G['far_b']; out('carol', song[:int(102 * R)], .6, '160k'); out('bells', near if near.ndim > 1 else near[:, None], .6); out('bells_far', far if far.ndim > 1 else far[:, None], .4); out('something_soft', P['music'][int(161.8 * R):int(164 * R)], .4)
tp = G['tp']; sf.write(ROOT / 'game/work/tape.wav', tp / np.abs(tp).max() * .7, R); print('tape', len(tp) / R)
