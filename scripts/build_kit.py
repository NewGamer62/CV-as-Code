"""
Script de compilation d'un kit de candidature dans candidatures/<slug>/
Génère le CV Typst et la Lettre de motivation sans polluer la racine.
"""

import sys
import os
import json
import yaml
import typst
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
CANDIDATURES_DIR = BASE_DIR / "candidatures"
TYPST_TEMPLATE = TEMPLATES_DIR / "cv.typ"


def build_candidature(slug: str):
    target_dir = CANDIDATURES_DIR / slug
    if not target_dir.exists():
        print(f"[ERREUR] Le dossier n'existe pas : {target_dir}")
        return False

    yaml_file = target_dir / "cv.yaml"
    if not yaml_file.exists():
        print(f"[ERREUR] cv.yaml introuvable dans {target_dir}")
        return False

    with open(yaml_file, "r", encoding="utf-8") as f:
        cv_data = yaml.safe_load(f)

    cv_data["github_projects"] = cv_data.get("custom_projects", [])
    photo_rel = cv_data.get("profile", {}).get("photo", "")
    cv_data["profile"]["has_photo"] = bool(photo_rel and (BASE_DIR / photo_rel).exists())

    # Export computed JSON inside target_dir
    computed_json = target_dir / "cv_computed.json"
    with open(computed_json, "w", encoding="utf-8") as f:
        json.dump(cv_data, f, ensure_ascii=False, indent=2)

    # Relative path from BASE_DIR for Typst
    rel_json_path = f"/{computed_json.relative_to(BASE_DIR).as_posix()}"
    output_cv_pdf = target_dir / "CV_Noa_Gaillard.pdf"

    # Compile CV
    try:
        typst.compile(
            str(TYPST_TEMPLATE),
            output=str(output_cv_pdf),
            root=str(BASE_DIR),
            sys_inputs={"data_file": rel_json_path}
        )
        print(f"[OK] CV généré : {output_cv_pdf}")
    except Exception as e:
        print(f"[ERREUR] Échec compilation CV : {e}")
        return False
    finally:
        computed_json.unlink(missing_ok=True)

    # Compile Lettre si elle existe
    lettre_typ = target_dir / "lettre.typ"
    if lettre_typ.exists():
        output_lettre_pdf = target_dir / "Lettre_Motivation_Noa_Gaillard.pdf"
        try:
            typst.compile(
                str(lettre_typ),
                output=str(output_lettre_pdf),
                root=str(BASE_DIR)
            )
            print(f"[OK] Lettre générée : {output_lettre_pdf}")
        except Exception as e:
            print(f"[ERREUR] Échec compilation Lettre : {e}")
            return False

    print(f"=== Kit pour '{slug}' compilé avec succès dans {target_dir} ===")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python build_kit.py <slug>")
        sys.exit(1)
    build_candidature(sys.argv[1])
