// 作为整个表达式在已获准查看的目标页面中运行。仅取当前文档，不碰消息文本和链接。
(() => {
  const scope = [
    'button', '[role="button"]', '[role="tab"]', '[role="menuitem"]',
    '[role="option"]', '[role="slider"]', '[role="treeitem"]',
    '[data-app-action-sidebar-thread-row]', '[data-sidebar-primary-navigation]',
    '[data-control-group]', '[data-slot^="thread-summary-panel-"]',
    '[data-composer-overlay-floating-ui]', '[data-app-shell-header-toolbar]',
    '[role="dialog"]', 'dialog[open]', '[data-radix-menu-content]',
  ].join(',');
  const excluded = [
    '.monaco-editor', '.xterm', '[data-avatar]', '[data-codex-terminal]',
    '[contenteditable="true"]', '[data-no-theme-icons]', '[hidden]', 'svg svg',
  ].join(',');
  const markers = [
    'data-app-action-sidebar-thread-row', 'data-control-group',
    'data-sidebar-primary-navigation', 'data-composer-placement',
    'data-composer-overlay-floating-ui', 'data-app-shell-header-toolbar',
    'data-radix-menu-content', 'data-thread-find-target', 'data-slot',
  ];
  const states = ['aria-current', 'aria-expanded', 'aria-selected', 'aria-pressed',
    'aria-checked', 'aria-disabled', 'aria-busy'];
  const rectOf = el => {
    const { x, y, width, height } = el.getBoundingClientRect();
    return [x, y, width, height].map(n => Math.round(n * 10) / 10);
  };
  const painted = el => {
    const s = getComputedStyle(el);
    return {
      node: el.localName, box: rectOf(el), color: s.color,
      background: s.backgroundColor, gradient: s.backgroundImage.includes('gradient('),
      masked: s.maskImage !== 'none', clipped: s.clipPath !== 'none',
      radius: s.borderRadius, corners: s.cornerShape || null,
      overflow: s.overflow, opacity: s.opacity,
    };
  };
  const report = {
    viewport: [innerWidth, innerHeight, devicePixelRatio],
    reduced: matchMedia('(prefers-reduced-motion: reduce)').matches,
    forced: matchMedia('(forced-colors: active)').matches,
    themeMarkerPresent: document.documentElement.hasAttribute('data-codexthemes-theme'),
    icons: [], truncated: false,
  };
  for (const svg of document.querySelectorAll('svg')) {
    const control = svg.closest(scope);
    if (!control || svg.closest(excluded)) continue;
    const box = svg.getBoundingClientRect();
    if (!box.width || !box.height || Math.max(box.width, box.height) > 64 ||
        box.bottom <= 0 || box.top >= innerHeight || box.right <= 0 || box.left >= innerWidth) continue;
    if (svg.checkVisibility && !svg.checkVisibility({opacityProperty: true, visibilityProperty: true})) continue;
    if (report.icons.length === 250) {
      report.truncated = true;
      break;
    }
    const center = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
    const paths = Array.from(svg.querySelectorAll('path'));
    const layers = [];
    for (let p = control; p && p !== document.body && layers.length < 3; p = p.parentElement) {
      layers.push(painted(p));
    }
    const surface = getComputedStyle(svg);
    const key = surface.getPropertyValue('--ns-signal-id').trim();
    const viewBox = svg.viewBox?.baseVal;
    report.icons.push({
      markers: markers.filter(name => svg.closest('[' + name + ']')),
      states: states.filter(name => ['true', 'page', 'mixed'].includes(control.getAttribute(name))),
      disabled: control.matches(':disabled,[aria-disabled="true"]'),
      controlAtCenter: center != null && control.contains(center),
      layers, svg: painted(svg),
      viewBox: viewBox && [viewBox.x, viewBox.y, viewBox.width, viewBox.height],
      children: Array.from(svg.children).slice(0, 12).map(child => ({
        tag: child.localName, opacity: getComputedStyle(child).opacity,
      })),
      pathCount: paths.length,
      paths: paths.slice(0, 6).map(path => {
        const d = path.getAttribute('d') || '';
        const s = getComputedStyle(path);
        const paint = v => v.startsWith('url(') ? 'paint-server' : v;
        const vector = /^[Mm][0-9eE \t,.\n+\-mMlLhHvVcCsSqQtTaAzZ]+$/.test(d);
        return {
          prefix: vector ? d.slice(0, 24) : null, length: d.length,
          fill: paint(s.fill), stroke: paint(s.stroke), opacity: s.opacity,
        };
      }),
      themed: /^[a-zA-Z][a-zA-Z0-9_-]{0,42}$/.test(key) ? key : null,
    });
  }
  return report;
})()
