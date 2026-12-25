/* Theme toggle + wide-table scroll wrappers.
   Load with defer, after the markup:
     <script src="theme.js" defer></script>
   and put one button in the topbar's right cell:
     <button class="themebtn" type="button" data-theme-toggle
             aria-label="Toggle dark mode"><span class="moon" aria-hidden="true"></span><span class="sun" aria-hidden="true"></span></button>
   Views: light · dark · following the device (default, nothing stored).
   Clicking cycles light <-> dark and stores the choice; shift-click clears it
   and hands control back to the OS setting. */
(function () {
  var root = document.documentElement;
  var KEY = 'theme';

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function write(v) {
    try { v ? localStorage.setItem(KEY, v) : localStorage.removeItem(KEY); } catch (e) {}
  }
  function isDark() {
    var forced = root.getAttribute('data-theme');
    if (forced === 'dark') return true;
    if (forced === 'light') return false;
    /* dark-first stylesheet (styles.fileos.css): <html data-theme-default="dark">
       makes dark the resting state whatever the OS says. */
    if (root.getAttribute('data-theme-default') === 'dark') return true;
    return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  }

  /* the address bar / status bar colour has to follow too, or a dark page
     keeps a light chrome. Two tags are emitted in <head> with media queries;
     when the reader forces a theme we rewrite both. */
  function recolor() {
    var dark = isDark();
    var forced = root.getAttribute('data-theme');
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    if (!metas.length) {
      var m = document.createElement('meta');
      m.name = 'theme-color';
      document.head.appendChild(m);
      metas = [m];
    }
    /* Follow whichever sheet is loaded: read its --paper token instead of
       hard-coding one theme's colours (paper / editorial / fileos differ). */
    var css = getComputedStyle(root);
    var paper = (css.getPropertyValue('--paper') || '').trim() || (dark ? '#111b22' : '#ebf0ed');
    var darkPaper = '#111b22';
    for (var i = 0; i < metas.length; i++) {
      if (forced) {
        metas[i].setAttribute('content', paper);
        metas[i].removeAttribute('media');
      } else {
        metas[i].setAttribute('content', i === 0 ? '#ebf0ed' : darkPaper);
        metas[i].setAttribute('media', i === 0 ? '(prefers-color-scheme: light)' : '(prefers-color-scheme: dark)');
      }
    }
  }

  function label(btn) {
    var dark = isDark();
    var forced = root.getAttribute('data-theme');
    btn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    btn.setAttribute('title', forced ? '' : 'Following the device setting');
    btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
  }

  function sync() {
    var btn = document.querySelector('[data-theme-toggle]');
    if (btn) label(btn);
    recolor();
  }

  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest && ev.target.closest('[data-theme-toggle]');
    if (!btn) return;
    if (ev.shiftKey) {
      write(null);
      root.removeAttribute('data-theme');
    } else {
      var next = isDark() ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      write(next);
    }
    sync();
  });

  if (window.matchMedia) {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    var onChange = function () { if (!root.getAttribute('data-theme')) sync(); };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }

  /* Wide data tables scroll inside their own box; shrinking the type to fit a
     phone is what makes a teardown table unreadable. Two-column tables are
     already narrow enough and are left alone. */
  function wrapTables() {
    var tables = document.querySelectorAll('main table');
    for (var i = 0; i < tables.length; i++) {
      var t = tables[i];
      if (t.parentNode.classList && t.parentNode.classList.contains('tablewrap')) continue;
      var cols = t.querySelectorAll('thead th').length || (t.querySelector('tr') || {children: []}).children.length;
      if (cols <= 2) continue;
      var box = document.createElement('div');
      box.className = 'tablewrap';
      t.parentNode.insertBefore(box, t);
      box.appendChild(t);
    }
  }

  function init() { wrapTables(); sync(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
