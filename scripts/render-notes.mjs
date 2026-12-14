/** Build-time markdown subset; raw HTML and unsafe link protocols remain disabled. */
import { createRequire } from 'node:module';
const require = createRequire(new URL('../web/package.json', import.meta.url));
const MarkdownIt = require('markdown-it');
const katex = require('katex');
const parser = new MarkdownIt({ html: false, linkify: false, typographer: false });
parser.disable(['image']);
parser.inline.ruler.after('escape', 'math_inline', (state, silent) => {
  if (state.src[state.pos] !== '$') return false;
  const end = state.src.indexOf('$', state.pos + 1);
  if (end < 0 || state.src.slice(state.pos + 1, end).includes('\n')) return false;
  if (!silent) { const token = state.push('math_inline', '', 0); token.content = state.src.slice(state.pos + 1, end); }
  state.pos = end + 1;
  return true;
});
parser.renderer.rules.math_inline = (tokens, index) => katex.renderToString(tokens[index].content, { trust: false, throwOnError: true, output: 'htmlAndMathml' });
// Keep wide authored tables inside an explicit keyboard-scrollable presentation region.
parser.renderer.rules.table_open = () => '<div class="table-scroll" role="region" aria-label="Rule note table" tabindex="0"><table>\n';
parser.renderer.rules.table_close = () => '</table></div>\n';
const defaultLinkOpen = parser.renderer.rules.link_open || ((tokens, index, options, env, renderer) => renderer.renderToken(tokens, index, options));
parser.renderer.rules.link_open = (tokens, index, options, env, renderer) => {
  const href = tokens[index].attrGet('href');
  if (env.documentUrl && href && !/^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(href)) {
    const resolved = new URL(href, env.documentUrl);
    if (resolved.protocol === 'https:' || resolved.protocol === 'http:') tokens[index].attrSet('href', resolved.href);
  }
  return defaultLinkOpen(tokens, index, options, env, renderer);
};
export function renderNotes(markdown, documentUrl) { return parser.render(markdown, { documentUrl }); }
