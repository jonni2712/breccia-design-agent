"""Scarica la trascrizione di un video YouTube usando il Chrome aperto con il debug remoto (CDP, variabile CDP_URL).
Uso: tr.py <video_id> <out_file>"""
import json, sys, time, urllib.request
import os
import websocket

CDP = os.environ.get("CDP_URL", "http://127.0.0.1:9222")

vid, out = sys.argv[1], sys.argv[2]
req = urllib.request.Request(f"{CDP}/json/new?https://www.youtube.com/watch?v={vid}", method="PUT")
tab = json.load(urllib.request.urlopen(req))
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True, timeout=120)
n = [0]

def ev(expr):
    n[0] += 1
    ws.send(json.dumps({"id": n[0], "method": "Runtime.evaluate",
                        "params": {"expression": expr, "awaitPromise": True, "returnByValue": True}}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == n[0]:
            return m.get("result", {}).get("result", {}).get("value")

JS = r"""
(async () => {
  for (let i = 0; i < 40; i++) {
    if (window.ytInitialPlayerResponse && document.readyState === 'complete') break;
    await new Promise(r => setTimeout(r, 500));
  }
  const pr = window.ytInitialPlayerResponse;
  if (!pr) return {err: 'no player response'};
  const title = pr.videoDetails && pr.videoDetails.title;
  const desc = pr.videoDetails && pr.videoDetails.shortDescription;
  const tracks = (((pr.captions || {}).playerCaptionsTracklistRenderer || {}).captionTracks) || [];
  if (!tracks.length) return {err: 'no captions', title};
  const t = tracks.find(t => t.languageCode === 'it' && t.kind !== 'asr') || tracks.find(t => t.languageCode === 'it') || tracks[0];
  // il player deve aver generato il token pot: proviamo prima l'URL diretto, poi via engagement panel
  let r = await fetch(t.baseUrl + '&fmt=json3', {credentials: 'include'});
  let txt = await r.text();
  if (!txt) return {err: 'empty caption', title, lang: t.languageCode};
  const j = JSON.parse(txt);
  const text = (j.events || []).filter(e => e.segs).map(e => e.segs.map(s => s.utf8).join('')).join(' ').replace(/\s+/g, ' ');
  return {title, lang: t.languageCode, kind: t.kind || 'manual', desc, text};
})()
"""
try:
    time.sleep(4)
    res = ev(JS)
    if not res or res.get("err"):
        # fallback: pannello trascrizione dell'interfaccia
        res2 = ev(r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const ex = document.querySelector('#description #expand, tp-yt-paper-button#expand'); if (ex) ex.click(); await sleep(1000);
  const bs = [...document.querySelectorAll('button')].filter(b => b.offsetParent && /Mostra trascrizione|Show transcript/i.test(b.innerText || b.getAttribute('aria-label') || ''));
  if (!bs.length) return {err: 'no transcript button'};
  bs[0].scrollIntoView(); bs[0].click();
  let prev = -1;
  for (let i = 0; i < 40; i++) { await sleep(500); const c = document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer').length; if (c && c === prev) break; prev = c; }
  const segs = [...document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer')].map(s => {
    const tx = s.querySelector('.segment-text, [class*=segment-text], span[role=text]'); return (tx ? tx.innerText : s.innerText).replace(/^\s*\d+:\d+(:\d+)?\s*/, '').replace(/\n.*?secondi?\n?/g,' ').trim(); });
  if (!segs.length) return {err: 'transcript panel empty'};
  return {title: document.title, kind: 'panel', text: segs.join(' ')};
})()
""")
        if res2 and not res2.get("err"):
            res = res2
        else:
            res = {"err": (res or {}).get("err"), "err2": (res2 or {}).get("err"), "title": (res or {}).get("title")}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(vid, res.get("err") or "", res.get("err2") or "", res.get("title"), len(res.get("text") or ""))
finally:
    ws.close()
    urllib.request.urlopen(f"{CDP}/json/close/{tab['id']}")
