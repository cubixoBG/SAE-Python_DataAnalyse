"""Convertit LLCP2024.XPT en Parquet réduit et nettoyé.

Usage (depuis la racine du projet) :

    python scripts/prepare_data.py
    python scripts/prepare_data.py --entree chemin/LLCP2024.XPT \
        --sortie data/sortie.parquet
"""

import argparse
import logging
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from brfss.preparation import ErreurPreparation, PreparateurBRFSS  # noqa: E402

ENTREE_DEFAUT = RACINE / "Documents" / "dataset_brfss2024" / "LLCP2024.XPT"
SORTIE_DEFAUT = RACINE / "data" / "brfss2024_sante_mentale.parquet"


def main() -> int:
    """Point d'entrée en ligne de commande. Renvoie le code de sortie."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--entree", type=Path, default=ENTREE_DEFAUT)
    parser.add_argument("--sortie", type=Path, default=SORTIE_DEFAUT)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        PreparateurBRFSS().executer(args.entree, args.sortie)
    except ErreurPreparation as erreur:
        logging.error("%s", erreur)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
