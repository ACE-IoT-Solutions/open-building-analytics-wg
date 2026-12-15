import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const root=process.argv[2];
const wasm=await import(pathToFileURL(root+'/web/pkg/oba_wasm.js').href);
await wasm.default({module_or_path:fs.readFileSync(root+'/web/pkg/oba_wasm_bg.wasm')});
for(const line of fs.readFileSync(0,'utf8').trimEnd().split('\n')) {
 const {id,requestJSON}=JSON.parse(line);
 process.stdout.write(wasm.run_aircx(id,requestJSON)+'\n');
}
