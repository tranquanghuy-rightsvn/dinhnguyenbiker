# GAS.md — Guideline trang quản trị XE ĐẠP ĐINH NGUYỄN (dinhnguyenbiker)

Nguồn chân lý cho mọi quyết định nghiệp vụ của CMS. Đọc TOÀN BỘ trước khi sửa bất kỳ file nào
trong `gas/`. Dựng theo skill `free-cms-static-site-pipeline`, mô hình soạn trực quan của dự án
casaa / kynghenguyenminh (chốt với chủ dự án 08/12/2026).

## 0. Kiến trúc

```
/admin/ (html/admin/index.html, iframe) ──► GAS web app (gas/, đẩy bằng clasp)
   GAS ── GitHub Git Data API ──► repo tranquanghuy-rightsvn/dinhnguyenbiker, nhánh master (html/**)
                                     └─► Cloudflare Workers Builds tự deploy (~1–2 phút)
```

- **Phạm vi: CHỈ sửa nội dung có sẵn trên trang (chữ + ảnh).** Không quản lý bài viết, không
  thêm/xoá trang, không quản lý dữ liệu, không form liên hệ.
- **File HTML trong `html/` trên GitHub LÀ nguồn chân lý nội dung.** Không có data/*.json, không có
  bước build. CMS đọc file HTML, thay đúng vùng có mốc, commit lại. Mỗi lần Lưu = 1 commit.
- `scripts/build_rides.py` chỉ dùng để tạo trang ride MỚI; chạy lại sẽ ghi đè chỉnh sửa từ CMS nên
  bắt buộc `--force`.
- `gas/` và `.clasp.json` gitignore, không track git. Project Apps Script: scriptId
  `14pwYHh9gA0cI2UznQuIuwtC6U6G7pUDSz-WFFTMFZhQeIJ5GjOUizxEg`, deployment `/exec`:
  `AKfycbwMoKspGKzhH-KpgQAU7U9gBLi7PhyqBlVnxqKgrMxPINLKimAlbDIT0wp7J7s_Clqh`.

## I. Đăng nhập

1. OTP qua email (MailApp) → token UUID lưu Script Properties (`tok_<uuid>`), sống 30 ngày, client
   giữ ở localStorage (`dnb_cms_token`). Dọn token hết hạn mỗi lần verifyOtp; Đăng xuất thu hồi
   token trên server rồi mới reload.
2. Chỉ email có trong sheet `Admins` (hoặc chủ script) mới được gửi OTP.
3. Chủ script (`Session.getEffectiveUser()`) là **root đặc biệt**: luôn toàn quyền, không nằm trong
   sheet, không hiện trong danh sách Quản trị viên, không ai thêm/sửa/xoá được.
4. OTP sống 10 phút, cooldown 60 giây/email, sai 5 lần phải xin mã mới.
5. Server tự `requireRole_` ở MỌI hàm — ẩn mục trên UI không phải bảo mật.

## II. Phân quyền

`ROLE_RANK = { admin: 1, root: 2 }` — chỉ 2 vai trò + chủ script.

| Quyền | root (kể cả chủ script) | admin |
|---|---|---|
| Giao diện website (sửa chữ, đổi ảnh 11 trang + footer) | ✅ | ✅ |
| Quản trị viên — xem / thêm / đổi vai trò / xoá (root, admin) | ✅ | — |

Không ai tự đổi vai trò / xoá chính mình; không ai đụng được chủ script.

## III. Giao diện website (soạn trực quan)

- 11 trang (`PAGES` trong `gas/Code.js`): Trang chủ `/`, 5 trang ride `/rides/<slug>/`, 5 trang xe `/bikes/<slug>/`.
- Iframe nạp trang thật `SITE_BASE_URL + url + ?cms=1`. Mỗi trang có 1 đoạn `<script>` nhỏ trước
  `</body>`: chỉ khi nằm trong iframe + có `?cms=1` mới nạp `/js/cms-edit.js` (khách thường không tải).
  Trong chế độ này: bỏ màn chào (splash), hiện sẵn ảnh About, chặn bấm link / lightbox.
- Mốc do `scripts/cms_tag.py` gắn (chạy lại an toàn, số cũ giữ nguyên):
  - Trong `<main>`: `data-cms-t="N"` chữ thuần · `data-cms-h="N"` chữ có định dạng nội tuyến (sửa
    innerHTML, Shift+Enter xuống dòng) · `data-cms-img="N"` ảnh. N duy nhất trong 1 file.
  - Trong `<footer>`: `data-cms-g="fN"` — chữ dùng chung, **lưu vào mọi trang** (footer các trang
    giống hệt nhau; script kiểm tra khớp). Chỉ chữ thuần, không định dạng.
  - KHÔNG gắn: link liên hệ / link ra ngoài (tel:, mailto:, Zalo, WhatsApp, bản đồ, website), nút
    `.btn`, form, svg, iframe bản đồ, phần aria-hidden, icon < 64px, header, splash, nút chat nổi.
    → Số điện thoại / email / link Zalo / WhatsApp / bản đồ sửa bằng code, không qua CMS.
  - **Thêm khối/trang mới → chạy `python3 scripts/cms_tag.py`** rồi commit.
- Thanh **B / I / U / Xoá định dạng** trên ô chữ đang sửa (trừ footer). Ô `data-cms-t` được in
  đậm/nghiêng thì gửi dạng `h`; `saveContent` đổi mốc `data-cms-t="N"` → `data-cms-h="N"` (giữ số).
  Dán luôn là chữ thuần. HTML gửi lên được lọc (`sanitizeInline_`: chỉ thẻ nội tuyến, bỏ on*/style).
- Ảnh hero trang chủ là `<img class="hero-bg">` (trước là ảnh nền CSS) để đổi được qua CMS.
- Đổi ảnh: nén phía trình duyệt (cạnh dài ≤ 2000px, WebP 0.82, không hỗ trợ thì JPEG 0.85), lưu
  `html/images/cms/<slug>-<N>-<yyyyMMdd-HHmmss>.<ext>`, src tuyệt đối `/images/cms/...`; bỏ
  `srcset/sizes`, cập nhật width/height; ảnh trong `<picture>` thì bỏ các `<source>` (ảnh riêng điện
  thoại); ảnh nằm trong link trỏ tới file ảnh (Gallery mở lightbox) thì đổi luôn `href`.
  Ảnh cũ KHÔNG bị xoá khỏi repo.
- Chưa lưu mà đổi trang / đóng tab → hỏi xác nhận. Sau Lưu: thông báo "Cần khoảng 1–2 phút".
- KHÔNG sửa qua CMS: title/meta SEO, header/menu, nút liên hệ, đường link.

## IV–VI. Xoá nội dung / form công khai

Không áp dụng cho dự án này (CMS chỉ sửa nội dung có sẵn).

## VII. UX chung

- Sidebar xanh đậm (Giao diện website · Quản trị viên · Xem website · Đăng xuất); mục không thuộc
  quyền bị ẩn. < 760px sidebar lên trên.
- Modal xác nhận (Huỷ/Đồng ý) + modal thông báo (Đóng), không alert()/confirm() native.
- Mọi nút async: disable + spinner, tự phục hồi khi lỗi.
- Không boot-cache localStorage (chỉ token + email) → không dính gotcha #23. Bản deploy mới được
  nhận ra qua `CLIENT_BUILD` (hash js + app) → tab đang mở tự tải lại.

## VIII. Lưu trữ

- Spreadsheet `XE ĐẠP ĐINH NGUYỄN — CMS Data` (tự tạo lần đầu, id ở `SPREADSHEET_ID`):
  sheet `Admins`: cột `email | role | added_by | added_at`, role ∈ `root|admin`.
- GitHub: `html/index.html`, `html/rides/*/index.html`, `html/images/cms/*`.
- Độ trễ từ lúc Lưu tới lúc thấy trên site: ~1–2 phút (Cloudflare Workers Builds).

## IX. Bug đã gặp ở dự án này

(chưa có)

## X. Script Properties (tên CỐ ĐỊNH)

| Key | Bắt buộc | Giá trị |
|---|---|---|
| `GITHUB_TOKEN` | ✅ | PAT ghi được repo `tranquanghuy-rightsvn/dinhnguyenbiker` (fine-grained: Contents read & write) |
| `GITHUB_OWNER` / `GITHUB_REPO` / `GITHUB_BRANCH` | — | mặc định `tranquanghuy-rightsvn` / `dinhnguyenbiker` / `master` |
| `SITE_BASE_URL` | — | mặc định `https://dinhnguyenbiker.3000vocab.workers.dev` — đổi khi có domain thật |
| `SPREADSHEET_ID` | tự sinh | |

## XI. Cài đặt / deploy

1. `cd gas && npx @google/clasp@3 push -f && npx @google/clasp@3 deploy -i AKfycbwMoKspGKzhH-KpgQAU7U9gBLi7PhyqBlVnxqKgrMxPINLKimAlbDIT0wp7J7s_Clqh -d "<mô tả>"`
   (giữ nguyên URL `/exec`).
2. Lần đầu: chủ script mở trình soạn thảo Apps Script → chọn hàm `setup` → Run → cấp quyền; xem log.
3. Project Settings → Script Properties → thêm `GITHUB_TOKEN`.
4. Kiểm tra client trước khi push: `node scripts/check_gas_client.mjs` (hook trong
   `.claude/settings.json` tự chạy khi sửa `gas/*.html`).
5. Trang quản trị: `<site>/admin/` (nhúng iframe, có nút mở tab riêng nếu 12 giây không tải được).
   Có `noindex` (meta + `_headers`), cố ý KHÔNG khai trong `robots.txt`.
