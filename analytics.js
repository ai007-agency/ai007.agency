/* AI007: GA4 loads only after analytics consent. Never send contact/form contents. */
(function () {
  'use strict';
  if (window.ai007Analytics) return;
  const ID = 'G-SQJ1JT748M', KEY = 'ai007.analytics.consent.v1';
  let consent = '', loaded = false;
  try { consent = localStorage.getItem(KEY) || ''; } catch (_) {}
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  const gtag = window.gtag;
  gtag('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
  function cleanURL(value) {
    try { const u = new URL(value); return u.origin + u.pathname; } catch (_) { return ''; }
  }
  function start() {
    gtag('consent', 'update', { analytics_storage: 'granted' });
    if (loaded) return;
    loaded = true;
    gtag('js', new Date());
    gtag('config', ID, { page_location: cleanURL(location.href), page_referrer: cleanURL(document.referrer), allow_google_signals: false, allow_ad_personalization_signals: false });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(script);
  }
  function event(name, params) {
    if (consent !== 'granted') return;
    if (name === 'generate_lead') gtag('event', name, { send_to: ID, form_name: 'contact' });
    if (name === 'contact_click' && ['telegram', 'email', 'phone'].includes(params && params.method))
      gtag('event', name, { send_to: ID, contact_method: params.method });
  }
  window.ai007Analytics = { event: event };
  if (consent === 'granted') start();
  const lang = document.documentElement.lang.split('-')[0];
  const copy = {
    ru: ['Аналитика помогает улучшать сайт. Разрешить Google Analytics?', 'Разрешить', 'Не сейчас', 'Настройки аналитики'],
    en: ['Analytics helps us improve this site. Allow Google Analytics?', 'Allow', 'Not now', 'Analytics settings'],
    fr: ['Les statistiques nous aident à améliorer ce site. Autoriser Google Analytics ?', 'Autoriser', 'Pas maintenant', 'Paramètres des statistiques'],
    es: ['Las estadísticas nos ayudan a mejorar el sitio. ¿Permitir Google Analytics?', 'Permitir', 'Ahora no', 'Ajustes de estadísticas'],
    zh: ['统计数据帮助我们改进网站。允许 Google Analytics 吗？', '允许', '暂不允许', '统计设置']
  }[lang] || ['Allow Google Analytics?', 'Allow', 'Not now', 'Analytics settings'];
  function ui() {
    const style = document.createElement('style');
    style.textContent = '#ai007-consent{position:fixed;bottom:16px;right:16px;z-index:2147483646;max-width:380px;width:calc(100% - 32px);padding:16px;border:1px solid #e3dde7;border-radius:16px;background:#fff;color:#292724;box-shadow:0 6px 28px #27202b18;font:14px/1.5 system-ui}#ai007-consent p{margin:0 0 12px}#ai007-consent div{display:flex;gap:8px;flex-wrap:wrap}#ai007-consent button{cursor:pointer;min-height:44px;padding:8px 16px;border:1px solid #d6cce3;border-radius:10px;background:#fff;color:#594074;font:inherit}#ai007-consent button:first-child{background:#7353b5;color:#fff;border-color:#7353b5}#ai007-analytics-settings{display:block;margin:10px auto 20px;border:0;background:transparent;color:#756e80;text-decoration:underline;font:12px system-ui;cursor:pointer;min-height:44px}';
    document.head.appendChild(style);
    function show() {
      if (document.getElementById('ai007-consent')) return;
      const box = document.createElement('section'); box.id = 'ai007-consent'; box.setAttribute('aria-label', copy[3]);
      const p = document.createElement('p'); p.textContent = copy[0]; box.appendChild(p);
      const row = document.createElement('div'); box.appendChild(row);
      ['granted', 'denied'].forEach(function (value, i) {
        const button = document.createElement('button'); button.type = 'button'; button.textContent = copy[i + 1];
        button.onclick = function () {
          consent = value; try { localStorage.setItem(KEY, value); } catch (_) {}
          if (value === 'granted') { window['ga-disable-' + ID] = false; start(); }
          else { gtag('consent', 'update', { analytics_storage: 'denied' }); window['ga-disable-' + ID] = true; }
          if (value === 'granted') window['ga-disable-' + ID] = false;
          box.remove();
        };
        row.appendChild(button);
      });
      document.body.appendChild(box);
    }
    const settings = document.createElement('button'); settings.id = 'ai007-analytics-settings'; settings.type = 'button'; settings.textContent = copy[3]; settings.onclick = show; document.body.appendChild(settings);
    if (!consent) show();
    document.addEventListener('click', function (e) {
      const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
      const href = a.getAttribute('href') || '';
      const method = href.startsWith('tel:') ? 'phone' : href.startsWith('mailto:') ? 'email' : /^https:\/\/t\.me\/ai007_agent(?:[/?#]|$)/.test(href) ? 'telegram' : '';
      if (method) event('contact_click', { method: method });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ui, { once: true }); else ui();
})();
