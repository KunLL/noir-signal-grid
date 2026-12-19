// The launcher supplies the CSS as a JSON string, never as executable source.
(css => {
  const root = document.documentElement;
  if (!root || location.protocol !== 'app:') return false;
  const key = '__codexThemesRuntime';
  const id = 'codexthemes-runtime-style';
  const previous = globalThis[key];
  const existing = document.getElementById(id);
  if (existing?.textContent === css && root.dataset.codexthemesTheme === 'noir-signal-grid'
      && previous?.homeAnimation) return true;
  previous?.homeAnimation?.dispose();
  previous?.observer?.disconnect();
  if (previous?.frame) cancelAnimationFrame(previous.frame);
  const style = existing || document.createElement('style');
  style.id = id;
  style.dataset.codexthemesOwned = 'true';
  style.textContent = css;
  if (!existing) (document.head || root).appendChild(style);
  root.dataset.codexthemesTheme = 'noir-signal-grid';
  root.dataset.codexthemesBackgroundScope = 'workspace';

  const createAnimation = (root) => {
    const iconSelector = 'main[data-app-shell-main-surface]:has([data-composer-placement="home"]) [data-testid="home-icon"]';
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    let icon = null;
    let attempted = false;
    let playback = null;

    function findNativePlayback(element) {
      const svg = element.querySelector(':scope > div svg');
      if (!svg) return null;
      let node = svg;
      let fiber = null;
      // Lottie renders the SVG itself. React owns its nearest host wrapper.
      while (node && node !== element && !fiber) {
        const key = Object.keys(node).find(key => key.startsWith('__reactFiber$'));
        if (key) fiber = node[key];
        node = node.parentElement;
      }
      let candidate = null;
      let isHoverClip = false;
      for (let depth = 0; fiber && depth < 12; ++depth, fiber = fiber.return) {
        const props = fiber.memoizedProps;
        if (props?.animationData && props.autoplay) {
          for (let hook = fiber.memoizedState; hook; hook = hook.next) {
            const player = hook.memoizedState?.current;
            if (player?.isLoaded && typeof player.play === 'function' &&
                typeof player.pause === 'function' && typeof player.loop === 'boolean') {
              candidate = player;
              break;
            }
          }
        }
        if (props?.animation === 'hello' || props?.animation === 'loader') isHoverClip = true;
      }
      return candidate && isHoverClip ? { player: candidate, svg } : null;
    }

    function release() {
      if (!playback) return;
      const { player, svg, previousLoop, suspended } = playback;
      player.loop = previousLoop;
      if (suspended && svg.isConnected) player.play();
      playback = null;
    }

    function sync() {
      const next = document.querySelector(iconSelector);
      if (next !== icon) {
        release();
        icon = next;
        attempted = false;
      }
      if (!icon) return;
      if (playback && !icon.contains(playback.svg)) release();

      const reduce = motion.matches || root.dataset.reducedMotion === 'true';
      if (reduce) {
        if (playback && !playback.suspended && !playback.player.isPaused) {
          playback.player.pause();
          playback.suspended = true;
        }
        return;
      }
      if (playback) {
        if (playback.suspended) {
          playback.player.play();
          playback.suspended = false;
        }
        return;
      }
      const native = findNativePlayback(icon);
      if (native) {
        const previousLoop = native.player.loop;
        native.player.loop = true;
        playback = { ...native, previousLoop, suspended: false };
        return;
      }
      if (attempted || icon.querySelector(':scope > div')) return;
      attempted = true;
      icon.dispatchEvent(new PointerEvent('pointerover', {
        bubbles: true, pointerType: 'mouse', relatedTarget: document.body
      }));
    }

    // Renderer mutations can arrive while frame callbacks are paused in a background window.
    const homeMount = '[data-testid="home-icon"],[data-composer-placement="home"]';
    const domObserver = new MutationObserver(records => {
      if ((icon && !icon.isConnected) || records.some(record =>
        (icon && icon.contains(record.target)) ||
        Array.from(record.addedNodes).some(node =>
          node instanceof Element && (node.matches(homeMount) || node.querySelector(homeMount))
        )
      )) sync();
    });
    domObserver.observe(root, { childList: true, subtree: true });
    const preferenceObserver = new MutationObserver(sync);
    preferenceObserver.observe(root, { attributes: true, attributeFilter: ['data-reduced-motion'] });
    motion.addEventListener('change', sync);
    return {
      sync,
      dispose() {
        domObserver.disconnect();
        preferenceObserver.disconnect();
        motion.removeEventListener('change', sync);
        release();
      }
    };
  };
  const runtime = globalThis[key] = {homeAnimation: null};
  // A change in the native animation player should not disable the theme.
  try {
    runtime.homeAnimation = createAnimation(root);
    runtime.homeAnimation.sync();
  } catch {
    runtime.homeAnimation?.dispose();
    runtime.homeAnimation = null;
  }
  return !!style.sheet?.cssRules.length;
})
