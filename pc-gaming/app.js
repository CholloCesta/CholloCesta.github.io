(() => {
  'use strict';
  const TAG = 'chollocesta-21';
  const labels = {pcs:'PCs completos',gpus:'Tarjetas gráficas',monitors:'Monitores',peripherals:'Periféricos',chairs:'Sillas',games:'Videojuegos PC'};
  const descriptions = {pcs:'Configuraciones de referencia para oficina, creación y juego; no son fichas de equipos concretos.',gpus:'30 modelos y variantes. VRAM y gama orientan, pero no sustituyen benchmarks del juego y modelo exactos.',monitors:'Productividad, alta resolución, gaming rápido y eSports; confirma la variante y frecuencia anunciada.',peripherals:'Teclados, ratones, audio, micrófonos, cámaras y ergonomía para trabajar o jugar.',chairs:'Opciones gaming y ergonómicas; comprueba medidas, ajustes, garantía y política de devolución.',games:'Género y orientación de GPU. Los requisitos oficiales dependen de cada versión y pueden cambiar con parches.'};
  const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const amazonSearch = item => `https://www.amazon.es/s?k=${encodeURIComponent(item.search || item.name)}&tag=${TAG}`;
  const itemSearch = item => ({...item,search: item.search || item.name});
  const sections = ['pcs','gpus','monitors','peripherals','chairs','games'];
  const catalogRoot = document.getElementById('catalog-sections');
  let query = '';
  let filter = 'all';
  let pageSize = 9;
  const counts = Object.fromEntries(sections.map(s => [s, CATALOG.filter(x => x.section === s).length]));
  const makeCard = (raw) => {
    const item = itemSearch(raw);
    const special = item.section === 'gpus'
      ? `<p class="card-detail"><b>VRAM:</b> ${escapeHtml(item.vram)} · <b>Ideal:</b> ${escapeHtml(item.ideal)}</p><p class="card-detail"><b>Juegos de referencia:</b> ${escapeHtml(item.games)}</p><p class="card-detail"><b>Pros:</b> ${escapeHtml(item.pros)} · <b>Contras:</b> ${escapeHtml(item.cons)}</p>`
      : item.section === 'games'
        ? `<p class="card-detail"><b>Género:</b> ${escapeHtml(item.genre)}</p><p class="card-detail"><b>GPU mínima:</b> ${escapeHtml(item.min)}</p><p class="card-detail"><b>GPU ideal orientativa:</b> ${escapeHtml(item.ideal)}</p><p class="card-detail">${escapeHtml(item.note)}</p>`
        : item.section === 'pcs'
          ? `<p class="card-detail"><b>Base:</b> ${escapeHtml(item.profile)} · <b>Gráfica:</b> ${escapeHtml(item.gpu)}</p><p class="card-detail"><b>Resolución/uso:</b> ${escapeHtml(item.ideal)}</p><p class="card-detail">${escapeHtml(item.note)}</p>`
          : `<p class="card-detail">${escapeHtml(item.name.split(' · ').slice(1).join(' · ') || item.note || '')}</p>`;
    const gameLink = item.section === 'games' ? `<a class="compat-link" href="#gpus" aria-label="Explorar gráficas para ${escapeHtml(item.name)}">Explorar gráficas</a>` : '';
    return `<article class="product-card"><div class="card-top"><h3>${escapeHtml(item.name)}</h3><span class="tag">${escapeHtml(labels[item.section])}</span></div>${special}<div class="card-actions"><a class="buy-link" href="${escapeHtml(amazonSearch(item))}" target="_blank" rel="nofollow sponsored noopener">${item.section === 'games' ? 'Buscar juego en Amazon ↗' : 'Ver precio en Amazon ↗'}</a>${gameLink}</div></article>`;
  };
  function renderCatalog() {
    const visibleSections = sections.filter(s => filter === 'all' || filter === s);
    catalogRoot.innerHTML = visibleSections.map(section => {
      const allItems = CATALOG.filter(item => item.section === section);
      const matched = allItems.filter(item => !query || `${item.name} ${item.profile || ''} ${item.gpu || ''} ${item.ideal || ''} ${item.genre || ''} ${item.family || ''} ${item.vram || ''}`.toLowerCase().includes(query));
      const show = matched.slice(0, pageSize);
      const more = matched.length > show.length;
      const empty = matched.length === 0 ? '<div class="empty-state">No hay resultados en esta categoría. Prueba otra búsqueda.</div>' : `<div class="card-grid">${show.map(makeCard).join('')}</div>`;
      const btn = more ? `<button class="button secondary load-more" data-section="${section}" type="button">Ver más (${matched.length-show.length})</button>` : '';
      return `<section class="catalog-section" id="${section}"><div class="category-head"><div><h2>${escapeHtml(labels[section])}</h2><p>${escapeHtml(descriptions[section])}</p></div><span class="count-pill">${matched.length} fichas</span></div>${empty}${btn}</section>`;
    }).join('');
    catalogRoot.querySelectorAll('.load-more').forEach(button => button.addEventListener('click', () => { pageSize += 9; renderCatalog(); }));
  }
  const search = document.getElementById('catalog-search');
  const category = document.getElementById('catalog-filter');
  search.addEventListener('input', () => { query = search.value.trim().toLowerCase(); pageSize = 9; renderCatalog(); });
  category.addEventListener('change', () => { filter = category.value; pageSize = 9; renderCatalog(); });
  renderCatalog();
  const gameSelect = document.getElementById('recommend-game');
  const gameItems = CATALOG.filter(x => x.section === 'games');
  gameItems.forEach(item => { const option = document.createElement('option'); option.value = item.id; option.textContent = item.name; gameSelect.append(option); });
  const usageOption = document.createElement('option'); usageOption.value = 'office'; usageOption.textContent = 'Ofimática / edición'; gameSelect.append(usageOption);
  function tierName(item) { return `${item.name} (${item.vram})`; }
  function gpuPriority(item, resolution, game) {
    const n = item.name.toLowerCase();
    let score = 0;
    if (/5090|pro 6000|pro 5000/.test(n)) score = 100;
    else if (/5080|7900 xtx|9070 xt|pro b60/.test(n)) score = 85;
    else if (/5070 ti|7900 xt|9070|7900 gre|5070|7800 xt/.test(n)) score = 70;
    else if (/5060 ti 16|9060 xt 16|7700 xt|b580|7900 gre/.test(n)) score = 55;
    else if (/5060 ti 8|5060|7600 xt|b570|a4000/.test(n)) score = 40;
    else if (/5050|7600|a2000/.test(n)) score = 30;
    else score = 20;
    if (resolution === '4K') score += (/5090|5080|7900 xtx|9070 xt|5070 ti/.test(n) ? 20 : -12);
    if (resolution === '1440p') score += (/9070|9070 xt|5070|5070 ti|7800 xt|7900/.test(n) ? 10 : 0);
    if (resolution === '1080p') score += (/5060|5060 ti|9060|b580|7600/.test(n) ? 8 : -4);
    if (game && /cyberpunk|alan wake|gta vi|crimson desert|black myth|control|requiem/i.test(game.name)) score += (/5090|5080|5070 ti|9070/.test(n) ? 8 : -5);
    if (resolution === 'office') return /a2000|a4000|pro b50/.test(n) ? 100 : /pro b60|pro 5000|pro 6000/.test(n) ? 80 : 30;
    const target = resolution === '4K' ? 100 : resolution === '1440p' ? 80 : 53;
    return 120 - Math.abs(target - score);
  }
  document.getElementById('recommend-form').addEventListener('submit', event => {
    event.preventDefault();
    const selected = gameSelect.value;
    const resolution = selected === 'office' ? 'office' : document.getElementById('recommend-resolution').value;
    const game = gameItems.find(g => g.id === selected);
    const gpuMatches = CATALOG.filter(x => x.section === 'gpus').sort((a,b) => gpuPriority(b,resolution,game)-gpuPriority(a,resolution,game)).slice(0,3);
    const pcMatches = CATALOG.filter(x => x.section === 'pcs').filter(x => resolution === 'office' ? /oficina|estudio|edición|workstation/i.test(x.name) : x.name.toLowerCase().includes(resolution === '4K' ? '4k' : resolution === '1440p' ? '1440p' : '1080p')).slice(0,2);
    const reason = resolution === 'office' ? 'Prioriza compatibilidad con tu software, RAM y almacenamiento; una GPU dedicada no siempre hace falta.' : `Candidata orientativa para ${resolution}${game ? ` con ${game.name}` : ''}; no acredita compatibilidad ni FPS. Contrasta requisitos y pruebas antes de decidir.`;
    const cards = [...gpuMatches.map(x => ({title:tierName(x), body:`${x.ideal}. ${reason}`, url:'#gpus', cta:'Ver categoría'})), ...pcMatches.map(x => ({title:x.name, body:`${x.profile} · ${x.gpu}. Es una configuración conceptual, no un producto concreto.`,url:'#pcs',cta:'Ver categoría'}))].slice(0,5);
    document.getElementById('recommend-results').innerHTML = cards.map(c => `<article class="recommend-card"><h3>${escapeHtml(c.title)}</h3><p>${escapeHtml(c.body)}</p><a href="${c.url}">${escapeHtml(c.cta)} ↓</a></article>`).join('') || '<p class="fineprint">No hay una configuración específica; elige otra combinación.</p>';
  });
  document.getElementById('catalog-count').textContent = `Fichas en el catálogo: ${CATALOG.length} (6 categorías)`;
  document.getElementById('year').textContent = new Date().getFullYear();
  try {
    const key = `chollocesta-pc-gaming-pageviews:${location.pathname}`;
    const nextCount = Number(localStorage.getItem(key) || 0) + 1;
    localStorage.setItem(key, String(nextCount));
    document.getElementById('local-visits').textContent = `Cargas de página en este dispositivo: ${nextCount}`;
  } catch (e) {
    document.getElementById('local-visits').textContent = 'Contador local no disponible en este navegador';
  }
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.getElementById('main-nav');
  menuButton.addEventListener('click', () => { const open = menuButton.getAttribute('aria-expanded') !== 'true'; menuButton.setAttribute('aria-expanded', String(open)); nav.classList.toggle('open', open); });
  nav.querySelectorAll('a').forEach(link => link.addEventListener('click', () => { nav.classList.remove('open'); menuButton.setAttribute('aria-expanded','false'); }));
  document.addEventListener('click', e => { const link = e.target.closest('a[href^="#"]'); if (!link) return; const section = link.getAttribute('href').slice(1); if (sections.includes(section) && filter !== 'all' && filter !== section) { filter = 'all'; category.value = 'all'; renderCatalog(); } });
})();
