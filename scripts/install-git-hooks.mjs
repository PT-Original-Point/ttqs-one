import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const root = process.cwd();
const hookPath = path.join(root, '.githooks', 'pre-push');
if (!fs.statSync(hookPath).isFile()) throw new Error('TTQS_PRE_PUSH_HOOK_NOT_REGULAR_FILE');
try { fs.chmodSync(hookPath, 0o755); } catch {}
execFileSync('git', ['config', 'core.hooksPath', '.githooks'], { cwd: root, stdio: 'inherit' });
process.stdout.write('TTQS_PRE_PUSH_HOOK_INSTALLED .githooks/pre-push -> exact outgoing commit verification\n');
