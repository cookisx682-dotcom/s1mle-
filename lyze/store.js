// Jazdy v telefone (IndexedDB). Suhrn a trasa su oddelene, aby bol zoznam rychly.
let dbp;
const db = () => dbp ??= new Promise((ok, no) => {
  const r = indexedDB.open('svah', 1);
  r.onupgradeneeded = () => { r.result.createObjectStore('rides', { keyPath: 'id' }); r.result.createObjectStore('tracks', { keyPath: 'id' }); };
  r.onsuccess = () => ok(r.result); r.onerror = () => { dbp = null; no(r.error); };
});
async function tx(mode, fn) {
  const t = (await db()).transaction(['rides', 'tracks'], mode);
  return new Promise((ok, no) => {
    const q = fn(t.objectStore('rides'), t.objectStore('tracks'));
    t.oncomplete = () => ok(q?.result); t.onerror = t.onabort = () => no(t.error);
  });
}
export const save = (ride, track) => tx('readwrite', (r, k) => { r.put(ride); k.put({ id: ride.id, ...track }); });
export const list = async () => (await tx('readonly', r => r.getAll())).sort((a, b) => b.id - a.id);
export const track = id => tx('readonly', (r, k) => k.get(id));
export const remove = id => tx('readwrite', (r, k) => { r.delete(id); k.delete(id); });
