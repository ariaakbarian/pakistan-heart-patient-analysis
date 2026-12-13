"""Command-line interface for running the exploratory pipeline."""
import argparse
from pathlib import Path


def cli():
    parser = argparse.ArgumentParser(
        description="Clean, normalize and explore the Pakistan cardiac dataset. No prediction models are trained."
    )
    parser.add_argument(
        "--input", type=Path,
        default=Path("data/raw/the-heart-failure-prediction-pakistan.csv"),
        help="Source CSV (default: data/raw/the-heart-failure-prediction-pakistan.csv).",
    )
    parser.add_argument(
        "--output", type=Path, default=Path("outputs/stage1"),
        help="Directory for reproducible outputs (default: outputs/stage1).",
    )
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(
            f"Dataset not found: {args.input}. Follow data/README.md to obtain it, "
            "or pass --input PATH."
        )
    from .pipeline import main

    main(args.input, args.output)


if __name__ == "__main__":
    cli()
