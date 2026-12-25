/* Route D, step 2: in the logged-in tab https://studio.engine.io/teams/<team>/games/<slug>/files. Takes the parts disk_pack.py wrote (from a local
   commit, so the repo may be private or unpushed), checks every byte, uploads each file, and compares the whole bundle afterwards.
   Set CFG, run the file once (it only defines things), then one call per line:

     await __disk.have()      [[key, etag], ...] of what is there now: save it as LISTING.json for disk_pack.py --have
     __disk.input()           puts a file input of our own on the page; fill it with the browser tool's file_upload (never click it), once a part, and
     await __disk.take()      after each file: "part 1 of 3: ok"
     await __disk.compare()   where the browser tool hides etags: instead of have(), once all parts are in. Counts and names, no etags
     await __disk.send()      uploads what differs, index.html last, waits up to 38 s; call __disk.state() until phase is "done"
     __disk.clear()           takes the input away again

   Nothing it returns holds a presigned URL. send() stops with "draft changed" when the bundle is not what have() saw: list it again then.
   It publishes nothing: that is a step of its own, on the owner's word. */
(() => {
  const CFG = { team: "TEAM", game: "SLUG", bundle: "front", shas: [], files: 0, workers: 6 };   // shas and files: printed by disk_pack.py
  const parts = [], got = new Set(), S = { phase: "idle", done: 0, of: 0, errors: [] }; let head = null, seen = null;
  const hex = async b => [...new Uint8Array(await crypto.subtle.digest("SHA-256", b))].map(x => x.toString(16).padStart(2, "0")).join("");
  const list = async () => { const r = await fetch(`/api/file/game/${CFG.team}/${CFG.game}/scratch/${CFG.bundle}`, { cache: "no-store" }); if (!r.ok) throw new Error("listing " + r.status); return (await r.json()).map(x => [x.key, String(x.etag).replace(/"/g, "")]).sort((a, b) => a[0] < b[0] ? -1 : 1); };
  const one = async p => {
    for (let t = 0; t < 3; t++) try {
      const r = await fetch("/api/file/upload", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ team: CFG.team, game: CFG.game, path: p.key, size: p.size }) });
      if (!r.ok) throw new Error("mint " + r.status);
      const { url } = await r.json(), u = await fetch(url, { method: "PUT", body: new Blob([p.bytes]) });
      if (!u.ok) throw new Error("put " + u.status);
      S.done++; return;
    } catch (e) { if (t === 2) S.errors.push(`${p.key} ${e.message}`); else await new Promise(r => setTimeout(r, 800)); }
  };
  window.__disk = {
    have: async () => JSON.stringify(seen = await list()),
    input() { let i = document.getElementById("diskUp"); if (!i) { i = document.createElement("input"); i.type = "file"; i.id = "diskUp"; i.setAttribute("aria-label", "disk upload"); i.style.cssText = "position:fixed;left:8px;top:8px;z-index:99999;background:#fff;color:#000"; document.body.append(i); } return "ready"; },
    async take() {
      const f = document.getElementById("diskUp").files[0], buf = await f.arrayBuffer(), k = CFG.shas.indexOf(await hex(buf));
      if (k < 0) return "not one of ours: SHA-256 differs";
      if (got.has(k)) return `part ${k + 1} was there already`;
      const n = new DataView(buf).getUint32(0, true); head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))); let o = 4 + n;
      for (const [key, size, md5] of head.send) { parts.push({ key, size, md5, bytes: buf.slice(o, o + size) }); o += size; }
      got.add(k); return o === buf.byteLength ? `part ${k + 1} of ${CFG.shas.length}: ok` : "its length is wrong";
    },
    async compare() {
      if (!head || got.size !== CFG.shas.length) return `not all here: ${got.size} of ${CFG.shas.length} parts`;
      const now = new Map(seen = await list()), differ = head.all.filter(r => now.get(r[0]) !== r[2]).map(r => r[0]), ours = new Set(head.all.map(r => r[0])), extra = [...now.keys()].filter(k => !ours.has(k));
      return JSON.stringify({ all: head.all.length, same: head.all.length - differ.length, differ: differ.length, names: differ.slice(0, 40), extra: extra.length, extraNames: extra.slice(0, 40) });
    },
    state: () => JSON.stringify(S),
    async send() {
      if (S.phase === "up") return JSON.stringify(S);
      if (got.size !== CFG.shas.length || parts.length !== CFG.files) return `not all here: ${got.size} of ${CFG.shas.length} parts, ${parts.length} of ${CFG.files} files`;
      if (!seen) return "run have() or compare() first";
      const there = new Map(seen), todo = parts.filter(p => there.get(p.key) !== p.md5);
      Object.assign(S, { phase: "up", done: 0, of: todo.length, errors: [] });
      (async () => {
        if (JSON.stringify(await list()) !== JSON.stringify(seen)) { S.phase = "draft changed"; return; }
        const last = todo.filter(p => /index\.html$/.test(p.key)), q = todo.filter(p => !last.includes(p));   // (index.html last: a half-done draft still opens)
        if (q.length) await one(q.shift());   // one alone first: a refusal stops here, not after 300 files
        if (!S.errors.length) await Promise.all(Array.from({ length: CFG.workers }, async () => { while (q.length) await one(q.shift()); }));
        if (!S.errors.length) for (const p of last) await one(p);
        const now = new Map(await list());
        S.same = head.all.filter(r => now.get(r[0]) === r[2]).length; S.all = head.all.length; S.differ = head.all.filter(r => now.get(r[0]) !== r[2]).map(r => r[0]).slice(0, 20);
        S.extra = [...now.keys()].filter(k => !head.all.some(r => r[0] === k)).length; S.phase = S.errors.length ? "stopped" : "done";
      })().catch(e => { S.errors.push(String(e.message)); S.phase = "stopped"; });
      for (let i = 0; i < 38 && S.phase === "up"; i++) await new Promise(r => setTimeout(r, 1000));
      return JSON.stringify(S);
    },
    clear() { document.getElementById("diskUp")?.remove(); return "gone"; },
  };
  return "ready: " + CFG.team + "/" + CFG.game;
})();
