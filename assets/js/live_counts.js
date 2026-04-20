// Mocked "climbers currently at each boulder" counts.
// Renders a red badge on each pin and keeps the top-right total in sync.
(function () {
  const ids = (window.MMConfig && window.MMConfig.markerIds) || [];
  const counts = Object.create(null);

  // Seed: most boulders empty, a few with 1-3 climbers
  for (const id of ids) {
    counts[id] = Math.random() < 0.75
      ? 0
      : (Math.random() < 0.6 ? 1 : Math.floor(Math.random() * 3) + 1);
  }

  function render() {
    let total = 0;
    document.querySelectorAll('.mm-count[data-mmid]').forEach(el => {
      const c = counts[el.dataset.mmid] || 0;
      if (c > 0) {
        el.textContent = c;
        el.style.display = 'inline-block';
      } else {
        el.style.display = 'none';
      }
    });
    document.querySelectorAll('.mm-popup-count[data-mmid]').forEach(el => {
      el.textContent = counts[el.dataset.mmid] || 0;
    });
    for (const id of ids) total += counts[id];
    const totalEl = document.getElementById('mm-live-total');
    if (totalEl) totalEl.textContent = total;
  }

  function tick() {
    // Biased random walk: mostly stable, occasional arrivals/departures
    for (const id of ids) {
      const r = Math.random();
      if (r < 0.82) continue;                              // 82% unchanged
      if (r < 0.92) counts[id] = Math.max(0, counts[id] - 1);   // 10% someone leaves
      else if (r < 0.99) counts[id] = Math.min(6, counts[id] + 1);   //  7% someone arrives
      else counts[id] = Math.min(6, counts[id] + 2);                 //  1% group of 2 arrives
    }
    render();
  }

  render();
  setInterval(tick, 5000);
})();
