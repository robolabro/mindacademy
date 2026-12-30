(function () {
  var menuBtn = document.querySelector('.menu-btn'), menu = document.getElementById('meniu');
  menuBtn.addEventListener('click', function () {
    menuBtn.setAttribute('aria-expanded', String(menu.classList.toggle('open')));
  });

  var drop = document.querySelector('.drop');
  document.addEventListener('click', function (e) { if (!drop.contains(e.target)) drop.open = false; });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') drop.open = false; });

  // Intervalele demo depind de locație: textul opțiunii se termină cu numele ei.
  var place = document.getElementById('id_location'), slot = document.getElementById('id_slot');
  if (place && slot) {
    var all = Array.prototype.slice.call(slot.options);
    var sync = function () {
      var city = place.value ? place.options[place.selectedIndex].text.split(',')[0] : null;
      var keep = slot.value;
      slot.replaceChildren.apply(slot, all.filter(function (o) {
        return !o.value || (city && o.text.split(', ').pop() === city);
      }));
      slot.value = keep;
      if (slot.selectedIndex < 0) slot.selectedIndex = 0;
    };
    place.addEventListener('change', sync);
    sync();
  }

  // Google Tag Manager și Meta Pixel pornesc doar după acord.
  var body = document.body, bar = document.getElementById('cookies');
  if (!bar) return;
  var store = {
    get: function () { try { return localStorage.getItem('robolab-cookies'); } catch (e) { return null; } },
    set: function (v) { try { localStorage.setItem('robolab-cookies', v); } catch (e) {} }
  };
  function load(src) {
    var s = document.createElement('script'); s.async = true; s.src = src; document.head.appendChild(s);
  }
  function track() {
    window.dataLayer = window.dataLayer || [];
    if (body.dataset.lead) window.dataLayer.push({ event: 'robolab_lead', lead_kind: body.dataset.lead });
    window.dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    load('https://www.googletagmanager.com/gtm.js?id=' + body.dataset.gtm);
    var n = window.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
    window._fbq = n; n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
    load('https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', body.dataset.pixel);
    window.fbq('track', 'PageView');
    if (body.dataset.lead) window.fbq('track', 'Lead', { content_category: body.dataset.lead });
  }
  if (store.get() === 'yes') track();
  else if (store.get() !== 'no') bar.hidden = false;
  bar.addEventListener('click', function (e) {
    var choice = e.target.dataset.consent;
    if (!choice) return;
    var before = store.get();
    store.set(choice);
    bar.hidden = true;
    if (choice === 'yes' && before !== 'yes') track();
    if (choice === 'no' && before === 'yes') location.reload();
  });
  document.getElementById('cookie-reset').addEventListener('click', function () { bar.hidden = false; });
})();
