/** Takes files that are dropped anywhere on the page. Otherwise the browser would open them and leave the page. */

export function enableDrop(handle: (files: readonly File[]) => void): void {
  const show = (isDragging: boolean): void => {
    document.body.classList.toggle("dragging", isDragging);
  };
  document.addEventListener("dragover", (event) => {
    if (!hasFiles(event)) return;
    event.preventDefault();
    show(true);
  });
  document.addEventListener("dragleave", (event) => {
    if (event.relatedTarget === null) show(false);
  });
  document.addEventListener("drop", (event) => {
    if (!hasFiles(event)) return;
    event.preventDefault();
    show(false);
    handle([...(event.dataTransfer?.files ?? [])]);
  });
}

/** False for a text or a link that is dragged. */
function hasFiles(event: DragEvent): boolean {
  return event.dataTransfer?.types.includes("Files") ?? false;
}
