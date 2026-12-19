/* Run after cp9's New York season initialization. Keep the existing tab handler. */
(function attachSeasonArt() {
  const frame = document.querySelector('#seasons .sea-f');
  if (!frame) return;
  const hydrate = () => {
    const template = frame.querySelector('.sea-p.on template');
    if (template) template.replaceWith(template.content.cloneNode(true));
  };
  hydrate();
  const observer = new MutationObserver(hydrate);
  frame.querySelectorAll('.sea-p').forEach(panel =>
    observer.observe(panel, {attributes:true,attributeFilter:['class']}));
})();
