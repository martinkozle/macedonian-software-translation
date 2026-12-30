/** Marks the searched words without a change to the HTML, which already has the marks of the mistakes. */

/** The name in the style: ::highlight(searched). */
const NAME = "searched";

/** An empty query takes the marks away. A browser without highlights shows the texts without them. */
export function highlight(query: string, elements: Iterable<Element>): void {
  if (!("highlights" in CSS)) return;
  const ranges = query ? [...elements].flatMap((element) => findRanges(element, query.toLowerCase())) : [];
  CSS.highlights.set(NAME, new Highlight(...ranges));
}

function findRanges(element: Element, query: string): Range[] {
  const ranges: Range[] = [];
  const nodes = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  while (nodes.nextNode()) {
    const node = nodes.currentNode;
    const text = node.textContent?.toLowerCase() ?? "";
    for (let start = text.indexOf(query); start >= 0; start = text.indexOf(query, start + query.length)) {
      const range = new Range();
      range.setStart(node, start);
      range.setEnd(node, start + query.length);
      ranges.push(range);
    }
  }
  return ranges;
}
