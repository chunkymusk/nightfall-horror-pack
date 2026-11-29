#!/usr/bin/env bash
# Convert CC0 sources and synthesize original sounds to mono 44.1 kHz Vorbis.
set -euo pipefail

RAW=/workspace/toehorror-pack/sources/sounds/raw
SYNTH=/workspace/toehorror-pack/sources/sounds/synth
OUT=/workspace/toehorror-pack/assets/toejumpscare/sounds
mkdir -p "$SYNTH" "$OUT/ambient" "$OUT/factory" "$OUT/scare"
TMP=/tmp/toehorror-audio
mkdir -p "$TMP"

# Peak-normalize to -1 dBFS, mono, 44.1 kHz, Vorbis q5, light fade in/out to avoid clicks.
encode() {
  local in="$1"
  local out="$2"
  local extra_af="${3:-}"
  local fade="${4:-0.01}"
  local af="highpass=f=20,lowpass=f=16000,loudnorm=I=-16:LRA=11:TP=-1.5"
  if [[ -n "$extra_af" ]]; then
    af="${extra_af},${af}"
  fi
  # Get duration for fade-out
  local dur
  dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$in")
  local fadeout
  fadeout=$(python3 - <<PY
dur=float("$dur")
fade=min(float("$fade"), max(0.005, dur/8))
print(f"{fade:.4f}")
PY
)
  ffmpeg -y -hide_banner -loglevel error -i "$in" -ac 1 -ar 44100 \
    -af "${af},afade=t=in:st=0:d=${fadeout},afade=t=out:st=$(python3 -c "print(max(0, float('$dur')-float('$fadeout')))"):d=${fadeout}" \
    -c:a libvorbis -q:a 5 "$out"
  echo "encoded $out"
  ffprobe -hide_banner "$out" 2>&1 | rg -e "Duration|Stream" || true
}

# --------------- CC0 conversions ---------------
# Heartbeat (OpenGameArt, bart, CC0)
encode "$RAW/oga_heartbeat.wav" "$OUT/ambient/heartbeat.ogg"

# Breath will be synthesized (original). If we later get a CC0 recording we can swap.
# Creak: OpenGameArt tree creak (AntumDeluge / Department64, CC0)
encode "$RAW/oga_tree_creak.ogg" "$OUT/ambient/creak.ogg"

# Drone: OpenGameArt ambient horror (techiew, CC0) — lowpassed to a darker bed
encode "$RAW/oga_ambient_horror.ogg" "$OUT/ambient/drone.ogg" "lowpass=f=1200,volume=0.9"

# Distant scream: same Vinrax scream, receded with lowpass + reverb + quieter
ffmpeg -y -hide_banner -loglevel error -i "$RAW/oga_scream.mp3" -ac 1 -ar 44100 \
  -af "volume=-6dB,lowpass=f=1400,aecho=0.8:0.9:180|360|640:0.4|0.3|0.2,volume=-2dB,loudnorm=I=-22:LRA=8:TP=-2.0,afade=t=in:d=0.05,afade=t=out:d=0.2" \
  -c:a libvorbis -q:a 5 "$OUT/ambient/scream_distant.ogg"
echo "encoded $OUT/ambient/scream_distant.ogg"
ffprobe -hide_banner "$OUT/ambient/scream_distant.ogg" 2>&1 | rg -e "Duration|Stream" || true

# Door creak (OpenGameArt, w.forster, CC0)
encode "$RAW/oga_door_creak.wav" "$OUT/ambient/door_creak.ogg"

# Close jumpscare scream (OpenGameArt, Vinrax, CC0) — keep it loud
encode "$RAW/oga_scream.mp3" "$OUT/scare/scream.ogg" "volume=3dB"

# --------------- Original synthesised sounds ---------------
# All of the following were generated from scratch with sox/ffmpeg for this pack (CC0).

# Breath: close, uneven frightened breathing (inhale/exhale cycles)
# Build a ~7s mono wav of band-passed noise with envelopes.
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/breath.wav")
sr = 44100
dur = 7.0
n = int(sr * dur)
rng = random.Random(11)
# cycles: inhale ~0.9s, exhale ~1.3s, pause
events = []
t = 0.15
while t < dur - 0.4:
    kind = "in" if len(events) % 2 == 0 else "out"
    length = (0.7 + rng.random()*0.35) if kind=="in" else (1.1 + rng.random()*0.5)
    events.append((t, length, kind))
    t += length + (0.12 + rng.random()*0.18)

samples = [0.0]*n
# pink-ish noise
white = [rng.uniform(-1,1) for _ in range(n)]
b0=b1=b2=0.0
for i,w in enumerate(white):
    b0 = 0.99886*b0 + w*0.0555179
    b1 = 0.99332*b1 + w*0.0750759
    b2 = 0.96900*b2 + w*0.1538520
    pink = (b0+b1+b2 + w*0.1)
    # band-pass-ish emphasis around 800-1800 Hz via simple reson
    samples[i] = pink

# envelope
env = [0.0]*n
for start, length, kind in events:
    s = int(start*sr)
    L = int(length*sr)
    for i in range(L):
        if s+i >= n: break
        x = i/(L-1)
        if kind=="in":
            e = (math.sin(math.pi * min(1, x*1.15))**1.2) * 0.55
        else:
            e = (math.sin(math.pi * x)**1.05) * 0.85
            # slight rasp
            e *= 1 + 0.08*math.sin(2*math.pi*x*6)
        env[s+i] = max(env[s+i], e)

out = []
# one-pole lowpass + highpass
lp = 0.0
hp = 0.0
for i in range(n):
    lp += 0.12 * (samples[i] - lp)
    hp = 0.96*(hp + lp - (out[-1] if out else 0))
    v = hp * env[i] * 0.9
    out.append(max(-1, min(1, v)))

# write wav int16
with wave.open(str(path), "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", int(s*30000)) for s in out))
print("synth breath", path, "seconds", dur)
PY
encode "$TMP/breath.wav" "$OUT/ambient/breath.ogg"

# Whisper: airy unintelligible whisper texture (no words)
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/whisper.wav")
sr = 44100
dur = 6.0
n = int(sr*dur)
rng = random.Random(23)
# formant-ish whispered noise with slow modulation and short bursts
samples = []
lp=0.0
for i in range(n):
    t=i/sr
    w = rng.uniform(-1,1)
    # shape into "speech-like" bands
    lp = lp*0.7 + w*0.3
    form = math.sin(2*math.pi*1700*t)*0.4 + math.sin(2*math.pi*2400*t)*0.25 + math.sin(2*math.pi*900*t)*0.2
    burst = 0.35 + 0.65*max(0, math.sin(2*math.pi*t*1.3))**3
    # random syllable gates
    gate = 0.25 + 0.75*(0.5+0.5*math.sin(2*math.pi*t*2.7 + 0.4*math.sin(2*math.pi*t*0.4)))
    if (int(t*7) * 17) % 5 == 0:
        gate *= 0.15
    v = (lp*0.7 + w*form*0.5) * burst * gate * 0.55
    samples.append(max(-1,min(1,v)))
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", int(s*28000)) for s in samples))
print("synth whisper")
PY
encode "$TMP/whisper.wav" "$OUT/ambient/whisper.ogg" "aecho=0.7:0.8:40:0.3"

# Wooden footsteps: slow creeping steps on boards
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/footsteps.wav")
sr = 44100
dur = 5.2
n = int(sr*dur)
rng = random.Random(7)
buf = [0.0]*n
# 6 slow steps
times = [0.15, 1.05, 1.85, 2.85, 3.7, 4.55]
for ti, t0 in enumerate(times):
    s0 = int(t0*sr)
    # two layers: dull thud + short wood creak
    for i in range(int(0.35*sr)):
        if s0+i >= n: break
        t=i/sr
        env = math.exp(-t*18) 
        thud = math.sin(2*math.pi*(90 + 20*math.exp(-t*30))*t) * env
        wood = (rng.uniform(-1,1)) * math.exp(-t*28) * 0.5
        # mid click
        click = math.sin(2*math.pi*420*t) * math.exp(-t*50) * 0.25
        buf[s0+i] += (thud*0.7 + wood + click) * (0.9 if ti%2==0 else 0.7)
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*30000)) for s in buf))
print("synth footsteps")
PY
encode "$TMP/footsteps.wav" "$OUT/ambient/footsteps.ogg"

# Door knocks: a burst of 5 urgent knocks
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/knock.wav")
sr = 44100
dur = 2.4
n = int(sr*dur)
rng = random.Random(3)
buf = [0.0]*n
times = [0.08, 0.32, 0.55, 0.78, 1.15]
for t0 in times:
    s0=int(t0*sr)
    for i in range(int(0.25*sr)):
        if s0+i>=n: break
        t=i/sr
        env=math.exp(-t*28)
        body=math.sin(2*math.pi*(140+40*math.exp(-t*40))*t)*env
        slap=(rng.uniform(-1,1))*math.exp(-t*60)*0.6
        buf[s0+i]+= body*0.85 + slap
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*31000)) for s in buf))
print("synth knock")
PY
encode "$TMP/knock.wav" "$OUT/ambient/knock.ogg"

# Factory vent bang: metallic impact + resonance + boom
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/vent_bang.wav")
sr = 44100
dur = 2.0
n = int(sr*dur)
rng = random.Random(19)
buf = [0.0]*n
for i in range(n):
    t=i/sr
    env=math.exp(-t*6.5)
    # inharmonic metal partials
    metal = 0
    for f,a,d in [(220,0.5,5.0),(347,0.35,7.0),(512,0.25,9.0),(773,0.18,11.0),(1140,0.1,14.0)]:
        metal += a*math.sin(2*math.pi*f*t)*math.exp(-t*d)
    noise = rng.uniform(-1,1)*math.exp(-t*20)*0.45
    boom = math.sin(2*math.pi*55*t)*math.exp(-t*4)*0.7
    buf[i] = (metal+noise+boom)*0.9
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*31000)) for s in buf))
print("synth vent_bang")
PY
encode "$TMP/vent_bang.wav" "$OUT/factory/vent_bang.ogg"

# Warped music box: original minor motif, slowing and detuning (NOT a copyrighted tune)
python3 - << 'PY'
import math, struct, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/musicbox.wav")
sr = 44100
# original motif in A minor-ish: A5 E5 C6 A5 F5 E5 D5 E5, then lower echo
# Frequencies (equal temperament, A4=440)
def nfreq(semi):
    return 440.0 * (2 ** (semi/12.0))
# A5=12, E5=7, C6=15, A5, F5=8, E5, D5=5, E5
notes = [12, 7, 15, 12, 8, 7, 5, 7,  3, -5, 0, -12]
durs  = [0.42,0.42,0.55,0.42,0.5,0.4,0.4,0.7, 0.55,0.55,0.7,1.1]
# start after a tiny rest
t = 0.15
events=[]
for fsemi,d in zip(notes,durs):
    events.append((t, nfreq(fsemi), d))
    t += d * 0.98
dur = t + 1.4
n=int(sr*dur)
buf=[0.0]*n
for start, freq, length in events:
    s0=int(start*sr)
    L=int(length*sr)
    for i in range(L + int(0.6*sr)):
        if s0+i>=n: break
        t=i/sr
        # slow down / wow toward the end of the piece
        global_t = (s0+i)/sr
        wow = 1.0 + 0.012*math.sin(2*math.pi*3.1*global_t) + 0.03*(global_t/dur)
        # decaying plus a little inharmonic
        env = math.exp(-t*3.2)
        if t < 0.01:
            env *= t/0.01
        fund = math.sin(2*math.pi*freq*wow*t)
        harm = 0.35*math.sin(2*math.pi*freq*2*wow*t) + 0.12*math.sin(2*math.pi*freq*3.01*wow*t)
        buf[s0+i] += (fund+harm)*env*0.45
# add faint winding tick and a trailing slowdown smear already in wow
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*28000)) for s in buf))
print("synth musicbox", dur)
PY
# warp further with slight chorus / flange and lowpass
encode "$TMP/musicbox.wav" "$OUT/factory/musicbox.ogg" "flanger=delay=6:depth=2:speed=0.3,lowpass=f=3500,aecho=0.6:0.7:80:0.25"

# Creature giggle (original, not a child): wet, irregular, mid-low, descending
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/giggle.wav")
sr = 44100
dur = 2.2
n=int(sr*dur)
rng=random.Random(41)
buf=[0.0]*n
# several glottal bursts
starts=[0.08,0.28,0.46,0.66,0.92,1.2]
base=220
for k,t0 in enumerate(starts):
    s0=int(t0*sr)
    f = base * (0.92 ** k) * (1+rng.uniform(-0.04,0.04))
    L=int((0.16+rng.random()*0.06)*sr)
    for i in range(L):
        if s0+i>=n: break
        t=i/sr
        env=math.sin(math.pi*i/L)**1.1
        # pulse train-ish
        phase = 2*math.pi*f*t
        glot = math.sin(phase) + 0.4*math.sin(2*phase) + 0.15*math.sin(3.02*phase)
        # slight flutter
        glot *= 1+0.15*math.sin(2*math.pi*40*t)
        noise=rng.uniform(-1,1)*0.12
        buf[s0+i]+= (glot*0.8+noise)*env*0.7
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*30000)) for s in buf))
print("synth giggle")
PY
encode "$TMP/giggle.wav" "$OUT/factory/giggle.ogg" "aecho=0.5:0.7:25:0.25"

# Jumpscare stinger: sudden dissonant cluster + noise screech + sub hit
python3 - << 'PY'
import math, struct, random, wave, pathlib
path = pathlib.Path("/tmp/toehorror-audio/sting.wav")
sr = 44100
dur = 2.8
n=int(sr*dur)
rng=random.Random(99)
buf=[0.0]*n
# tiny reverse-like swell already as a 40ms fade-in then slam
partials = [55, 58.5, 82, 110, 116, 165, 220, 233, 349, 466, 698, 932]
for i in range(n):
    t=i/sr
    if t < 0.04:
        env = t/0.04 * 0.3
    else:
        env = math.exp(-(t-0.04)*2.4)
    s=0.0
    for k,f in enumerate(partials):
        # slight pitch rise then fall
        ff = f * (1.0 + 0.08*math.exp(-t*8))
        s += math.sin(2*math.pi*ff*t) * (0.35 if k<3 else 0.18)
    noise = rng.uniform(-1,1) * math.exp(-t*4.5) * 0.55
    # high screech band
    screech = math.sin(2*math.pi*(1800+400*math.sin(2*math.pi*8*t))*t) * math.exp(-t*5) * 0.35
    sub = math.sin(2*math.pi*40*t) * math.exp(-t*3) * 0.8
    buf[i] = (s*0.25 + noise + screech + sub) * env
with wave.open(str(path),"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    peak=max(1e-6, max(abs(x) for x in buf))
    w.writeframes(b"".join(struct.pack("<h", int(max(-1,min(1,s/peak))*32000)) for s in buf))
print("synth sting")
PY
encode "$TMP/sting.wav" "$OUT/scare/sting.ogg"

# Keep synth wavs in sources for the repo
cp -v "$TMP"/*.wav "$SYNTH"/

echo "======= AUDIO SUMMARY ======="
find "$OUT" -name '*.ogg' -print | sort | while read f; do
  ffprobe -v error -show_entries format=duration,filename,size:stream=codec_name,channels,sample_rate -of default=nw=1 "$f"
  echo "---"
done
