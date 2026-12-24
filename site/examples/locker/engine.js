indium.engine.onStart(async (start) => {
  const [child] = start.children;
  if (child) return follow(child); // started again: a subtask has it already
  const page = await indium.web.open({ url: start.descriptor.requests[0].url });
  const locked = await page.evaluate(() => document.querySelector('#password') !== null);
  let password = '';
  if (locked) {
    const answer = await indium.prompt.form({
      title: 'This file has a password',
      fields: [{ name: 'password', title: 'Password', type: 'secret', required: true }],
    });
    if (!answer) return indium.state({ failed: 'No password was entered.' });
    password = answer.password;
  }
  await page.evaluate((password) => {
    if (password) document.querySelector('#password').value = password;
    document.querySelector('#download').click();
  }, password);
});

// The file the page sends after the click arrives here.
indium.engine.onPage(async (event) => {
  if (event.type !== 'download') return;
  try {
    await indium.create({ files: [{ ref: event.ref, name: event.name }] });
  } catch (error) {
    indium.state({ failed: error.message });
  }
});

indium.engine.onChild(({ child }) => follow(child));

function follow(child) {
  if (child.state === 'failed') return indium.state({ failed: child.error });
  if (child.state !== 'completed') return indium.progress({ received: child.received, expected: child.expected });
  indium.files(child.files);
  indium.state('completed');
}
