const load = () => JSON.parse(indium.storage.get('links') || '[]');
const save = (links) => indium.storage.set('links', JSON.stringify(links));

indium.operation.onRequest(async (req) => {
  const links = load();
  switch (`${req.method} ${req.path}`) {
    case 'GET /api/links':
      return { links };
    case 'POST /api/links': {
      const url = new URL(req.json().url).href; // 不是網址就丟錯誤，頁面收到 500
      if (!links.includes(url)) save([...links, url]);
      return { links: load() };
    }
    case 'POST /api/download': {
      if (!links.length) return { status: 400, body: { error: '還沒有書籤' } };
      const task = await indium.tasks.create({ name: '書籤', folder: true, files: links });
      return { created: task !== null }; // 使用者按取消時是 null
    }
    default:
      return { status: 404, body: { error: 'no such path' } };
  }
});
