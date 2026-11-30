#!/usr/bin/env python3
"""Patch the ai-assistant plugin renderer to support indented (nested) lists.

Run inside the SP renderer over CDP; idempotent. The original indexHtml is
kept in localStorage under __ai_assistant_orig_indexHtml.
"""
import json, os, sys
sys.path.insert(0, os.path.expanduser("~/.agents/skills/superproductivity"))
from cdp import connect, run

EXPR = r"""
(async () => {
  const db = await new Promise((res) => { const r = indexedDB.open('SUPPluginCache'); r.onsuccess = () => res(r.result); });
  const rec = await new Promise((res) => { const q = db.transaction('plugins').objectStore('plugins').get('ai-assistant'); q.onsuccess = () => res(q.result); });
  const s = rec.indexHtml;
  if (s.includes('// Unordered lists (indent-aware)')) return {already: true};
  if (!localStorage.getItem('__ai_assistant_orig_indexHtml')) localStorage.setItem('__ai_assistant_orig_indexHtml', s);
  const a = s.indexOf('      // Unordered lists'), b = s.indexOf('      // Ordered lists');
  if (a < 0 || b < 0) return {error: 'markers not found'};
  const NEW = String.raw`      // Unordered lists (indent-aware)
      md = md.replace(/^(?:[ \t]*- .+\n?)+/gm, function(match) {
        var items = match.trim().split('\n').map(function(line) {
          var lead = (line.match(/^[ \t]*/) || [''])[0].replace(/\t/g, '  ').length;
          var pad = Math.floor(lead / 2) * 14;
          var text = line.replace(/^[ \t]*- /, '');
          return '<li' + (pad ? ' style="margin-left:' + pad + 'px"' : '') + '>' + text + '</li>';
        });
        return '<ul>' + items.join('') + '</ul>';
      });

`;
  rec.indexHtml = s.slice(0, a) + NEW + s.slice(b);
  await new Promise((res, rej) => {
    const tx = db.transaction('plugins', 'readwrite');
    tx.objectStore('plugins').put(rec);
    tx.oncomplete = () => res(); tx.onerror = () => rej(tx.error);
  });
  return {patched: true, oldLen: s.length, newLen: rec.indexHtml.length};
})()
"""

ws = connect()
print(json.dumps(run(ws, EXPR)))
