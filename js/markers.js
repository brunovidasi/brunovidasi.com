// ==========================================================================
// The markers that slide to the active file in the explorer and the active
// tab in the tab bar.
//
// Both lists are rebuilt from scratch on every change, so a highlight on the
// rows themselves could never animate. These two elements live outside the
// lists and are moved to wherever the active row ended up.
// ==========================================================================

export function initMarkers(){
  const explorer = document.querySelector('.explorer');
  const tree = document.getElementById('fileTree');
  const bar = document.getElementById('tabBar');
  const fileMarker = document.getElementById('fileMarker');
  const tabMarker = document.getElementById('tabMarker');
  let queued = 0;

  function place(){
    queued = 0;
    // A file's folders are highlighted along with it; the marker goes to the
    // innermost row that isn't inside a collapsed one.
    const row = [...tree.querySelectorAll('.tree-item.active')].filter(r => r.offsetHeight).pop();
    fileMarker.hidden = !row;
    if(row){
      const y = row.getBoundingClientRect().top - explorer.getBoundingClientRect().top + explorer.scrollTop;
      fileMarker.style.transform = `translateY(${y}px)`;
      fileMarker.style.height = row.offsetHeight + 'px';
    }

    const tab = bar.querySelector('.tab.active');
    tabMarker.hidden = !tab;
    if(tab){
      const x = tab.getBoundingClientRect().left - bar.getBoundingClientRect().left;
      tabMarker.style.transform = `translateX(${x}px)`;
      tabMarker.style.width = tab.offsetWidth + 'px';
    }
  }

  function queue(){
    if(!queued) queued = requestAnimationFrame(place);
  }

  const changes = new MutationObserver(queue);
  changes.observe(tree, { childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'style', 'hidden'] });
  changes.observe(bar, { childList: true });
  bar.addEventListener('scroll', queue, { passive: true });
  new ResizeObserver(queue).observe(explorer);
  document.fonts.ready.then(queue);
  queue();
}
