"""Загрузка открытых наборов рукописного русского текста.

Сначала показывает размер и условия, скачивает только после подтверждения.

Примеры:
    python data/scripts/download_datasets.py --list
    python data/scripts/download_datasets.py --name school_notebooks_ru          # покажет размер и спросит
    python data/scripts/download_datasets.py --name school_notebooks_ru --yes    # без вопроса

Данные кладутся в data/dataset/raw/<name>/ (папка в .gitignore, в git не попадает).
Перед использованием проверьте лицензию на странице набора и сошлитесь на авторов в ВКР.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # папка data/
RAW = ROOT / "dataset" / "raw"

# Наборы, доступные через Hugging Face. Лицензии проверять вручную по ссылке.
DATASETS = {
    "school_notebooks_ru": {
        "repo": "ai-forever/school_notebooks_RU",
        "url": "https://huggingface.co/datasets/ai-forever/school_notebooks_RU",
        "note": "Фото школьных тетрадей, разметка для детекции и OCR. В карточке: MIT.",
    },
}

# Наборы без автоматической загрузки: открыть страницу и скачать вручную.
MANUAL = {
    "hkr": {
        "url": "https://www.github.com/abdoelsayed2016/HKR_Dataset",
        "note": "Только некоммерческие исследования, нужна заявка на доступ.",
    },
    "cyrillic_handwriting": {
        "url": "https://zackpashkin.github.io/Cyrillic-Handwriting-Dataset",
        "note": "Лицензию и способ загрузки смотреть на странице набора.",
    },
    "school_essays_mendeley": {
        "url": "https://data.mendeley.com/datasets/vs44v8r3nf",
        "note": "Условия смотреть на странице набора.",
    },
}


def human(n: float) -> str:
    for unit in ("Б", "КБ", "МБ", "ГБ", "ТБ"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} ПБ"


def list_all() -> None:
    print("Автоматическая загрузка:")
    for k, v in DATASETS.items():
        print(f"  {k}: {v['url']}\n      {v['note']}")
    print("\nСкачать вручную:")
    for k, v in MANUAL.items():
        print(f"  {k}: {v['url']}\n      {v['note']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="показать известные наборы")
    ap.add_argument("--name", choices=sorted(DATASETS), help="какой набор скачать")
    ap.add_argument("--yes", action="store_true", help="не спрашивать подтверждение")
    args = ap.parse_args()

    if args.list or not args.name:
        list_all()
        return 0

    try:
        from huggingface_hub import HfApi, snapshot_download
    except ImportError:
        print("Установите зависимости: pip install -r data/requirements.txt")
        return 1

    info = DATASETS[args.name]
    api = HfApi()
    ds = api.dataset_info(info["repo"], files_metadata=True)
    files = ds.siblings or []
    total = sum((f.size or 0) for f in files)
    print(f"Набор: {info['repo']}")
    print(f"Источник: {info['url']}")
    print(f"Файлов: {len(files)}, общий размер: {human(total)}")
    print(f"Лицензия (по карточке): {getattr(ds.card_data, 'license', None) if ds.card_data else 'не указана'}")
    print(f"Куда: {RAW / args.name}")

    if not args.yes:
        if input("Скачать? [y/N] ").strip().lower() not in {"y", "д", "да"}:
            print("Отменено.")
            return 0

    target = RAW / args.name
    target.mkdir(parents=True, exist_ok=True)
    snapshot_download(repo_id=info["repo"], repo_type="dataset", local_dir=str(target))
    print("Готово. Дальше: python data/scripts/inspect_dataset.py", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
