(() => {
  const $ = id => document.getElementById(id);
  const nodes = selector => Array.from(document.querySelectorAll(selector));
  const narrow = window.matchMedia('(max-width:1100px)');
  let route = 'all', view = narrow.matches ? 'pocket' : 'network', stop = null;
  let trigger = null;
  const card = $('station-card');
  function dismiss(restore = false) {
    card.hidden = true;
    if (restore && trigger) trigger.focus({preventScroll:true});
    trigger = null;
  }
  function placeCard() {
    if (card.hidden || !trigger) return;
    const anchor = trigger.getBoundingClientRect();
    if (anchor.bottom < 0 || anchor.top > window.innerHeight) { dismiss(); return; }
    const width = card.offsetWidth, height = card.offsetHeight;
    card.style.left = Math.max(10, Math.min(anchor.left + anchor.width / 2 - width / 2, document.documentElement.clientWidth - width - 10)) + 'px';
    const lower = anchor.bottom + 8;
    card.style.top = Math.max(8, lower + height < window.innerHeight - 8 ? lower : anchor.top - height - 8) + 'px';
  }
  $('card-close').addEventListener('click', () => dismiss(true));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !card.hidden) dismiss(true); });
  window.addEventListener('resize',placeCard);
  window.addEventListener('scroll',placeCard,{capture:true,passive:true});
  document.addEventListener('pointerdown',e => { if (!card.hidden && !e.target.closest('#station-card,[data-stop]')) dismiss(); });
  const detailLinkText = href => href.startsWith('#tool-') ? 'Open directory entry ↓' : 'Read this workflow ↓';
  function render() {
    document.querySelector('.map-key').hidden = view !== 'network';
    $('board-guide').textContent = view === 'network'
      ? 'Read from left to right. Filled circles name the agents doing the work. Black diamonds show where I act or decide, including the final choice on each line. Outlined symbols identify apps and shared records. The gold circuit shows how I improve the system.'
      : 'Each card follows one job from evidence to decision and outcome. Choose a workflow to focus on it, or select a step for details.';
    $('network').hidden = view !== 'network';
    $('pocket').hidden = view !== 'pocket';
    for (const button of nodes('[data-view]')) button.setAttribute('aria-pressed', String(button.dataset.view === view));
    for (const button of nodes('[data-pick]')) button.setAttribute('aria-pressed', String(button.dataset.pick === route));
    for (const item of nodes('[data-routes]')) {
      const dim = route !== 'all' && !item.dataset.routes.split(' ').includes(route);
      if (item.classList.contains('pocketcard')) item.hidden = dim;
      else item.classList.toggle('faded', dim);
    }
    for (const item of nodes('[data-stop]')) item.classList.toggle('selected', item.dataset.stop === stop);
    const info = stationData[stop], path = routeData[route], link = $('inspect-link');
    $('inspect-name').textContent = info ? info[0] + ' · ' + info[1] : path ? path[0] : 'Explore a workflow step';
    $('inspect-detail').textContent = info ? info[2] : path ? 'My decision: ' + path[1] + '. Outcome: ' + path[2] + '.' : 'Select a step to see who does the work, or choose a workflow to follow it from evidence to outcome.';
    link.href = info ? info[3] : path ? '#workflow-' + route : '#workflows';
    link.textContent = info ? detailLinkText(info[3]) : path ? 'Read this workflow ↓' : 'Read the workflows ↓';
  }
  document.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (event.target.closest('#card-link')) dismiss();
    const item = event.target.closest('[data-pick],[data-view],[data-stop],a[href^="#tool-"]');
    if (!item) return;
    if (item.dataset.pick) { dismiss(); route = item.dataset.pick; stop = null; }
    else if (item.dataset.view) { dismiss(); view = item.dataset.view; }
    else if (item.dataset.stop) {
      event.preventDefault();
      stop = item.dataset.stop;
      if (route !== 'all' && !stationData[stop][4].includes(route)) route = 'all';
      render();
      trigger = item;
      $('card-title').textContent = stationData[stop][0] + ' · ' + stationData[stop][1];
      $('card-text').textContent = stationData[stop][2];
      $('card-link').href = stationData[stop][3];
      $('card-link').textContent = detailLinkText(stationData[stop][3]);
      card.hidden = false;
      placeCard();
      $('card-close').focus({preventScroll:true});
      return;
    } else {
      dismiss();
      const entry = $(item.getAttribute('href').slice(1));
      if (entry) { entry.open = true; entry.querySelector('summary')?.focus({preventScroll:true}); }
      return;
    }
    render();
  });
  narrow.addEventListener('change', () => { view = narrow.matches ? 'pocket' : 'network'; render(); });
  const revealEntry = () => { const item = $(location.hash.slice(1)); if (item?.tagName === 'DETAILS') item.open = true; };
  window.addEventListener('hashchange', revealEntry);
  revealEntry(); document.documentElement.classList.add('js'); render();
})();
