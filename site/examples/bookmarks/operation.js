const load = () => JSON.parse(indium.storage.get('links') || '[]');
const save = (links) => indium.storage.set('links', JSON.stringify(links));

indium.operation.onRequest(async (req) => {
  const links = load();
  switch (`${req.method} ${req.path}`) {
    case 'GET /api/links':
      return { links };
    case 'POST /api/links': {
      const url = new URL(req.json().url).href; // not an address: this throws, and the page gets a 500
      if (!links.includes(url)) save([...links, url]);
      return { links: load() };
    }
    case 'POST /api/download': {
      if (!links.length) return { status: 400, body: { error: 'There are no bookmarks yet' } };
      const task = await indium.tasks.create({ name: 'Bookmarks', folder: true, files: links });
      return { created: task !== null }; // null when the user cancelled
    }
    default:
      return { status: 404, body: { error: 'no such path' } };
  }
});
