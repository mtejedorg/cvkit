/* OPTIONAL topic pager for the portfolio skill (references/phone.md); not the default. Load it after phone.js,
   only on a page the owner asked for, together with topics.css.
   Topic pager (phone only, <= 720px). One topic (a <section id> of <main>) is shown at a time and
   scrolls normally, whatever its length. Move between topics by swiping left/right, tapping a chip,
   or the "Next" card at the end of each topic. Each topic remembers its scroll position; long topics
   get a small sub-index from their h3s. Links like #roster open that topic; Back steps through topics.
   Without JS, or on wider screens, the page is the normal continuous page. */
(function () {
    'use strict';
    var mq = window.matchMedia('(max-width: 720px)');
    var main = document.querySelector('main');
    var toc = document.querySelector('ul.toc, [data-section-nav]');
    if (!main || !toc) return;
    var sections = [].slice.call(main.querySelectorAll(':scope > section[id]'));
    if (sections.length < 3) return;
    var links = [].slice.call(toc.querySelectorAll('a[href^="#"]'));
    var reduce = function () { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; };
    var titleOf = function (s) { var a = links.find(function (l) { return l.getAttribute('href') === '#' + s.id; }); return a ? a.textContent : (s.querySelector('h2') || {}).textContent || s.id; };

    // Sticky head: the chip row plus "3 / 10 · Roster" and a reading-progress line
    var head = document.createElement('div');
    head.className = 'topic-head';
    toc.parentNode.insertBefore(head, toc);
    head.appendChild(toc);
    var status = document.createElement('div');
    status.className = 'topic-status';
    status.innerHTML = '<span class="topic-count"></span><span class="topic-hint">swipe ‹ ›</span><i class="topic-progress"><b></b></i>';
    head.appendChild(status);
    var countEl = status.querySelector('.topic-count'), bar = status.querySelector('.topic-progress b');

    // "Next / Previous" card at the end of every topic, and a sub-index for long topics
    sections.forEach(function (s, i) {
        var nav = document.createElement('nav');
        nav.className = 'topic-next';
        nav.setAttribute('aria-label', 'Topics');
        var prev = sections[i - 1], next = sections[i + 1];
        nav.innerHTML =
            (prev ? '<a class="tn-prev" href="#' + prev.id + '"><small>Previous</small>‹ ' + titleOf(prev) + '</a>' : '<span></span>') +
            (next ? '<a class="tn-next" href="#' + next.id + '"><small>Next</small>' + titleOf(next) + ' ›</a>' : '<a class="tn-next" href="#' + sections[0].id + '"><small>Back to the start</small>' + titleOf(sections[0]) + ' ›</a>');
        s.appendChild(nav);
        var subs = [].slice.call(s.querySelectorAll('h3'));
        if (subs.length >= 1) {
            var sub = document.createElement('nav');
            sub.className = 'topic-sub';
            sub.setAttribute('aria-label', 'In this topic');
            subs.forEach(function (h, k) {
                if (!h.id) h.id = s.id + '-' + (k + 1);
                var a = document.createElement('a'); a.href = '#' + h.id; a.textContent = h.textContent; sub.appendChild(a);
            });
            var h2 = s.querySelector('h2');
            (h2 && h2.nextSibling) ? s.insertBefore(sub, h2.nextSibling) : s.prepend(sub);
        }
    });

    var on = false, idx = 0, memory = {};
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    var headBottom = function () { return head.getBoundingClientRect().height; };
    var topicTop = function () { return head.offsetTop; };

    function show(i, opts) {
        opts = opts || {};
        if (i < 0 || i >= sections.length) return;
        var from = idx;
        memory[sections[from].id] = window.scrollY;
        idx = i;
        sections.forEach(function (s, k) {
            var cur = k === i;
            s.classList.toggle('is-current', cur);
            if (cur) s.removeAttribute('hidden'); else s.setAttribute('hidden', 'until-found');
        });
        links.forEach(function (a) {
            var cur = a.getAttribute('href') === '#' + sections[i].id;
            a.classList.toggle('is-active', cur);
            if (cur) { a.setAttribute('aria-current', 'location'); toc.scrollTo({ left: Math.max(0, a.offsetLeft - toc.offsetLeft - 16), behavior: reduce() ? 'auto' : 'smooth' }); }
            else a.removeAttribute('aria-current');
        });
        countEl.textContent = (i + 1) + ' / ' + sections.length + ' · ' + titleOf(sections[i]);
        if (!reduce() && opts.dir) {
            var s = sections[i];
            s.classList.remove('slide-l', 'slide-r');
            void s.offsetWidth;
            s.classList.add(opts.dir > 0 ? 'slide-l' : 'slide-r');
        }
        if (opts.anchor) { var t = document.getElementById(opts.anchor); if (t) t.scrollIntoView({ block: 'start' }); }
        else if (opts.restore && memory[sections[i].id] != null) window.scrollTo(0, memory[sections[i].id]);
        else if (window.scrollY > topicTop()) window.scrollTo(0, topicTop());
        if (opts.push) history.pushState({ topic: sections[i].id }, '', '#' + sections[i].id);
        else if (!opts.keepUrl) history.replaceState({ topic: sections[i].id }, '', '#' + sections[i].id);
        progress();
    }
    var indexOf = function (id) {
        var el = document.getElementById(id); if (!el) return -1;
        var sec = el.closest('main > section[id]'); return sections.indexOf(sec);
    };

    function progress() {
        var s = sections[idx]; if (!s) return;
        var r = s.getBoundingClientRect();
        var total = Math.max(1, r.height - (window.innerHeight - headBottom()));
        var done = Math.min(1, Math.max(0, (headBottom() - r.top) / total));
        bar.style.width = (r.height <= window.innerHeight - headBottom() ? 100 : Math.round(done * 100)) + '%';
    }

    // Taps on chips, the next/previous cards and in-topic links
    document.addEventListener('click', function (e) {
        if (!on) return;
        var a = e.target.closest('a[href^="#"]'); if (!a) return;
        var id = a.getAttribute('href').slice(1), i = indexOf(id);
        if (i < 0) return;
        e.preventDefault();
        var isTopic = sections[i].id === id;
        show(i, { push: true, dir: i === idx ? 0 : (i > idx ? 1 : -1), anchor: isTopic ? null : id });
    });
    window.addEventListener('popstate', function () {
        if (!on) return;
        var i = indexOf(location.hash.slice(1)); show(i < 0 ? 0 : i, { restore: true });
    });
    // Find-in-page: a match in a hidden topic opens that topic (browsers with hidden="until-found")
    sections.forEach(function (s, i) { s.addEventListener('beforematch', function () { if (on) show(i, {}); }); });

    // Swipe: clearly horizontal, at least a third of the screen, not from the screen edges, and not
    // starting on something that scrolls sideways itself (tables, chip rows) or on a form control.
    var sx, sy, st, ok;
    var scrollsSideways = function (el) {
        for (; el && el !== document.body; el = el.parentElement) {
            var o = getComputedStyle(el).overflowX;
            if ((o === 'auto' || o === 'scroll') && el.scrollWidth > el.clientWidth + 2) return true;
        }
        return false;
    };
    main.addEventListener('touchstart', function (e) {
        if (!on || e.touches.length !== 1) { ok = false; return; }
        var t = e.touches[0]; sx = t.clientX; sy = t.clientY; st = Date.now();
        ok = sx > 24 && sx < window.innerWidth - 24 && !scrollsSideways(e.target) && !e.target.closest('input, textarea, select, button, .topic-head');
    }, { passive: true });
    main.addEventListener('touchend', function (e) {
        if (!on || !ok) return; ok = false;
        var t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy;
        if (Math.abs(dx) > window.innerWidth / 3 && Math.abs(dx) > 2 * Math.abs(dy) && Date.now() - st < 800) {
            show(idx + (dx < 0 ? 1 : -1), { push: true, dir: dx < 0 ? 1 : -1, restore: true });
        }
    }, { passive: true });

    var ticking = false;
    window.addEventListener('scroll', function () { if (on && !ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; progress(); }); } }, { passive: true });
    window.addEventListener('resize', function () { if (on) progress(); });

    function apply() {
        on = mq.matches;
        document.documentElement.classList.toggle('topics-on', on);
        if (on) {
            var i = indexOf(location.hash.slice(1));
            var anchor = i >= 0 && sections[i].id !== location.hash.slice(1) ? location.hash.slice(1) : null;
            if (i < 0) { show(0, { keepUrl: true }); window.scrollTo(0, 0); }
            else show(i, { anchor: anchor });
        } else {
            sections.forEach(function (s) { s.removeAttribute('hidden'); s.classList.remove('is-current', 'slide-l', 'slide-r'); });
        }
    }
    (mq.addEventListener ? mq.addEventListener('change', apply) : mq.addListener(apply));
    apply();
})();
