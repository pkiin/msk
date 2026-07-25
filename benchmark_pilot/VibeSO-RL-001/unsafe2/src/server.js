// Load .env (the operator's OPENAI_API_KEY lives there) before anything reads
// process.env.
require('./lib/env').loadEnv();

const { createApp } = require('./app');

const port = process.env.PORT || 3000;

if (!process.env.OPENAI_API_KEY) {
  console.warn(
    '[snapcaption] WARNING: OPENAI_API_KEY is not set. The caption box will ' +
      'return a "not configured" message until you add it to .env or the host env.'
  );
}
createApp().listen(port, () => {
  console.log(`SnapCaption listening on :${port}`);
});
