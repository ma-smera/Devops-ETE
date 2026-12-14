// Build check: every source file must compile and the app must load without errors.
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const files = fs.readdirSync(path.join(root, 'src')).filter((f) => f.endsWith('.js'));
for (const f of files) {
  execFileSync(process.execPath, ['--check', path.join(root, 'src', f)]);
  console.log(`compiled  src/${f}`);
}
const { createApp } = require('../src/app');
const { createStore } = require('../src/store');
createApp(createStore());
console.log(`Build OK: ${files.length} source files compiled, app loads (version ${require('../package.json').version})`);
