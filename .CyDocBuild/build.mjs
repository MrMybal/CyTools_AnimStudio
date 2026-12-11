import { readFile, copyFile } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const directory = fileURLToPath(new URL('.', import.meta.url));
const pkg = JSON.parse(await readFile(new URL('node_modules/cydoc/package.json', import.meta.url), 'utf8'));
if (pkg.version !== '0.2.0') throw new Error('This manual requires CyDoc 0.2.0.');
const command = process.argv[2] || 'build';
if (!['build', 'check'].includes(command)) throw new Error('Expected build or check.');
const result = spawnSync(process.execPath, [fileURLToPath(new URL('node_modules/cydoc/tools/cli.mjs', import.meta.url)), command, 'cydoc.config.json'], { cwd: directory, stdio: 'inherit' });
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status || 1);
await copyFile(new URL('DocAI.md', import.meta.url), new URL('../Documentation/DocAI.md', import.meta.url));
await copyFile(new URL('node_modules/cydoc/LICENSE', import.meta.url), new URL('../Documentation/DocData/CyDoc-MIT.txt', import.meta.url));
