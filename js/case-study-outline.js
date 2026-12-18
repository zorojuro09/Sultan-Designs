// Track reading position without changing the URL or interrupting scrolling.
document.querySelectorAll('.case-toc').forEach((outline) => {
  const nav = outline.querySelector('nav');
  const content = outline.closest('.case-body')?.querySelector('.case-content');
  const progress = outline.querySelector('[data-reading-progress]');
  if (!nav || !content) return;

  const items = [...nav.querySelectorAll('a[href^="#"]')].map((link) => ({
    link,
    section: document.getElementById(link.hash.slice(1)),
  })).filter((item) => item.section);
  if (!items.length) return;

  const desktopMotion = matchMedia('(min-width: 48.01rem) and (hover: hover) and (pointer: fine)');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let current = null;
  let scheduled = false;

  function update() {
    scheduled = false;
    const readingLine = Math.min(180, Math.max(100, innerHeight * 0.22));
    let active = items[0];
    for (const item of items) {
      if (item.section.getBoundingClientRect().top <= readingLine) active = item;
    }
    if (current !== active.link) {
      items.forEach(({link}) => {
        if (link === active.link) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
      current = active.link;
      if (innerWidth <= 768) {
        const left = current.offsetLeft - nav.offsetLeft - (nav.clientWidth - current.offsetWidth) / 2;
        nav.scrollTo({left, behavior: reducedMotion.matches ? 'auto' : 'smooth'});
      }
    }
    if (progress) {
      const bounds = content.getBoundingClientRect();
      const distance = Math.max(1, bounds.height - innerHeight + readingLine);
      const ratio = Math.max(0, Math.min(1, (readingLine - bounds.top) / distance));
      progress.style.setProperty('--reading-progress', ratio);
      progress.setAttribute('aria-valuenow', String(Math.round(ratio * 100)));
    }
  }

  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(update);
  }

  function spread(index) {
    if (!desktopMotion.matches) return;
    items.forEach(({link}, i) => {
      const distance = i - index;
      const shift = distance === 0 ? 0 : Math.sign(distance) * Math.max(3, 12 - Math.abs(distance) * 2);
      link.style.setProperty('--toc-shift', `${shift}px`);
    });
  }

  function reset() {
    items.forEach(({link}) => link.style.removeProperty('--toc-shift'));
  }

  items.forEach(({link}, index) => {
    link.addEventListener('pointerenter', () => spread(index));
    link.addEventListener('focus', () => spread(index));
  });
  nav.addEventListener('pointerleave', () => {
    const focused = items.findIndex(({link}) => link === document.activeElement);
    if (focused >= 0) spread(focused);
    else reset();
  });
  nav.addEventListener('focusout', (event) => {
    if (!nav.contains(event.relatedTarget)) reset();
  });
  desktopMotion.addEventListener('change', reset);
  addEventListener('scroll', schedule, {passive: true});
  addEventListener('resize', schedule, {passive: true});
  addEventListener('hashchange', schedule);
  new ResizeObserver(schedule).observe(content);
  outline.classList.add('is-tracking');
  update();
});
