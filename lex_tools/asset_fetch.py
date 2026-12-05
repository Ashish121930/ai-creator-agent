"""Fetch CC0 3D assets for studio projects (runs in GitHub Actions, which has open internet).
Kenney packs (glTF/GLB + previews), Poly Haven HDRIs + PBR textures (CC0), OpenGameArt Quaternius packs (CC0).
  python -m lex_tools.asset_fetch --out studio/projects/swipe3d/assets
"""
import argparse, io, json, os, re, zipfile, requests

UA = {"User-Agent": "Mozilla/5.0 lex-asset-fetch"}
KENNEY = ["car-kit", "city-kit-suburban", "city-kit-commercial", "city-kit-roads", "furniture-kit", "mini-market"]
OGA = ["https://opengameart.org/content/animated-human-low-poly", "https://opengameart.org/content/lowpoly-modular-street-pack"]


def kenney(slug, out):
    html = requests.get(f"https://kenney.nl/assets/{slug}", headers=UA, timeout=60).text
    m = re.search(r'href="([^"]+\.zip)"', html)
    if not m: print("no zip", slug); return
    url = m.group(1) if m.group(1).startswith("http") else "https://kenney.nl" + m.group(1)
    z = zipfile.ZipFile(io.BytesIO(requests.get(url, headers=UA, timeout=180).content)); n = 0
    d = os.path.join(out, "kenney", slug); os.makedirs(d, exist_ok=True)
    glbs = [f for f in z.namelist() if f.lower().endswith(".glb")]
    for f in z.namelist():
        fl = f.lower(); base = os.path.basename(f)
        if not base: continue
        keep = fl.endswith(".glb") or (not glbs and ("gltf" in fl and (fl.endswith(".gltf") or fl.endswith(".bin") or fl.endswith(".png")))) \
            or base.lower() in ("preview.png", "sample.png") or ("textures" in fl and fl.endswith(".png") and glbs and "glb" in fl)
        if keep:
            open(os.path.join(d, base), "wb").write(z.read(f)); n += 1
    print("kenney", slug, n, "files")


def polyhaven(out):
    api = "https://api.polyhaven.com"
    d = os.path.join(out, "polyhaven"); os.makedirs(d, exist_ok=True)
    picks = {"hdris": ["urban", "sunrise-sunset", "night", "indoor", "skies"], "textures": ["floor", "wall", "wood"]}
    man = []
    for t, cats in picks.items():
        for c in cats:
            a = requests.get(f"{api}/assets?t={t}&c={c}", headers=UA, timeout=60).json()
            top = sorted(a.items(), key=lambda kv: -kv[1].get("download_count", 0))[:3 if t == "hdris" else 4]
            for aid, meta in top:
                files = requests.get(f"{api}/files/{aid}", headers=UA, timeout=60).json()
                try:
                    if t == "hdris":
                        u = files["hdri"]["2k"]["hdr"]["url"]
                        open(os.path.join(d, f"{aid}.hdr"), "wb").write(requests.get(u, headers=UA, timeout=180).content)
                        tu = files.get("tonemapped", {}).get("url")
                        if tu: open(os.path.join(d, f"{aid}_preview.jpg"), "wb").write(requests.get(tu, headers=UA, timeout=60).content)
                    else:
                        for mp in ("Diffuse", "nor_gl", "Rough"):
                            if mp in files: u = files[mp]["1k"]["jpg"]["url"]; open(os.path.join(d, f"{aid}_{mp}.jpg"), "wb").write(requests.get(u, headers=UA, timeout=120).content)
                    man.append({"id": aid, "type": t, "cat": c, "name": meta.get("name")})
                    print("polyhaven", t, aid)
                except Exception as e:
                    print("skip", aid, e)
    json.dump(man, open(os.path.join(d, "manifest.json"), "w"), indent=1)


def oga(page, out):
    html = requests.get(page, headers=UA, timeout=60).text
    zips = re.findall(r'href="(https://opengameart.org/sites/default/files/[^"]+\.zip)"', html)
    if not zips: print("no zip", page); return
    slug = page.rstrip("/").split("/")[-1]; d = os.path.join(out, "quaternius", slug); os.makedirs(d, exist_ok=True)
    z = zipfile.ZipFile(io.BytesIO(requests.get(zips[0], headers=UA, timeout=300).content)); n = 0
    for f in z.namelist():
        fl = f.lower(); base = os.path.basename(f)
        if base and (fl.endswith(".glb") or fl.endswith(".gltf") or (fl.endswith(".png") and ("gltf" in fl or "preview" in fl or "texture" in fl)) or fl.endswith(".bin")):
            open(os.path.join(d, base), "wb").write(z.read(f)); n += 1
    print("oga", slug, n, "files", [x for x in z.namelist()][:6])


OGA_KENNEY = ["car-kit", "city-kit-commercial", "city-kit-suburban", "city-kit-roads"]
KEEP_HDR = {"the_sky_is_on_fire", "kloofendal_48d_partly_cloudy_puresky", "satara_night", "brown_photostudio_02"}


def oga_struct(page, out, sub):
    """keep folder structure for GLB/glTF/FBX models (+textures) and previews"""
    html = requests.get(page, headers=UA, timeout=60).text
    zips = re.findall(r'href="(https://opengameart.org/sites/default/files/[^"]+\.zip)"', html)
    if not zips: print("no zip", page); return
    slug = page.rstrip("/").split("/")[-1]; d = os.path.join(out, sub, slug)
    z = zipfile.ZipFile(io.BytesIO(requests.get(zips[-1], headers=UA, timeout=300).content)); n = 0
    names = z.namelist(); has_glb = any(f.lower().endswith(".glb") for f in names)
    for f in names:
        fl = f.lower()
        if f.endswith("/"): continue
        ok = ("glb format" in fl or (has_glb and fl.endswith(".glb"))) or ("preview" in fl and fl.endswith(".png")) \
            or (not has_glb and (fl.endswith(".fbx") or fl.endswith(".gltf") or fl.endswith(".bin"))) \
            or ("textures" in fl and fl.endswith(".png"))
        if ok:
            dst = os.path.join(d, f); os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, "wb").write(z.read(f)); n += 1
    print("oga_struct", slug, n, "files; sample:", [x for x in names if x.lower().endswith((".glb", ".fbx", ".gltf"))][:5])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); ap.add_argument("--stage2", action="store_true"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    if a.stage2:
        ph = os.path.join(a.out, "polyhaven")
        for f in os.listdir(ph):
            if (f.endswith(".hdr") or f.endswith("_preview.jpg")) and f.replace("_preview.jpg", "").replace(".hdr", "") not in KEEP_HDR: os.remove(os.path.join(ph, f))
        for s in OGA_KENNEY:
            try: oga_struct("https://opengameart.org/content/" + s, a.out, "kenney")
            except Exception as e: print("fail", s, e)
        try: oga_struct("https://opengameart.org/content/animated-human-low-poly", a.out, "quaternius")
        except Exception as e: print("fail human", e)
        return
    for s in KENNEY:
        try: kenney(s, a.out)
        except Exception as e: print("kenney fail", s, e)
    try: polyhaven(a.out)
    except Exception as e: print("polyhaven fail", e)
    for p in OGA:
        try: oga(p, a.out)
        except Exception as e: print("oga fail", p, e)
    total = 0
    for r, _, fs in os.walk(a.out):
        for f in fs: total += os.path.getsize(os.path.join(r, f))
    print("TOTAL MB", round(total / 1e6, 1))


if __name__ == "__main__":
    main()
