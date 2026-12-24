const PIECE = 4 * 1024 * 1024; // 4 MB at a time: a plug-in's memory is limited
const partFile = (index) => `part-${index}`;

let target, parts;
const received = new Map(); // how much of each part is here

const ask = async (url) => (await fetch(url)).json(); // { "name": "big.iso", "parts": ["https://...", ...] }

// The user sees one file; what it is made of is this engine's matter.
indium.engine.onAdd(async (request) => {
  const { name } = await ask(request.url);
  return { files: [{ name }] };
});

indium.engine.onStart(async (start) => {
  target = start.files[0].name;
  parts = (start.saved || await ask(start.descriptor.requests[0].url)).parts;
  indium.save({ parts });
  // The engine may be ended and started again at any time, so look first which parts have a subtask already.
  const known = new Map(start.children.map((child) => [child.files[0].path, child]));
  for (let i = 0; i < parts.length; i++) {
    const child = known.get(partFile(i));
    received.set(partFile(i), child ? child.received : 0);
    if (child && child.state !== 'failed') continue;
    if (child) await child.remove();
    await indium.create({ files: [{ name: partFile(i), request: parts[i] }] });
  }
  joinWhenReady();
});

indium.engine.onChild(({ type, child }) => {
  if (type === 'progress') {
    received.set(child.files[0].path, child.received);
    indium.progress({ received: [...received.values()].reduce((sum, n) => sum + n, 0), phase: 'Downloading the parts' });
  } else if (type === 'failed') {
    indium.state({ failed: child.error });
  } else if (type === 'finished') {
    joinWhenReady();
  }
});

function joinWhenReady() {
  if (!parts.every((_, i) => indium.fs.exists(partFile(i)))) return;
  if (indium.fs.exists(target)) indium.fs.remove(target); // joined halfway last time
  for (let i = 0; i < parts.length; i++) {
    const size = indium.fs.size(partFile(i));
    for (let at = 0; at < size; at += PIECE) {
      indium.fs.appendBase64(target, indium.fs.readBase64(partFile(i), at, PIECE));
    }
  }
  parts.forEach((_, i) => indium.fs.remove(partFile(i)));
  const size = indium.fs.size(target);
  indium.files([{ path: target, size, received: size }]);
  indium.state('completed');
}
