const { createApp } = require('./app');
const { createStore } = require('./store');

const PORT = process.env.PORT || 3000;
const store = createStore(process.env.MONGO_URL);

async function start() {
  for (let attempt = 1; ; attempt += 1) {
    try {
      await store.connect();
      break;
    } catch (err) {
      console.log(`Waiting for MongoDB (attempt ${attempt}): ${err.message}`);
      if (attempt >= 10) throw err;
      await new Promise((r) => setTimeout(r, 3000));
    }
  }
  console.log(`Storage: ${store.kind}`);
  createApp(store).listen(PORT, () => console.log(`Cats vs Dogs listening on port ${PORT}`));
}

start().catch((err) => {
  console.error('Failed to start:', err);
  process.exit(1);
});
