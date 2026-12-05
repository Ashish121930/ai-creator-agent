"""Render frames [start, end) of an HTML timeline page to an mp4 chunk.

Page contract: window.READY === true when loaded, window.DUR = seconds,
render(t) draws frame at time t on <canvas id="c">.
Usage: python studio/render_chunk.py PROJECT_DIR START END OUT.mp4 [fps] [workers]
workers>1 opens several browser pages and splits the range between them.
"""
import base64, functools, http.server, socketserver, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright

proj, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 30
workers = int(sys.argv[6]) if len(sys.argv) > 6 else 1


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass


srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=proj))
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]
GRAB = "t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.93)}"


def part(lo, hi, path):
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--disable-gpu-vsync", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        W, H = 1920, 1080
        pg = br.new_page(viewport={'width': W, 'height': H})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/index.html')
        pg.wait_for_function('window.READY===true', timeout=120000)
        if errs:
            raise SystemExit(errs)
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps),
                               '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                               '-pix_fmt', 'yuv420p', '-r', str(fps), path], stdin=subprocess.PIPE)
        for i in range(lo, hi):
            d = pg.evaluate(GRAB, i / fps)
            ff.stdin.write(base64.b64decode(d.split(',')[1]))
        ff.stdin.close(); ff.wait()
        br.close()


if workers <= 1:
    part(a, b, out)
else:
    step = -(-(b - a) // workers)
    rng = [(a + k * step, min(b, a + (k + 1) * step)) for k in range(workers) if a + k * step < b]
    paths = [f'{out}.p{k}.mp4' for k in range(len(rng))]
    with ThreadPoolExecutor(len(rng)) as ex:
        list(ex.map(lambda z: part(*z[0], z[1]), zip(rng, paths)))
    open(out + '.txt', 'w').write(''.join(f"file '{p.split('/')[-1]}'\n" for p in paths))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out], check=True)
