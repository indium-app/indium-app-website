const jobs = new Map(); // 在跑的任務：id → { files, requests, done }

// 新建任務視窗輸入 inbox://主機/路徑，下載 https://主機/路徑。
const realURL = (input) => input.replace(/^inbox:/, 'https:');
const nameOf = (url) => decodeURIComponent(new URL(url).pathname.split('/').pop()) || 'download';

indium.daemon.onAdd(async (input) => {
  const url = realURL(input);
  return { files: [{ name: nameOf(url), request: url }] };
});

// ---- 引擎：每則訊息都說是哪個任務 ----

indium.engine.onStart(async (start) => {
  const finished = start.transfers.filter((transfer) => transfer.phase === 'finished').map((transfer) => transfer.file);
  jobs.set(start.task, { files: start.files, requests: start.descriptor.requests, done: new Set(finished) });
  if (start.transfers.some((transfer) => transfer.phase === 'running')) return; // 還在抓，等 onTransfer
  await next(start.task);
});

// handle.add 加了檔案：清單變長，接著做。
indium.engine.onUpdate(async (update) => {
  const job = jobs.get(update.task);
  if (job && update.descriptor) Object.assign(job, { files: update.files, requests: update.descriptor.requests });
});

indium.engine.onTransfer(async (event) => {
  const job = jobs.get(event.task);
  if (!job) return;
  if (event.type === 'progress') indium.task(event.task).progress({ received: event.received, expected: event.expected });
  if (event.type === 'failed') { jobs.delete(event.task); indium.task(event.task).state({ failed: event.message }); }
  if (event.type === 'finished') { job.done.add(event.file); await next(event.task); }
});

indium.engine.onStop((stop) => { jobs.delete(stop.task); });

const pathOf = (file) => (file.path ? `${file.path}/${file.name}` : file.name);

async function next(id) {
  const job = jobs.get(id), task = indium.task(id);
  const index = job.files.findIndex((file) => !job.done.has(pathOf(file)));
  if (index >= 0) return task.transfer({ request: job.requests[index], file: pathOf(job.files[index]) });
  task.files(job.files.map((file) => ({ path: pathOf(file), size: task.fs.size(pathOf(file)), received: task.fs.size(pathOf(file)) })));
  task.state('completed');
  jobs.delete(id);
}

// ---- 介面 ----

indium.operation.onRequest(async (req) => {
  if (req.path !== '/api/add') return { status: 404, body: { error: 'no such path' } };
  const url = new URL(req.json().url).href;
  const files = [{ name: nameOf(url), request: url }];
  const saved = indium.storage.get('folder');
  const folder = saved && await indium.tasks.handle(saved); // 使用者刪了任務或收回管理權：null
  if (folder) {
    await folder.add(files); // 同意過了，不再問
    return { added: true };
  }
  const created = await indium.tasks.create({ name: '收件匣', folder: true, engine: 'self', files });
  if (created && created.managed) indium.storage.set('folder', created.id);
  return { added: created !== null };
});
