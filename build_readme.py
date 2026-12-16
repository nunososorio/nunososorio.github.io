#!/usr/bin/env python3
"""Regenerates README.md and syncs the inline fallback inside index.html from catalog.json."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "catalog.json"
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "index.html"


def format_link(base: str, path: str):
    if path.startswith(("http://", "https://")):
        label = re.sub(r"^https?://", "", path).rstrip("/")
        return path, label
    return f"{base}/{path}", f"/{path}"


def build_readme(data: dict) -> str:
    owner = data["owner"]
    base = owner["site_url"].rstrip("/")
    cats = {c["id"]: c["label"] for c in data["categories"]}
    items = data["items"]

    lines = [
        f"# {owner['name']} — Recursos Digitais de Ensino",
        "",
        f"**{owner['role']}**  ",
        f"Catálogo público: [{base}]({base})",
        "",
        owner["tagline"],
        "",
        "## Em Destaque",
        "",
    ]

    for item in [i for i in items if i.get("pinned")]:
        url, lbl = format_link(base, item["path"])
        lines.append(f"- **[{item['title']}]({url})** (`{lbl}`) — {item['description']}")

    lines.extend(["", "## Catálogo Completo por Área", ""])

    for cat in data["categories"]:
        cat_items = [i for i in items if i["category"] == cat["id"] and i.get("featured", True)]
        if not cat_items:
            continue
        lines.append(f"### {cat['label']}")
        lines.append("")
        lines.append("| Recurso | Tipo | URL |")
        lines.append("| :--- | :--- | :--- |")
        for item in cat_items:
            url, lbl = format_link(base, item["path"])
            lines.append(f"| **{item['title']}**<br>{item['description']} | {item['type']} | [`{lbl}`]({url}) |")
        lines.append("")

    aux_items = [i for i in items if not i.get("featured", True)]
    if aux_items:
        lines.extend([
            "## Protótipos, Demos e Páginas Auxiliares",
            "",
            "| Recurso | Área | URL |",
            "| :--- | :--- | :--- |",
        ])
        for item in aux_items:
            url, lbl = format_link(base, item["path"])
            lines.append(f"| **{item['title']}** — {item['description']} | {cats.get(item['category'], item['category'])} | [`{lbl}`]({url}) |")
        lines.append("")

    lines.extend([
        "---",
        "",
        "## Manutenção deste Repositório",
        "",
        "1. Adicionar a pasta do novo recurso (mantendo URLs existentes intactos para não quebrar ligações em materiais de aula).",
        "2. Adicionar uma entrada em `catalog.json` (com `\"pinned\": true` para destacar no topo em sala).",
        "3. Correr `python3 build_readme.py` para atualizar automaticamente este `README.md` e o fallback embutido do `index.html`.",
        "4. Fazer `git add . && git commit -m \"Update catalog\" && git push`.",
        "",
    ])
    return "\n".join(lines)


def sync_index_fallback(data: dict) -> bool:
    if not INDEX_PATH.exists():
        return False
    html = INDEX_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(/\*__CATALOG_START__\*/)(.*?)(/\*__CATALOG_END__\*/)",
        re.S,
    )
    if not pattern.search(html):
        return False
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    updated = pattern.sub(lambda m: f"{m.group(1)}\n{payload}\n{m.group(3)}", html, count=1)
    INDEX_PATH.write_text(updated, encoding="utf-8")
    return True


def main():
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    README_PATH.write_text(build_readme(data), encoding="utf-8")
    synced = sync_index_fallback(data)
    print(f"[OK] README.md atualizado ({len(data['items'])} recursos).")
    if synced:
        print("[OK] Fallback JSON em index.html sincronizado.")


if __name__ == "__main__":
    main()
