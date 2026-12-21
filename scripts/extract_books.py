"""Extract the 3 Fitness Revolucionario books into raw/ (Markdown + tables + deduplicated images)."""
from __future__ import annotations

import hashlib
import json
import posixpath
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"

PDF_BOOKS = {
    "barra_libre": ROOT / "kupdf.net_338118235-barralibre-fitness-revolucionariopdf.pdf",
    "efecto_kettlebell": ROOT / "ProgramaEfectoKettlebell-FitnessRevolucionario.pdf",
}


def slugify(text: str, max_len: int = 50) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return (text[:max_len].rstrip("_")) or "section"


def clean_cell(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s.replace("|", "\\|")


def table_to_markdown(rows: list[list[Any]]) -> str | None:
    if not rows:
        return None
    cleaned = [[clean_cell(c) for c in row] for row in rows]
    max_cols = max((len(r) for r in cleaned), default=0)
    if max_cols == 0:
        return None
    for r in cleaned:
        while len(r) < max_cols:
            r.append("")

    # Remove columns that are completely empty
    keep_cols = [c for c in range(max_cols) if any(r[c] for r in cleaned)]
    if len(keep_cols) < 2:
        return None
    cleaned = [[r[c] for c in keep_cols] for r in cleaned]

    # Remove rows that are completely empty
    cleaned = [r for r in cleaned if any(cell for cell in r)]
    if len(cleaned) < 2:
        return None

    header = cleaned[0]
    sep = ["---"] * len(header)
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for r in cleaned[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def extract_pdf(book_key: str, pdf_path: Path) -> None:
    print(f"[PDF] Extracting {book_key}: {pdf_path.name}")
    out_dir = RAW_DIR / book_key
    img_dir = out_dir / "images"
    out_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(pdf_path))
    sha_to_file: dict[str, str] = {}
    images_meta: dict[str, dict[str, Any]] = {}
    pages_images: dict[str, list[str]] = {}
    table_pages: list[int] = []
    md_parts: list[str] = [f"# {book_key}\n\nFuente: `{pdf_path.name}` ({len(doc)} páginas)\n"]

    img_counter = 0
    for page_idx in range(len(doc)):
        page_num = page_idx + 1
        page = doc[page_idx]
        text = page.get_text("text") or ""

        # Extract deduplicated images
        page_imgs: list[str] = []
        for img_info in page.get_images(full=True):
            xref = img_info[0]
            try:
                base = doc.extract_image(xref)
            except Exception:
                continue
            if not base or not base.get("image"):
                continue
            raw_bytes: bytes = base["image"]
            ext = (base.get("ext") or "png").lower()
            digest = hashlib.sha256(raw_bytes).hexdigest()
            if digest in sha_to_file:
                fname = sha_to_file[digest]
                if page_num not in images_meta[fname]["pages"]:
                    images_meta[fname]["pages"].append(page_num)
            else:
                img_counter += 1
                fname = f"img_{img_counter:03d}.{ext}"
                (img_dir / fname).write_bytes(raw_bytes)
                sha_to_file[digest] = fname
                images_meta[fname] = {
                    "width": base.get("width"),
                    "height": base.get("height"),
                    "ext": ext,
                    "bytes": len(raw_bytes),
                    "sha256": digest,
                    "pages": [page_num],
                }
            if fname not in page_imgs:
                page_imgs.append(fname)

        if page_imgs:
            pages_images[str(page_num)] = page_imgs

        # Extract tables safely
        page_tables_md: list[str] = []
        try:
            tf = page.find_tables()
            for t_idx, tbl in enumerate(tf.tables, start=1):
                md_tbl = table_to_markdown(tbl.extract())
                if md_tbl:
                    page_tables_md.append(f"<!-- TABLE p{page_num}_t{t_idx} -->\n{md_tbl}")
        except Exception:
            pass

        if page_tables_md:
            table_pages.append(page_num)

        part = [f"\n---\n<!-- PAGE {page_num} -->\n### Página {page_num}\n"]
        if page_imgs:
            part.append(
                "<!-- IMAGES: " + ", ".join(f"images/{f}" for f in page_imgs) + " -->\n"
            )
        part.append(text.strip() + "\n")
        if page_tables_md:
            part.append("\n" + "\n\n".join(page_tables_md) + "\n")
        md_parts.append("\n".join(part))

    (out_dir / "book.md").write_text("\n".join(md_parts), encoding="utf-8")

    manifest = {
        "book": book_key,
        "source_file": pdf_path.name,
        "total_pages": len(doc),
        "unique_images_count": len(images_meta),
        "table_pages_count": len(table_pages),
        "table_pages": table_pages,
        "pages": pages_images,
        "images": images_meta,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"  -> {len(doc)} pages, {len(images_meta)} unique images, {len(table_pages)} pages with tables"
    )


class EpubHTMLToMarkdown(HTMLParser):
    """Lightweight HTML -> Markdown converter preserving headings, lists, emphasis, tables and images."""

    VOID_TAGS = {"br", "hr", "img", "meta", "link", "input"}

    def __init__(self, resolve_image_fn):
        super().__init__(convert_charrefs=True)
        self.resolve_image = resolve_image_fn
        self.out: list[str] = []
        self.images_used: list[str] = []
        self.table_count = 0

        self.in_ignore = 0
        self.list_stack: list[tuple[str, int]] = []  # (ul/ol, counter)
        self.in_heading = 0
        self.in_table = False
        self.table_rows: list[list[str]] = []
        self.current_row: list[str] | None = None
        self.current_cell: list[str] | None = None
        self.in_blockquote = 0

    def _emit(self, text: str) -> None:
        if self.in_ignore:
            return
        if self.current_cell is not None:
            self.current_cell.append(text)
        else:
            self.out.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr = {k.lower(): (v or "") for k, v in attrs}
        if tag in {"head", "script", "style"}:
            self.in_ignore += 1
            return
        if self.in_ignore:
            return

        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            lvl = int(tag[1])
            self._emit("\n\n" + "#" * lvl + " ")
            self.in_heading = lvl
        elif tag == "p":
            if self.current_cell is not None:
                if self.current_cell and not self.current_cell[-1].endswith(" "):
                    self.current_cell.append(" ")
            else:
                prefix = "> " if self.in_blockquote else ""
                self._emit("\n\n" + prefix)
        elif tag == "br":
            self._emit(" " if self.current_cell is not None else "\n")
        elif tag == "hr":
            self._emit("\n\n---\n\n")
        elif tag == "blockquote":
            self.in_blockquote += 1
            self._emit("\n\n> ")
        elif tag in {"strong", "b"}:
            self._emit("**")
        elif tag in {"em", "i"}:
            self._emit("*")
        elif tag == "ul":
            self.list_stack.append(("ul", 0))
            if len(self.list_stack) == 1:
                self._emit("\n")
        elif tag == "ol":
            self.list_stack.append(("ol", 0))
            if len(self.list_stack) == 1:
                self._emit("\n")
        elif tag == "li":
            indent = "  " * max(0, len(self.list_stack) - 1)
            if self.list_stack and self.list_stack[-1][0] == "ol":
                kind, cnt = self.list_stack[-1]
                cnt += 1
                self.list_stack[-1] = (kind, cnt)
                marker = f"{cnt}. "
            else:
                marker = "- "
            self._emit(f"\n{indent}{marker}")
        elif tag == "table":
            self.in_table = True
            self.table_rows = []
        elif tag == "tr" and self.in_table:
            self.current_row = []
        elif tag in {"th", "td"} and self.in_table and self.current_row is not None:
            self.current_cell = []
        elif tag == "img":
            src = attr.get("src", "")
            alt = attr.get("alt", "").strip()
            saved = self.resolve_image(src)
            if saved:
                if saved not in self.images_used:
                    self.images_used.append(saved)
                self._emit(f"\n\n![{alt}](../images/{saved})\n\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"head", "script", "style"}:
            self.in_ignore = max(0, self.in_ignore - 1)
            return
        if self.in_ignore:
            return

        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._emit("\n\n")
            self.in_heading = 0
        elif tag == "p":
            if self.current_cell is None:
                self._emit("\n")
        elif tag == "blockquote":
            self.in_blockquote = max(0, self.in_blockquote - 1)
            self._emit("\n\n")
        elif tag in {"strong", "b"}:
            self._emit("**")
        elif tag in {"em", "i"}:
            self._emit("*")
        elif tag in {"ul", "ol"}:
            if self.list_stack:
                self.list_stack.pop()
            if not self.list_stack:
                self._emit("\n\n")
        elif tag in {"th", "td"} and self.in_table and self.current_cell is not None:
            cell_txt = re.sub(r"\s+", " ", "".join(self.current_cell)).strip()
            if self.current_row is not None:
                self.current_row.append(cell_txt)
            self.current_cell = None
        elif tag == "tr" and self.in_table and self.current_row is not None:
            if any(c for c in self.current_row):
                self.table_rows.append(self.current_row)
            self.current_row = None
        elif tag == "table" and self.in_table:
            self.in_table = False
            md_tbl = table_to_markdown(self.table_rows)
            if md_tbl:
                self.table_count += 1
                self._emit(f"\n\n{md_tbl}\n\n")
            self.table_rows = []

    def handle_data(self, data: str) -> None:
        if self.in_ignore:
            return
        text = re.sub(r"\s+", " ", data)
        if not text:
            return
        self._emit(text)

    def get_markdown(self) -> str:
        raw = "".join(self.out)
        # Clean empty bold/italic markers and excessive blank lines
        raw = re.sub(r"\*\*\s*\*\*", "", raw)
        raw = re.sub(r"\*\s*\*", "", raw)
        raw = re.sub(r"[ \t]+\n", "\n", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip() + "\n"


def extract_epub(book_key: str, epub_path: Path) -> None:
    print(f"[EPUB] Extracting {book_key}: {epub_path.name}")
    out_dir = RAW_DIR / book_key
    chap_dir = out_dir / "chapters"
    img_dir = out_dir / "images"
    chap_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(epub_path) as z:
        names = set(z.namelist())
        opf_path = next((n for n in names if n.endswith(".opf")), None)
        if not opf_path:
            raise FileNotFoundError("No .opf file found in EPUB")
        opf_dir = posixpath.dirname(opf_path)

        opf_root = ET.fromstring(z.read(opf_path))
        ns_opf = {"opf": "http://www.idpf.org/2007/opf"}
        manifest_items: dict[str, tuple[str, str]] = {}
        for item in opf_root.findall(".//opf:manifest/opf:item", ns_opf):
            iid = item.attrib["id"]
            href = item.attrib["href"]
            mtype = item.attrib.get("media-type", "")
            full = posixpath.normpath(posixpath.join(opf_dir, href)) if opf_dir else href
            manifest_items[iid] = (full, mtype)

        spine_refs: list[str] = []
        for ir in opf_root.findall(".//opf:spine/opf:itemref", ns_opf):
            ref = ir.attrib["idref"]
            if ref in manifest_items:
                spine_refs.append(manifest_items[ref][0])

        # Parse NCX titles
        ncx_titles: dict[str, str] = {}
        ncx_path = next((n for n in names if n.endswith(".ncx")), None)
        if ncx_path:
            ncx_dir = posixpath.dirname(ncx_path)
            ncx_root = ET.fromstring(z.read(ncx_path))
            ns_ncx = {"ncx": "http://www.daisy.org/z3986/2005/ncx/"}
            for np in ncx_root.findall(".//ncx:navPoint", ns_ncx):
                txt_el = np.find("ncx:navLabel/ncx:text", ns_ncx)
                cnt_el = np.find("ncx:content", ns_ncx)
                if txt_el is None or cnt_el is None or not txt_el.text:
                    continue
                src = cnt_el.attrib.get("src", "").split("#")[0]
                full = posixpath.normpath(posixpath.join(ncx_dir, src)) if ncx_dir else src
                if full not in ncx_titles:
                    ncx_titles[full] = txt_el.text.strip()

        # Extract all images
        zip_img_to_saved: dict[str, str] = {}
        images_meta: dict[str, dict[str, Any]] = {}
        img_exts = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
        for n in sorted(names):
            if n.lower().endswith(img_exts):
                base_name = Path(n).name
                stem = slugify(Path(base_name).stem, max_len=40)
                ext = Path(base_name).suffix.lower()
                saved = f"{stem}{ext}"
                idx = 1
                while saved in images_meta:
                    idx += 1
                    saved = f"{stem}_{idx}{ext}"
                data = z.read(n)
                (img_dir / saved).write_bytes(data)
                zip_img_to_saved[n] = saved
                images_meta[saved] = {
                    "original_zip_path": n,
                    "bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "chapters": [],
                }

        # Convert spine chapters
        chapters_manifest: list[dict[str, Any]] = []
        book_parts: list[str] = [f"# {book_key}\n\nFuente: `{epub_path.name}` ({len(spine_refs)} archivos HTML)\n"]

        for idx, html_path in enumerate(spine_refs, start=1):
            if html_path not in names:
                continue
            html_dir = posixpath.dirname(html_path)
            raw_html = z.read(html_path).decode("utf-8", errors="replace")

            def resolve_img(src: str, base_dir: str = html_dir) -> str | None:
                if not src:
                    return None
                clean = src.split("#")[0].split("?")[0]
                full = posixpath.normpath(posixpath.join(base_dir, clean)) if base_dir else clean
                if full in zip_img_to_saved:
                    return zip_img_to_saved[full]
                # Fallback by filename
                fname = Path(clean).name
                for zp, sv in zip_img_to_saved.items():
                    if Path(zp).name == fname:
                        return sv
                return None

            parser = EpubHTMLToMarkdown(resolve_img)
            parser.feed(raw_html)
            md_text = parser.get_markdown()

            title = ncx_titles.get(html_path) or f"Capítulo {idx}"
            slug = slugify(title, max_len=45)
            chap_file = f"{idx:02d}_{slug}.md"
            header = f"<!-- SOURCE: {html_path} -->\n<!-- TITLE: {title} -->\n\n"
            (chap_dir / chap_file).write_text(header + md_text, encoding="utf-8")

            for img_name in parser.images_used:
                if chap_file not in images_meta[img_name]["chapters"]:
                    images_meta[img_name]["chapters"].append(chap_file)

            chapters_manifest.append(
                {
                    "index": idx,
                    "file": f"chapters/{chap_file}",
                    "source_html": html_path,
                    "title": title,
                    "chars": len(md_text),
                    "tables": parser.table_count,
                    "images": parser.images_used,
                }
            )

            book_md = md_text.replace("](../images/", "](images/")
            book_parts.append(
                f"\n---\n<!-- CHAPTER {idx}: {chap_file} ({html_path}) -->\n## [{idx:02d}] {title}\n\n{book_md}\n"
            )

    (out_dir / "book.md").write_text("\n".join(book_parts), encoding="utf-8")
    manifest = {
        "book": book_key,
        "source_file": epub_path.name,
        "chapters_count": len(chapters_manifest),
        "images_count": len(images_meta),
        "chapters": chapters_manifest,
        "images": images_meta,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"  -> {len(chapters_manifest)} chapters, {len(images_meta)} images"
    )


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for key, path in PDF_BOOKS.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing PDF: {path}")
        extract_pdf(key, path)

    epubs = list(ROOT.glob("*.epub"))
    if not epubs:
        raise FileNotFoundError("No EPUB file found in workspace root")
    extract_epub("plan_revolucionario", epubs[0])
    print("Extraction complete.")


if __name__ == "__main__":
    main()
