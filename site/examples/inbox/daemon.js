const jobs = new Map(); // the tasks that run: id -> { files, requests, done }

// inbox://host/path in the new-task window downloads https://host/path.
const realURL = (input) => input.replace(/^inbox:/, 'https:');
const nameOf = (url) => decodeURIComponent(new URL(url).pathname.split('/').pop()) || 'download';

indium.engine.onAdd((request) => {
  const url = realURL(request.url);
  return { files: [{ name: nameOf(url), request: url }] };
});

// ---- The engine: every message says which task it is about ----

indium.engine.onStart(async (start) => {
  const finished = start.children.filter((child) => child.state === 'completed').map((child) => child.files[0].path);
  jobs.set(start.task, { files: start.files, requests: start.descriptor.requests, done: new Set(finished) });
  if (start.children.some((child) => !['completed', 'failed'].includes(child.state))) return; // still fetching: wait for onChild
  await next(start.task);
});

// handle.add added files: the list is longer, go on.
indium.engine.onUpdate(async (update) => {
  const job = jobs.get(update.task);
  if (job && update.descriptor) Object.assign(job, { files: update.files, requests: update.descriptor.requests });
});

indium.engine.onChild(async ({ type, task, child }) => {
  const job = jobs.get(task);
  if (!job) return;
  if (type === 'progress') indium.task(task).progress({ received: child.received, expected: child.expected });
  if (type === 'failed') { jobs.delete(task); indium.task(task).state({ failed: child.error }); }
  if (type === 'finished') { job.done.add(child.files[0].path); await next(task); }
});

indium.engine.onStop((stop) => { jobs.delete(stop.task); });

const pathOf = (file) => (file.path ? `${file.path}/${file.name}` : file.name);

async function next(id) {
  const job = jobs.get(id), task = indium.task(id);
  const index = job.files.findIndex((file) => !job.done.has(pathOf(file)));
  if (index >= 0) return task.create({ files: [{ ...job.files[index], request: job.requests[index] }] });
  task.files(job.files.map((file) => ({ path: pathOf(file), size: task.fs.size(pathOf(file)), received: task.fs.size(pathOf(file)) })));
  task.state('completed');
  jobs.delete(id);
}

// ---- The interface ----

indium.operation.onRequest(async (req) => {
  if (req.path !== '/api/add') return { status: 404, body: { error: 'no such path' } };
  const url = new URL(req.json().url).href;
  const files = [{ name: nameOf(url), request: url }];
  const saved = indium.storage.get('folder');
  const folder = saved && await indium.tasks.handle(saved); // null: the user deleted the task or took it back
  if (folder) {
    await folder.add(files); // agreed before, so nobody is asked
    return { added: true };
  }
  const created = await indium.tasks.create({ name: 'Inbox', folder: true, engine: 'self', files });
  if (created && created.managed) indium.storage.set('folder', created.id);
  return { added: created !== null };
});
