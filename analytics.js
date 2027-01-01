// Privacy-oriented analytics for YORIMICHI ARCADE only.
(() => {
  if (location.hostname !== 'takumi-pon.github.io' ||
      !location.pathname.startsWith('/yorimichi-arcade/') ||
      navigator.doNotTrack === '1' || navigator.globalPrivacyControl === true) return;
  const qa = new URLSearchParams(location.search).get('qa') === '1';
  const game = location.pathname.match(/\/games\/(\d+)\/play\.html$/);
  const configured = document.createElement('script');
  configured.src = 'https://cloud.umami.is/script.js';
  configured.async = true;
  configured.referrerPolicy = 'strict-origin';
  Object.assign(configured.dataset, {
    websiteId: 'a9d1a026-a2e3-43be-8796-758b859a1609',
    domains: 'takumi-pon.github.io',
    excludeSearch: 'true', excludeHash: 'true', doNotTrack: 'true',
    tag: qa ? 'qa' : 'public', beforeSend: 'arcadeBeforeSend'
  });
  window.arcadeBeforeSend = (_type, payload) => {
    if (payload.referrer) {
      try { payload.referrer = new URL(payload.referrer).origin; }
      catch { payload.referrer = ''; }
    }
    return payload;
  };
  // A visit to play.html counts opening the game; first trusted canvas tap
  // counts interaction, at most once per page load. No taps are blocked.
  if (game) {
    let played = false, sent = false;
    const flush = () => {
      if (!played || sent || typeof window.umami?.track !== 'function') return;
      sent = true;
      try { Promise.resolve(window.umami.track('game_interaction', {game: game[1]})).catch(() => {}); } catch {}
    };
    document.addEventListener('pointerdown', event => {
      if (played || !event.isTrusted ||
          !event.composedPath().some(el => el?.tagName === 'CANVAS')) return;
      played = true;
      flush();
    }, {capture: true, passive: true});
    configured.addEventListener('load', flush, {once: true});
  }
  document.head.appendChild(configured);
})();
