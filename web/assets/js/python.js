// Runs the showcase's own Python in the visitor's browser. Nothing downloads until the first call.
//   import {python} from './python.js';  const result = await python('reconcile', {rows, limit}, say);
let ready;

async function start(say) {
  say('Downloading the Python runtime…');
  const {loadPyodide} = await import('../pyodide/pyodide.mjs');
  const runtime = await loadPyodide();
  say('Starting…');
  const modules = await fetch(new URL('../py/showcase.zip', import.meta.url));
  if (!modules.ok) throw new Error(`HTTP ${modules.status}`);
  runtime.unpackArchive(await modules.arrayBuffer(), 'zip', {extractDir: '/showcase-app'});
  runtime.runPython("import sys; sys.path.insert(0, '/showcase-app')");
  return runtime.pyimport('showcase.browser_api');
}

export async function python(name, args, say = () => {}) {
  ready ??= start(say).catch(error => { ready = undefined; throw error; });   // a failed download can be retried
  return JSON.parse((await ready).call(name, JSON.stringify(args)));
}
