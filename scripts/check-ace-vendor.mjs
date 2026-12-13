import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
const directory = new URL('../web/src/vendor/ace/', import.meta.url);
const manifest = JSON.parse(readFileSync(new URL('manifest.json', directory), 'utf8'));
if (manifest.policy === 'original-styles-only') {
  if (manifest.files.length || existsSync(new URL('system.css', directory))) throw new Error('ACE source redistribution conflicts with owner stylesheet decision');
  if (!existsSync(new URL('../web/src/styles/theme.scss', import.meta.url))) throw new Error('Original stylesheet is missing');
  console.log('Style provenance: original theme; no ACE source distributed');
}
for (const entry of manifest.files) {
  const actual = createHash('sha256').update(readFileSync(new URL(entry.path, directory))).digest('hex');
  if (actual !== entry.sha256) throw new Error(`ACE vendor drift: ${entry.path}`);
}
if (manifest.files.length) console.log(`ACE vendor: ${manifest.files.length} hashes verified`);
