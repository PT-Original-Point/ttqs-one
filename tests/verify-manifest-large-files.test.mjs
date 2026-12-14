import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync, spawnSync } from 'node:child_process';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const verifier = path.join(repoRoot, 'scripts', 'verify-manifest.mjs');
const emptySha = crypto.createHash('sha256').update(Buffer.alloc(0)).digest('hex');

function git(cwd, args) {
  return execFileSync('git', args, { cwd, encoding: 'utf8' });
}

test('verify-manifest handles tracked path lists larger than Node default maxBuffer', (t) => {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'ttqs-verify-manifest-large-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));

  git(cwd, ['init', '-q']);
  const release = path.join(cwd, 'release');
  fs.mkdirSync(release);

  const lines = [];
  const groupCount = 36;
  const filesPerGroup = 500;
  for (let group = 0; group < groupCount; group += 1) {
    const groupName = 'group-' + String(group).padStart(2, '0');
    const groupPath = path.join(cwd, 'bulk', groupName);
    fs.mkdirSync(groupPath, { recursive: true });
    for (let index = 0; index < filesPerGroup; index += 1) {
      const name = 'entry-' + String(index).padStart(4, '0') + '-' + 'x'.repeat(60) + '.txt';
      fs.writeFileSync(path.join(groupPath, name), Buffer.alloc(0));
      lines.push(emptySha + '  bulk/' + groupName + '/' + name);
    }
  }

  const manifest = Buffer.from(lines.join('\n') + '\n', 'utf8');
  const manifestPath = path.join(release, 'MANIFEST.sha256');
  fs.writeFileSync(manifestPath, manifest);
  const selfSha = crypto.createHash('sha256').update(manifest).digest('hex');
  fs.writeFileSync(
    path.join(release, 'MANIFEST.sha256.sha256'),
    selfSha + '  release/MANIFEST.sha256\n'
  );
  git(cwd, ['add', '--all']);

  const tracked = spawnSync('git', ['ls-files', '-z'], {
    cwd,
    maxBuffer: 128 * 1024 * 1024
  });
  assert.equal(tracked.status, 0, tracked.stderr.toString('utf8'));
  assert.ok(
    tracked.stdout.length > 1024 * 1024,
    'fixture must exceed the default 1 MiB child-process buffer'
  );

  const result = spawnSync(process.execPath, [verifier], { cwd, encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  const report = JSON.parse(result.stdout);
  assert.equal(report.status, 'PASS');
  assert.equal(report.entries, groupCount * filesPerGroup);
  assert.equal(report.trackedManaged, groupCount * filesPerGroup);
});
