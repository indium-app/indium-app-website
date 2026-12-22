const PIECE = 4 * 1024 * 1024; // 一次搬 4 MB：插件的記憶體有上限
const partFile = (index) => `part-${index}`;

let target, parts;
const received = new Map(); // 每一段抓了多少

indium.engine.onStart(async (start) => {
  target = start.files[0].name;
  parts = start.descriptor.options.parts;
  // 引擎隨時可能被結束再重新啟動，所以先看哪些段已經抓好、哪些還在抓。
  const known = new Map(start.transfers.map((transfer) => [transfer.file, transfer]));
  for (let i = 0; i < parts.length; i++) {
    const transfer = known.get(partFile(i));
    received.set(partFile(i), transfer ? transfer.receivedBytes : 0);
    if (transfer && ['running', 'finished'].includes(transfer.phase)) continue;
    await indium.transfer({ request: parts[i], file: partFile(i) });
  }
  joinWhenReady();
});

indium.engine.onTransfer((event) => {
  if (event.type === 'progress') {
    received.set(event.file, event.received);
    indium.progress({ received: [...received.values()].reduce((sum, n) => sum + n, 0), phase: '下載各段' });
  } else if (event.type === 'failed') {
    indium.state({ failed: event.message });
  } else {
    joinWhenReady();
  }
});

function joinWhenReady() {
  if (!parts.every((_, i) => indium.fs.exists(partFile(i)))) return;
  if (indium.fs.exists(target)) indium.fs.remove(target); // 上次接到一半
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
