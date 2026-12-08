# Blender Cycles GPU speed test on Kaggle's free GPU: renders a few frames of the elevator reel and prints seconds/frame.
import os, subprocess, time, json, glob
os.chdir("/kaggle/working"); T = {}
def sh(c, show=2500):
    print("$", c[:200], flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout or "")[-show:], (r.stderr or "")[-1200:], flush=True); return r
sh("nvidia-smi | head -15")
t0 = time.time()
sh("curl -sSL --retry 5 -o b.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar -xf b.tar.xz && mv blender-4.2.3-linux-x64 bl && ls bl | head -3")
sh("apt-get -qq update >/dev/null 2>&1; apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 >/dev/null 2>&1; echo libs done")
sh("git clone -q --depth 1 -b reel-v2 https://github.com/Ashish121930/ai-creator-agent repo && ls repo/blender")
T["setup_s"] = round(time.time() - t0)
os.makedirs("out", exist_ok=True); env = dict(os.environ, BL_GPU="1")
for name, fs, fe, smp in [("warm", 600, 600, 24), ("gov_24", 361, 366, 24), ("wedge_24", 668, 673, 24), ("wedge_48", 668, 673, 48)]:
    t1 = time.time()
    r = subprocess.run(f"./bl/blender -b -P repo/blender/elev_reel.py -- {fs} {fe} /kaggle/working/out {smp}", shell=True, capture_output=True, text=True, env=env)
    n = fe - fs + 1; dt = time.time() - t1; T[name] = {"frames": n, "total_s": round(dt, 1), "s_per_frame": round(dt / n, 1)}
    print(name, T[name], "\n".join([l for l in r.stdout.splitlines() if "GPU" in l or "rendered" in l or "Error" in l][-4:]), (r.stderr or "")[-600:], flush=True)
json.dump(T, open("out/timings.json", "w"), indent=1); print(json.dumps(T, indent=1))
