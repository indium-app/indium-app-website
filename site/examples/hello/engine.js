// hello://world was pasted: say which files are in it.
indium.engine.onAdd((request) => {
  const name = new URL(request.url).hostname;
  return { files: [{ name: `${name}.txt` }] };
});

// The user agreed: make the files in the task's folder.
indium.engine.onStart((start) => {
  const { name } = start.files[0];
  indium.fs.writeText(name, 'Hello');
  indium.files([{ path: name, size: 5 }]);
  indium.state('completed');
});
