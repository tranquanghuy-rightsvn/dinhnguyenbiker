/*
 * Cầu nối soạn trực quan cho trang quản trị (GAS CMS). KHÔNG làm gì với khách bình thường:
 * mỗi trang chỉ nạp file này khi đang nằm trong iframe của CMS và URL có ?cms=1.
 * Bắt sửa chữ (contenteditable) / đổi ảnh trên các mốc do scripts/cms_tag.py gắn:
 *   data-cms-t="N"   chữ thuần          data-cms-h="N"  chữ có định dạng (sửa innerHTML)
 *   data-cms-img="N" ảnh                data-cms-g="fN" chữ dùng chung mọi trang (footer)
 * rồi gửi thay đổi ra cửa sổ cha bằng postMessage. Không tự lưu gì ở đây.
 */
(function () {
  'use strict';
  if (window.self === window.top) return;
  if (!/[?&]cms=1(&|$)/.test(location.search)) return;

  var SOURCE = 'dnb-cms';
  var FMT = 'b, strong, i, em, u';

  function post(msg) {
    msg.source = SOURCE;
    window.parent.postMessage(msg, '*');
  }

  function injectStyle() {
    var style = document.createElement('style');
    style.textContent = [
      '.splash{display:none!important}',
      '.cms-editable{outline:1px dashed transparent;outline-offset:2px;cursor:text;transition:outline-color .15s}',
      '.cms-editable:hover{outline-color:rgba(148,200,60,.95)}',
      '.cms-editing{outline:2px solid #94c83c!important}',
      '.cms-dirty{outline:2px dashed #f59e0b!important}',
      '.cms-img-btn{position:absolute;z-index:9999;display:none;transform:translate(-50%,-50%);background:#142c26;color:#fff;',
      'border:2px solid #94c83c;border-radius:6px;padding:9px 15px;font:600 14px/1 -apple-system,Arial,sans-serif;cursor:pointer;',
      'box-shadow:0 4px 14px rgba(0,0,0,.35)}',
      '.cms-img-btn.is-on{display:block}',
      '.cms-img-target{outline:3px solid #94c83c!important;outline-offset:-3px}',
      '.cms-fmt{position:absolute;z-index:9999;display:none;gap:2px;padding:4px;border-radius:8px;background:#1f1f1f;',
      'box-shadow:0 6px 18px rgba(0,0,0,.4);transform:translateY(calc(-100% - 8px))}',
      '.cms-fmt.is-on{display:flex}',
      '.cms-fmt button{min-width:30px;height:30px;padding:0 8px;border:0;border-radius:5px;background:transparent;color:#fff;',
      'font:15px/1 Georgia,serif;cursor:pointer}',
      '.cms-fmt button:hover{background:#94c83c;color:#142c26}'
    ].join('');
    document.head.appendChild(style);
  }

  // ---------------- Chữ ----------------

  // HTML "sạch" của mốc data-cms-h: bỏ những gì CMS/trình duyệt tự gắn lúc sửa.
  function cleanHtml(el) {
    var clone = el.cloneNode(true);
    Array.prototype.forEach.call(clone.querySelectorAll('*'), function (n) {
      ['style', 'contenteditable', 'spellcheck'].forEach(function (a) { n.removeAttribute(a); });
      Array.prototype.slice.call(n.classList).forEach(function (c) { if (c.indexOf('cms-') === 0) n.classList.remove(c); });
      if (n.hasAttribute('class') && !n.getAttribute('class').trim()) n.removeAttribute('class');
    });
    return clone.innerHTML;
  }

  // Dấu vân tay phần người dùng đổi được: chữ + số lần xuống dòng + phần chữ đang định dạng.
  function fingerprint(el) {
    var fmt = Array.prototype.map.call(el.querySelectorAll(FMT), function (n) {
      return n.tagName.charAt(0) + ':' + n.textContent.trim();
    }).join(',');
    return el.textContent.replace(/\s+/g, ' ').trim() + '|' + el.querySelectorAll('br').length + '|' + fmt;
  }

  var fmtBar = null;
  function formatBar() {
    if (fmtBar) return fmtBar;
    fmtBar = document.createElement('div');
    fmtBar.className = 'cms-fmt';
    [['bold', '<b>B</b>', 'In đậm (Ctrl+B)'], ['italic', '<i>I</i>', 'In nghiêng (Ctrl+I)'],
      ['underline', '<u>U</u>', 'Gạch chân (Ctrl+U)'], ['removeFormat', '&#9003;', 'Xoá định dạng']].forEach(function (d) {
      var b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = d[1];
      b.title = d[2];
      // mousedown + preventDefault: giữ nguyên vùng chữ đang bôi đen
      b.addEventListener('mousedown', function (e) {
        e.preventDefault();
        document.execCommand('styleWithCSS', false, false);
        document.execCommand(d[0]);
        if (document.activeElement) document.activeElement.dispatchEvent(new Event('input', { bubbles: true }));
      });
      fmtBar.appendChild(b);
    });
    document.body.appendChild(fmtBar);
    return fmtBar;
  }
  function showFormatBar(el) {
    var bar = formatBar();
    var r = el.getBoundingClientRect();
    bar.style.left = Math.max(4, r.left + window.scrollX) + 'px';
    bar.style.top = (r.top + window.scrollY) + 'px';
    bar.classList.add('is-on');
  }
  function hideFormatBar() { if (fmtBar) fmtBar.classList.remove('is-on'); }

  // mode: 't' chữ thuần · 'h' có định dạng · 'g' chữ dùng chung (footer, lưu vào mọi trang)
  function markText(el, mode, key) {
    var original = fingerprint(el);
    var dirty = false;
    var typed = false;
    el.classList.add('cms-editable');
    el.setAttribute('contenteditable', 'true');
    el.spellcheck = false;

    el.addEventListener('focus', function () {
      typed = false;
      el.classList.add('cms-editing');
      if (mode !== 'g') showFormatBar(el);
    });
    el.addEventListener('input', function () { typed = true; });
    el.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter') return;
      e.preventDefault();
      if (mode !== 'g' && e.shiftKey) document.execCommand('insertLineBreak');
    });
    // Dán luôn ở dạng chữ thuần — không mang định dạng lạ từ Word / web khác vào trang.
    el.addEventListener('paste', function (e) {
      e.preventDefault();
      var text = (e.clipboardData || window.clipboardData).getData('text/plain').replace(/\s*\n\s*/g, ' ');
      document.execCommand('insertText', false, text);
    });
    el.addEventListener('drop', function (e) { e.preventDefault(); });
    el.addEventListener('blur', function () {
      el.classList.remove('cms-editing');
      hideFormatBar();
      if (!typed) return;
      typed = false;
      if (fingerprint(el) === original) {
        if (dirty) { dirty = false; el.classList.remove('cms-dirty'); post({ type: 'text-clear', key: key, mode: mode }); }
        return;
      }
      dirty = true;
      el.classList.add('cms-dirty');
      if (mode === 'g') { post({ type: 'text', key: key, mode: 'g', value: el.textContent }); return; }
      // Ô chữ thuần vừa được in đậm/nghiêng -> gửi dạng HTML, GAS đổi mốc t -> h khi lưu.
      var asHtml = mode === 'h' || !!el.querySelector(FMT);
      post({ type: 'text', key: key, mode: asHtml ? 'h' : 't', value: asHtml ? cleanHtml(el) : el.textContent });
    });
  }

  // ---------------- Ảnh ----------------

  function compressImage(file) {
    return new Promise(function (resolve, reject) {
      var url = URL.createObjectURL(file);
      var img = new Image();
      img.onload = function () {
        var maxSide = 2000;
        var scale = Math.min(1, maxSide / Math.max(img.naturalWidth, img.naturalHeight));
        var canvas = document.createElement('canvas');
        canvas.width = Math.max(1, Math.round(img.naturalWidth * scale));
        canvas.height = Math.max(1, Math.round(img.naturalHeight * scale));
        canvas.getContext('2d').drawImage(img, 0, 0, canvas.width, canvas.height);
        URL.revokeObjectURL(url);
        var dataUrl = canvas.toDataURL('image/webp', 0.82);
        var ext = 'webp';
        if (dataUrl.indexOf('data:image/webp') !== 0) { dataUrl = canvas.toDataURL('image/jpeg', 0.85); ext = 'jpg'; }
        resolve({ dataUrl: dataUrl, ext: ext, w: canvas.width, h: canvas.height });
      };
      img.onerror = function () { URL.revokeObjectURL(url); reject(new Error('Không đọc được ảnh này.')); };
      img.src = url;
    });
  }

  function initImages() {
    var imgs = Array.prototype.slice.call(document.querySelectorAll('img[data-cms-img]'));
    if (!imgs.length) return;

    // Một nút "Đổi ảnh" dùng chung, đặt giữa ảnh đang rê chuột (ảnh có thể nằm dưới lớp chữ
    // hoặc lớp phủ màu nên tìm theo toạ độ thay vì gắn nút vào từng ảnh).
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cms-img-btn';
    btn.textContent = 'Đổi ảnh';
    var input = document.createElement('input');
    input.type = 'file';
    input.accept = 'image/*';
    input.hidden = true;
    document.body.appendChild(btn);
    document.body.appendChild(input);
    var current = null;
    var hideTimer = 0;

    function place(img) {
      var r = img.getBoundingClientRect();
      if (r.width < 12 || r.height < 12) return;
      if (current && current !== img) current.classList.remove('cms-img-target');
      current = img;
      img.classList.add('cms-img-target');
      // Ảnh nền cao hơn khung nhìn: đặt nút giữa phần đang thấy được của ảnh.
      var top = Math.max(r.top, 0), bottom = Math.min(r.bottom, window.innerHeight);
      btn.style.left = (r.left + r.width / 2 + window.scrollX) + 'px';
      btn.style.top = ((top + bottom) / 2 + window.scrollY) + 'px';
      btn.classList.add('is-on');
    }
    function hide() {
      hideTimer = setTimeout(function () {
        btn.classList.remove('is-on');
        if (current) current.classList.remove('cms-img-target');
        current = null;
      }, 250);
    }

    document.addEventListener('mousemove', function (e) {
      if (e.target === btn) { clearTimeout(hideTimer); return; }
      var hit = null;
      var stack = document.elementsFromPoint(e.clientX, e.clientY);
      for (var i = 0; i < stack.length; i++) {
        if (stack[i].matches && stack[i].matches('img[data-cms-img]')) { hit = stack[i]; break; }
      }
      if (hit) { clearTimeout(hideTimer); place(hit); } else if (current) hide();
    }, { passive: true });

    btn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (current) { input.dataset.key = current.getAttribute('data-cms-img'); input.click(); }
    });

    input.addEventListener('change', function () {
      var file = input.files[0];
      input.value = '';
      var img = null;
      for (var i = 0; i < imgs.length; i++) if (imgs[i].getAttribute('data-cms-img') === input.dataset.key) img = imgs[i];
      if (!file || !img) return;
      compressImage(file).then(function (out) {
        img.removeAttribute('srcset');
        img.removeAttribute('sizes');
        var pic = img.closest('picture');
        if (pic) Array.prototype.forEach.call(pic.querySelectorAll('source'), function (s) { s.parentNode.removeChild(s); });
        img.src = out.dataUrl;
        img.classList.add('cms-dirty');
        post({ type: 'image', key: img.getAttribute('data-cms-img'), dataUrl: out.dataUrl, ext: out.ext, w: out.w, h: out.h });
      }).catch(function (err) {
        post({ type: 'error', message: err.message });
      });
    });
  }

  // ---------------- Khởi động ----------------

  function run() {
    injectStyle();
    // Hiện sẵn ảnh About (bình thường chờ cuộn tới mới hiện dần).
    Array.prototype.forEach.call(document.querySelectorAll('.ink-art'), function (a) { a.classList.add('is-in'); });
    // Mở sẵn mọi khối thu gọn (Brief Itinerary...) để sửa được chữ bên trong.
    Array.prototype.forEach.call(document.querySelectorAll('details'), function (d) { d.open = true; });

    // Bấm link sẽ đưa iframe rời trang đang sửa (mất thay đổi chưa lưu) hoặc mở lightbox —
    // chặn hẳn; chuyển trang phải qua nút trang trong CMS.
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a) return;
      e.preventDefault();
      e.stopPropagation();
    }, true);
    document.addEventListener('submit', function (e) { e.preventDefault(); }, true);

    Array.prototype.forEach.call(document.querySelectorAll('[data-cms-t]'), function (el) { markText(el, 't', el.getAttribute('data-cms-t')); });
    Array.prototype.forEach.call(document.querySelectorAll('[data-cms-h]'), function (el) { markText(el, 'h', el.getAttribute('data-cms-h')); });
    Array.prototype.forEach.call(document.querySelectorAll('[data-cms-g]'), function (el) { markText(el, 'g', el.getAttribute('data-cms-g')); });
    initImages();
    post({
      type: 'ready',
      path: location.pathname,
      texts: document.querySelectorAll('[data-cms-t],[data-cms-h],[data-cms-g]').length,
      images: document.querySelectorAll('img[data-cms-img]').length
    });
  }

  if (document.readyState === 'complete') setTimeout(run, 200);
  else window.addEventListener('load', function () { setTimeout(run, 200); }, { once: true });
})();
