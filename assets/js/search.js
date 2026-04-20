// Search box over the boulder/line/sector index. Injected top-left.
(function () {
  const searchData = (window.MMConfig && window.MMConfig.searchEntries) || [];

  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'mm-search-input';
  input.placeholder = 'Cerca un blocco, una linea, o un settore';
  document.body.appendChild(input);

  const results = document.createElement('div');
  results.className = 'mm-search-results';
  results.hidden = true;
  document.body.appendChild(results);

  input.addEventListener('input', () => {
    const query = input.value.toLowerCase();
    results.innerHTML = '';
    if (!query) {
      results.hidden = true;
      return;
    }

    const matches = searchData.filter(item =>
      item.line.toLowerCase().includes(query) ||
      item.boulder.toLowerCase().includes(query) ||
      item.sector.toLowerCase().includes(query)
    );

    matches.forEach(item => {
      const div = document.createElement('div');
      div.className = 'mm-search-result';
      div.innerHTML = `<strong>${item.boulder} - ${item.line}</strong> (${item.sector})`;
      div.addEventListener('click', () => window.open(item.link, '_blank'));
      results.appendChild(div);
    });

    results.hidden = matches.length === 0;
  });

  input.addEventListener('blur', () => {
    setTimeout(() => { results.hidden = true; }, 150);
  });

  input.addEventListener('focus', () => {
    if (input.value) results.hidden = false;
  });
})();
