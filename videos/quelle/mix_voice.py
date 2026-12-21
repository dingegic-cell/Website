# Mix narration (full) with the non-tonal SFX bed (quieter).
import sys, numpy as np, wave, subprocess
voice, out = sys.argv[1], sys.argv[2]
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', voice, '-ar', '44100', '-ac', '1', 'v44.wav'], check=True)
rd = lambda f: np.frombuffer(wave.open(f).readframes(10**9), np.int16).astype(np.float32) / 32768
v, s = rd('v44.wav'), rd('audio.wav')
n = max(len(s), len(v)); m = np.zeros(n); m[:len(s)] += s * .32; m[:len(v)] += v / np.abs(v).max() * .9
m /= max(1, np.abs(m).max() / .95)
with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((m * 32767).astype(np.int16).tobytes())
print('mixed')
