/**
 * Cleans up the HTML made from blog and insight Markdown files.
 *
 * 1. The page template already shows the title as the main heading (h1), so an
 *    h1 that opens the post and repeats the title is dropped. Any other h1 becomes an h2.
 * 2. Links to pages on this site get their trailing slash, so Google sees one address per page.
 */
const normalize = (s) => String(s ?? '').toLowerCase().replace(/[^a-z0-9]+/g, '');
const textOf = (node) => (node.type === 'text' ? node.value : (node.children ?? []).map(textOf).join(''));

const withSlash = (href) => {
  const match = /^((?:https?:\/\/(?:www\.)?hugheyllc\.com)?)(\/[^?#]*)(.*)$/.exec(href);
  if (!match) return href;
  const [, , pathname, rest] = match;
  const last = pathname.split('/').pop();
  if (pathname.startsWith('//') || pathname.startsWith('/api/') || last === '' || last.includes('.')) return href;
  return `${match[1]}${pathname}/${rest}`;
};

export function cleanPostHtml() {
  return (tree, file) => {
    const title = file?.data?.astro?.frontmatter?.title;
    const first = tree.children.find((n) => n.type === 'element');
    if (first?.tagName === 'h1' && normalize(textOf(first)) === normalize(title)) {
      tree.children.splice(tree.children.indexOf(first), 1);
    }
    const visit = (node) => {
      if (node.tagName === 'h1') node.tagName = 'h2';
      if (node.tagName === 'a' && typeof node.properties?.href === 'string') {
        node.properties.href = withSlash(node.properties.href);
      }
      (node.children ?? []).forEach(visit);
    };
    visit(tree);
  };
}
