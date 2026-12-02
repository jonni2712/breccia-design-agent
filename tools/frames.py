"""Fotogrammi di un video YouTube dal Chrome aperto con il debug remoto (CDP, variabile CDP_URL).
Uso: frames.py <video_id> <out_dir> <ogni_n_secondi> [inizio] [fine]"""
import base64, json, os, sys, time, urllib.request
import os
import websocket

CDP = os.environ.get("CDP_URL", "http://127.0.0.1:9222")

vid, out, step = sys.argv[1], sys.argv[2], int(sys.argv[3])
start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
end = int(sys.argv[5]) if len(sys.argv) > 5 else None
os.makedirs(out, exist_ok=True)
tab = json.load(urllib.request.urlopen(urllib.request.Request(
    f"{CDP}/json/new?https://www.youtube.com/watch?v={vid}", method="PUT")))
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True, timeout=120)
n = [0]

def call(method, params=None):
    n[0] += 1
    ws.send(json.dumps({"id": n[0], "method": method, "params": params or {}}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == n[0]:
            return m.get("result", {})

def ev(expr):
    return call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True}).get("result", {}).get("value")

try:
    call("Page.bringToFront")
    call("Emulation.setFocusEmulationEnabled", {"enabled": True})
    call("Page.setWebLifecycleState", {"state": "active"})
    call("Emulation.setDeviceMetricsOverride", {"width": 1600, "height": 1000, "deviceScaleFactor": 1, "mobile": False})
    for attempt in range(3):
        time.sleep(6)
        # pubblicita': aspetta che finisca o salta
        info = ev(r"""(async () => {
          const s = ms => new Promise(r => setTimeout(r, ms));
          for (let i = 0; i < 120; i++) {
            const p = document.querySelector('#movie_player');
            if (p && !p.classList.contains('ad-showing')) break;
            const sk = document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern'); if (sk) sk.click();
            await s(1000);
          }
          const p = document.querySelector('#movie_player');
          try { p.setPlaybackQualityRange('hd1080', 'hd1080'); } catch (e) {}
          const t = document.querySelector('.ytp-size-button'); // modalita' cinema
          if (t && !document.querySelector('ytd-watch-flexy[theater]')) t.click();
          await s(1500);
          let v = document.querySelector('video'); for (let i = 0; i < 60 && !(v && isFinite(v.duration) && v.duration > 0 && !document.querySelector('#movie_player').classList.contains('ad-showing')); i++) { const sk = document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern'); if (sk) sk.click(); await s(1000); v = document.querySelector('video'); } v.muted = true; v.pause();
          return {dur: v.duration, title: document.title};
        })()""")

        r0 = ev("""(() => { window.scrollTo(0, 0); const v = document.querySelector('#movie_player video'); if (!v) return null; const b = v.getBoundingClientRect(); return [b.x, b.y, b.width, b.height, v.videoWidth]; })()""")
        if info and info.get("dur") and r0 and r0[1] >= 0 and r0[3] > 300 and r0[4] > 0:
            break
        print("player non pronto, ricarico", r0)
        call("Page.reload", {"ignoreCache": True})
    else:
        raise SystemExit("player mai pronto: nessun fotogramma salvato")
    dur = int(info["dur"]); end = min(end or dur, dur - 1)
    print(info["title"], dur, "s")
    for t in range(start, end + 1, step):
        ev(f"""(async () => {{
          const s = ms => new Promise(r => setTimeout(r, ms));
          const v = document.querySelector('video');
          v.currentTime = {t}; await new Promise(r => {{ v.addEventListener('seeked', r, {{once: true}}); setTimeout(r, 8000); }});
          // aspetta che il fotogramma sia decodificato
          for (let i = 0; i < 20 && v.readyState < 2; i++) await s(250);
          await s(700);
          const p = document.querySelector('#movie_player'); p.classList.remove('ytp-autohide'); p.classList.add('ytp-autohide');
        }})()""")
        r = ev("""(() => { window.scrollTo(0, 0); const b = document.querySelector('#movie_player video').getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()""")
        shot = call("Page.captureScreenshot", {"format": "jpeg", "quality": 80,
                    "clip": {"x": r[0], "y": r[1], "width": r[2], "height": r[3], "scale": 1}})
        mm, ss = divmod(t, 60)
        open(os.path.join(out, f"{vid}_{mm:02d}m{ss:02d}s.jpg"), "wb").write(base64.b64decode(shot["data"]))
    print("ok", len(range(start, end + 1, step)), "fotogrammi")
finally:
    ws.close()
    urllib.request.urlopen(f"{CDP}/json/close/{tab['id']}")
