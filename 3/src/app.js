const os = require('os');
const path = require('path');
const express = require('express');
const { ANIMALS } = require('./store');
const pkg = require('../package.json');

function createApp(store) {
  const app = express();
  const version = process.env.APP_VERSION || pkg.version;

  app.use(express.static(path.join(__dirname, '..', 'public')));

  app.get('/', async (req, res, next) => {
    try {
      const votes = await store.getVotes();
      res.send(renderPage(votes, version, store.kind));
    } catch (err) { next(err); }
  });

  app.post('/vote/:animal', async (req, res, next) => {
    const { animal } = req.params;
    if (!ANIMALS.includes(animal)) return res.status(404).json({ error: 'unknown animal' });
    try {
      await store.addVote(animal);
      res.redirect('/');
    } catch (err) { next(err); }
  });

  app.get('/api/votes', async (req, res, next) => {
    try { res.json(await store.getVotes()); } catch (err) { next(err); }
  });

  app.get('/health', (req, res) => {
    const ready = store.isReady();
    res.status(ready ? 200 : 503).json({ status: ready ? 'ok' : 'db-unavailable', version, storage: store.kind });
  });

  return app;
}

function renderPage(votes, version, storage) {
  return `<!DOCTYPE html>
<html>
<head><title>Cats vs Dogs</title><link rel="stylesheet" href="/style.css"></head>
<body>
  <h1>Cats vs Dogs</h1>
  <p class="message">Which one do you like more? Cast your vote!</p>
  <form method="post" action="/vote/cats"><button class="btn cats">Cats (${votes.cats})</button></form>
  <form method="post" action="/vote/dogs"><button class="btn dogs">Dogs (${votes.dogs})</button></form>
  <div class="info">
    <p><span class="badge">Version ${version}</span></p>
    <p><b>Votes stored in:</b> ${storage === 'mongodb' ? 'MongoDB' : 'memory'}</p>
    <p><b>Served by container:</b> ${os.hostname()}</p>
  </div>
</body>
</html>`;
}

module.exports = { createApp };
