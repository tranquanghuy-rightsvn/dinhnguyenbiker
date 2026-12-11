#!/usr/bin/env python3
"""Gắn MỐC cho trang quản trị (GAS CMS) vào các trang trong html/ — chạy lại an toàn.

Mốc RIÊNG từng trang, chỉ trong <main>:
    data-cms-t="N"    chữ thuần (thẻ không có thẻ con)
    data-cms-h="N"    chữ có định dạng nội tuyến (b, br, span...) — CMS sửa innerHTML
    data-cms-img="N"  ảnh
  N là số duy nhất trong 1 file; mốc đã có giữ nguyên số, phần tử mới nhận số tiếp theo.

Mốc DÙNG CHUNG mọi trang, trong <footer>:
    data-cms-g="fN"   chữ của footer — CMS lưu vào CẢ 11 trang cùng lúc.
  Footer của 11 trang giống hệt nhau (build_rides.py chép từ trang chủ) nên đánh số theo thứ tự
  xuất hiện; script tự kiểm tra 11 trang khớp nhau từng mốc.

Không gắn: link liên hệ / link ra ngoài (tel:, mailto:, Zalo, WhatsApp, bản đồ, website — đổi chữ
mà không đổi link sẽ sai), nút bấm, form, svg, iframe bản đồ, phần aria-hidden, icon nhỏ < 64px.

    python3 scripts/cms_tag.py
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "html"
PAGES = ["index.html", "rides/private-family-ride/index.html", "rides/private-group-ride/index.html",
         "rides/solo-ride/index.html", "rides/self-guided-ride/index.html", "rides/join-in-group-ride/index.html",
         "bikes/electric-bikes/index.html", "bikes/mountain-bikes/index.html", "bikes/city-bikes/index.html",
         "bikes/gravel-bikes/index.html", "bikes/other-bikes/index.html"]

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
INLINE = {"a", "span", "strong", "em", "b", "i", "u", "small", "br", "sup", "sub", "mark", "abbr", "cite",
          "q", "time", "s", "wbr", "code"}
TEXTABLE = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "dt", "dd", "figcaption", "blockquote", "td", "th",
            "span", "strong", "em", "b", "small", "label", "summary", "cite", "q", "time", "div"}
SKIP_TAGS = {"script", "style", "svg", "form", "button", "select", "textarea", "template", "noscript",
             "dialog", "canvas", "video", "iframe"}
SKIP_CLASS = re.compile(r"\b(lightbox|lb-[\w-]+|splash[\w-]*|chat-float|visually-hidden)\b")
CONTACT_HREF = re.compile(r"^(tel:|mailto:|https?://)")  # liên hệ + mọi link ra ngoài (Zalo, WhatsApp, bản đồ, website)
KEY_ATTRS = ("data-cms-t", "data-cms-h", "data-cms-img", "data-cms-g")


class Node:
    __slots__ = ("tag", "attrs", "start", "start_end", "children", "text", "parent")

    def __init__(self, tag, attrs, start, start_end, parent):
        self.tag, self.attrs, self.start, self.start_end, self.parent = tag, attrs, start, start_end, parent
        self.children, self.text = [], ""


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=True)
        self.lines = [0] + [m.end() for m in re.finditer("\n", src)]
        self.root = Node("#root", {}, 0, 0, None)
        self.cur = self.root

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.off()
        node = Node(tag, dict(attrs), start, start + len(self.get_starttag_text()), self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        start = self.off()
        self.cur.children.append(Node(tag, dict(attrs), start, start + len(self.get_starttag_text()), self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.text += data


def skipped(n):
    if n.tag in SKIP_TAGS:
        return True
    if SKIP_CLASS.search(n.attrs.get("class") or ""):
        return True
    if n.attrs.get("aria-hidden") == "true" or "hidden" in n.attrs:
        return True
    if n.tag == "a" and CONTACT_HREF.match(n.attrs.get("href") or ""):
        return True
    if n.tag == "a" and "btn" in (n.attrs.get("class") or "").split():
        return True
    return False


def has_text(n):
    return bool(n.text.strip()) or any(has_text(c) for c in n.children)


def all_text(n):
    return (n.text + "".join(all_text(c) for c in n.children)).strip()


def only_inline(n):
    return all(c.tag in INLINE and not skipped(c) and only_inline(c) for c in n.children)


def find(n, tag):
    if n.tag == tag:
        return n
    for c in n.children:
        r = find(c, tag)
        if r:
            return r
    return None


def tag_file(s):
    tree = Tree(s)
    tree.feed(s)
    inserts = []  # (vị trí, chuỗi chèn)

    def add(n, attr, key):
        if any(a in n.attrs for a in KEY_ATTRS):
            return
        end = n.start_end - (2 if s[n.start_end - 2:n.start_end] == "/>" else 1)
        while s[end - 1].isspace():
            end -= 1
        inserts.append((end, f' {attr}="{key}"'))

    # ---- <main>: mốc riêng của trang
    used = [int(m.group(1)) for m in re.finditer(r'data-cms-(?:t|h|img)="(\d+)"', s)]
    counter = [max(used) if used else 0]

    def next_key():
        counter[0] += 1
        return str(counter[0])

    def walk_main(n):
        for c in n.children:
            if skipped(c):
                continue
            if c.tag == "img":
                w = c.attrs.get("width") or ""
                if not (w.isdigit() and int(w) < 64):
                    if not any(a in c.attrs for a in KEY_ATTRS):
                        add(c, "data-cms-img", next_key())
                continue
            # Khối chỉ gồm vài thẻ con có chữ, không có chữ trực tiếp (vd tên + mô tả ngắn của 1 ride)
            # -> gắn mốc từng thẻ con để không xoá nhầm cấu trúc khi sửa.
            split = (c.children and not c.text.strip() and len(c.children) > 1
                     and all(k.tag != "br" and has_text(k) for k in c.children))
            if c.tag in TEXTABLE and has_text(c) and only_inline(c) and not split:
                if not any(a in c.attrs for a in KEY_ATTRS):
                    add(c, "data-cms-h" if c.children else "data-cms-t", next_key())
                continue
            walk_main(c)

    main = find(tree.root, "main")
    if main:
        walk_main(main)

    # ---- <footer>: mốc dùng chung, đánh số theo thứ tự xuất hiện
    footer_keys = []  # (key, chữ) để đối chiếu giữa các trang
    fcount = [0]

    def walk_footer(n):
        for c in n.children:
            if skipped(c):
                continue
            # li chỉ chứa 1 link nội bộ -> sửa chữ của link (href giữ nguyên)
            target = c
            if c.tag == "li" and len(c.children) == 1 and c.children[0].tag == "a" and not c.text.strip():
                target = c.children[0]
                if skipped(target):
                    continue
            if (target.tag in TEXTABLE or target.tag == "a") and has_text(target) and not target.children:
                fcount[0] += 1
                key = f"f{fcount[0]}"
                existing = target.attrs.get("data-cms-g")
                if existing and existing != key:
                    raise SystemExit(f"Mốc footer lệch thứ tự: có {existing}, cần {key}")
                if not existing:
                    add(target, "data-cms-g", key)
                footer_keys.append((key, all_text(target)))
                continue
            walk_footer(c)

    footer = find(tree.root, "footer")
    if footer:
        walk_footer(footer)

    for pos, text in sorted(inserts, reverse=True):
        s = s[:pos] + text + s[pos:]
    return s, len(inserts), footer_keys


def main():
    ref = None
    for rel in PAGES:
        f = HTML / rel
        s0 = f.read_text(encoding="utf-8")
        s, n, fkeys = tag_file(s0)
        if ref is None:
            ref = (rel, fkeys)
        elif fkeys != ref[1]:
            sys.exit(f"Footer của {rel} khác {ref[0]} — sửa cho giống nhau rồi chạy lại.\n{fkeys}\n{ref[1]}")
        if s != s0:
            f.write_text(s, encoding="utf-8")
        print(f"{rel}: +{n} mốc, tổng {len(re.findall(r'data-cms-(?:t|h|img)=', s))} riêng + "
              f"{len(re.findall(r'data-cms-g=', s))} footer")


if __name__ == "__main__":
    main()
