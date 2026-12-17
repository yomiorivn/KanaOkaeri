import glob
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_GLOB = str(ROOT / "translation" / "json" / "*.json")
MANUAL_PATH = ROOT / "api" / "etapas_manuais.json"
OUTPUT_PATH = ROOT / "api" / "progresso.json"


def main() -> None:
    total = 0
    translated = 0

    for file_path in sorted(glob.glob(JSON_GLOB)):
        with open(file_path, "r", encoding="utf-8") as f:
            entries = json.load(f)
        for item in entries:
            orig = (item.get("original") or "").strip()
            trans = (item.get("translation") or "").strip()
            if not orig:
                continue
            total += 1
            if trans:
                translated += 1

    pct_textos = round((translated / total) * 100) if total else 0

    manual = {"graficos": 0, "revisao": 10}
    if MANUAL_PATH.exists():
        with open(MANUAL_PATH, "r", encoding="utf-8") as f:
            manual.update(json.load(f))

    pct_graficos = int(manual.get("graficos", 0))
    pct_revisao = int(manual.get("revisao", 10))
    progresso_geral = round((pct_textos + pct_graficos + pct_revisao) / 3)

    payload = {
        "projeto": "Kana ~Okaeri~",
        "atualizado_em": date.today().isoformat(),
        "total_linhas": total,
        "linhas_traduzidas": translated,
        "etapas": {
            "textos": pct_textos,
            "graficos": pct_graficos,
            "revisao": pct_revisao,
        },
        "progresso_geral": progresso_geral,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(
        f"Progresso gerado: textos={pct_textos}% ({translated}/{total}), "
        f"graficos={pct_graficos}%, revisao={pct_revisao}%"
    )


if __name__ == "__main__":
    main()
