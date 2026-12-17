"""check_pdf: metadata and structure findings, one test per defect (AC-K02-05-1)."""
import csv
import pathlib
import sys

import pytest

fitz = pytest.importorskip("fitz", reason="PyMuPDF is needed to build test PDFs")
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_pdf as cp  # noqa: E402

DESC = ("Learn how to design systems that stay up under load, with worked examples and labs that run on a laptop, "
        "written for developers who are new to systems design and want practice rather than theory alone.")
GOOD = dict(file="book.pdf", title="Systems Design by Doing", author="Peter Bamuhigire", subject=DESC,
            keywords="systems design; scaling; reliability", language="en-GB",
            rights="(c) 2026 Peter Bamuhigire. CC BY 4.0, https://creativecommons.org/licenses/by/4.0/",
            publisher="systemsdesignbook.com", identifier="https://systemsdesignbook.com/", relation="",
            version="0.9.1", date="2026-12-18", creator="Typst 0.13", producer="PyMuPDF 1.27", pages="2",
            license="https://creativecommons.org/licenses/by/4.0/")


def xmp(row, drop=(), over=None):
    over = over or {}
    f = {"dc:title": row["title"], "dc:creator": row["author"], "dc:description": row["subject"],
         "dc:language": row["language"], "dc:rights": row["rights"], "dc:publisher": row["publisher"],
         "dc:identifier": row["identifier"], "prism:versionIdentifier": row["version"],
         "xmpRights:WebStatement": row["license"], "xmp:CreatorTool": row["creator"],
         "pdf:Producer": row["producer"], "xmp:CreateDate": row["date"] + "T00:00:00Z"}
    f.update(over)
    for d in drop:
        f.pop(d, None)
    lines = []
    for k, v in f.items():
        if v != "":
            lines.append(f"<{k}>{v}</{k}>")
    kws = over.get("keywords", row["keywords"].split("; "))
    if "keywords" not in drop:
        lines.append("<dc:subject><rdf:Bag>" + "".join(f"<rdf:li>{k}</rdf:li>" for k in kws) + "</rdf:Bag></dc:subject>")
    ns = " ".join(f'xmlns:{k}="{v}"' for k, v in cp.NS.items())
    return (f'<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
            f'<rdf:RDF {ns}><rdf:Description rdf:about="">' + "".join(lines) +
            '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>')


def build(tmp_path, info=None, xmp_drop=(), xmp_over=None, toc=True, tags=True, alt="A diagram of three tiers",
          image=False, embed=True, pages=2, row=None):
    row = dict(GOOD, **(row or {}))
    d = fitz.open()
    for _ in range(pages):
        p = d.new_page()
        if embed:
            p.insert_font("F0", fontbuffer=fitz.Font("cjk").buffer)
            p.insert_text((50, 50), "hello", fontname="F0")
        else:
            p.insert_text((50, 50), "hello", fontname="helv")
    if image:
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 4, 4), False)
        d[0].insert_image(fitz.Rect(10, 100, 50, 140), pixmap=pix)
    meta = dict(title=row["title"], author=row["author"], subject=row["subject"], keywords=row["keywords"],
                creator=row["creator"], producer=row["producer"])
    meta.update(info or {})
    d.set_metadata(meta)
    d.set_xml_metadata(xmp(row, xmp_drop, xmp_over))
    if toc:
        d.set_toc([[1, "Start", 1]])
    cat = d.pdf_catalog()
    if tags:
        root = d.get_new_xref()
        d.update_object(root, "<</Type/StructTreeRoot>>")
        d.xref_set_key(cat, "StructTreeRoot", f"{root} 0 R")
        d.xref_set_key(cat, "MarkInfo", "<</Marked true>>")
        if alt is not None:
            fx = d.get_new_xref()
            d.update_object(fx, "<</Type/StructElem/S/Figure" + (f"/Alt({alt})" if alt else "") + ">>")
    path = tmp_path / "book.pdf"
    d.save(str(path))
    return path, row


def kinds(tmp_path, draft=False, **kw):
    path, row = build(tmp_path, **kw)
    meta = tmp_path / "meta.csv"
    with meta.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cp.COLUMNS)
        w.writeheader()
        w.writerow(row)
    found = cp.run([path], meta, draft)
    return sorted({k for _, k, _ in found}), found


def test_clean_pdf_passes(tmp_path):
    k, found = kinds(tmp_path)
    assert k == [], found


def test_missing_and_empty_info_field(tmp_path):
    assert "missing" in kinds(tmp_path, info={"author": ""})[0]


def test_default_info_field(tmp_path):
    assert "default" in kinds(tmp_path, info={"title": "Untitled"})[0]


def test_default_producer(tmp_path):
    assert "default" in kinds(tmp_path, info={"producer": "Microsoft Word"})[0]


def test_info_mismatch(tmp_path):
    assert "mismatch" in kinds(tmp_path, info={"title": "Another title"})[0]


def test_xmp_missing_field(tmp_path):
    k, f = kinds(tmp_path, xmp_drop=("dc:rights",))
    assert "missing" in k and any("dc:rights" in m for _, _, m in f)


def test_xmp_mismatch(tmp_path):
    k, f = kinds(tmp_path, xmp_over={"dc:language": "en-US"})
    assert "mismatch" in k


def test_xmp_keywords_mismatch_and_missing(tmp_path):
    assert "mismatch" in kinds(tmp_path, xmp_over={"keywords": ["other"]})[0]
    assert "missing" in kinds(tmp_path / "x" if (tmp_path / "x").mkdir() is None else tmp_path, xmp_drop=("keywords",))[0]


def test_no_xmp(tmp_path):
    path, row = build(tmp_path)
    d = fitz.open(path)
    d.set_xml_metadata("")
    d.saveIncr()
    found = cp.check(str(path), row)
    assert any(k == "xmp" for k, _ in found)


def test_private_data_in_metadata(tmp_path):
    assert "private" in kinds(tmp_path, info={"creator": "C:" + chr(92) + "Us" + "ers" + chr(92) + "someone"})[0]
    (tmp_path / "e").mkdir()
    assert "private" in kinds(tmp_path / "e", info={"subject": "write to a@b.com"})[0]


def test_wrong_page_count(tmp_path):
    assert "pages" in kinds(tmp_path, row={"pages": "5"})[0]


def test_no_bookmarks(tmp_path):
    assert "bookmarks" in kinds(tmp_path, toc=False)[0]


def test_no_tags(tmp_path):
    assert "tags" in kinds(tmp_path, tags=False)[0]


def test_figure_without_alt(tmp_path):
    assert "alt" in kinds(tmp_path, alt="")[0]


def test_image_without_figure_tag(tmp_path):
    assert "alt" in kinds(tmp_path, image=True, alt=None)[0]


def test_image_with_figure_alt_passes(tmp_path):
    assert kinds(tmp_path, image=True)[0] == []


def test_unembedded_font(tmp_path):
    assert "font" in kinds(tmp_path, embed=False)[0]


def test_placeholder_only_in_draft(tmp_path):
    a = "Illustration placeholder: three tiers"
    assert "alt" in kinds(tmp_path, alt=a)[0]
    (tmp_path / "d").mkdir()
    assert kinds(tmp_path / "d", draft=True, alt=a)[0] == []


def test_description_length_and_empty_csv_field(tmp_path):
    assert "length" in kinds(tmp_path, row={"subject": "Too short."}, info={"subject": "Too short."})[0]
    (tmp_path / "e").mkdir()
    assert "empty" in kinds(tmp_path / "e", row={"publisher": ""})[0]


def test_no_row_for_file(tmp_path):
    path, _ = build(tmp_path)
    meta = tmp_path / "m.csv"
    meta.write_text(",".join(cp.COLUMNS) + "\n", encoding="utf-8")
    assert any(k == "meta" for _, k, _ in cp.run([path], meta))


def test_shipped_meta_file_is_valid_and_cli_runs():
    rows, found = cp.load_meta(cp.META)
    assert found == []
    assert cp.main([]) == 0
