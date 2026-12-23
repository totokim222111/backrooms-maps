// node game/validate.mjs folder    the Khronos glTF validator over every .glb below a folder, with the pictures next to it
import {readFileSync, readdirSync} from 'node:fs'; import {createRequire} from 'node:module'; import path from 'node:path'; const v = createRequire(process.env.VALIDATOR ? path.resolve(process.env.VALIDATOR) : import.meta.url)('gltf-validator'); let bad = 0;
for (const f of readdirSync(process.argv[2], {recursive: true}).filter(f => f.endsWith('.glb'))) {
  const p = path.join(process.argv[2], f), r = await v.validateBytes(new Uint8Array(readFileSync(p)), {maxIssues: 0, externalResourceFunction: async u => new Uint8Array(readFileSync(path.join(path.dirname(p), decodeURIComponent(u))))}), by = {};
  for (const m of r.issues.messages) by[`${['error', 'warning', 'info', 'hint'][m.severity]} ${m.code}`] = (by[`${['error', 'warning', 'info', 'hint'][m.severity]} ${m.code}`] || 0) + 1; bad += r.issues.numErrors; console.log(f, 'errors', r.issues.numErrors, 'warnings', r.issues.numWarnings, JSON.stringify(by), JSON.stringify(r.issues.messages.filter(m => !m.severity).slice(0, 2)));
}
process.exit(bad ? 1 : 0);
