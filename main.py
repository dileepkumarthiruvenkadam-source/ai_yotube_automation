import argparse
from src.config import Config
from src.pipeline import run_pipeline

def parse_args():
    parser = argparse.ArgumentParser(description="AI YouTube Generator")
    parser.add_argument("topic", type=str, help="Video topic")
    parser.add_argument("--minutes", type=int, default=7)
    return parser.parse_args()

def main():
    args = parse_args()
    cfg = Config()
    cfg.ensure_dirs()
    run_pipeline(args.topic, args.minutes, cfg)

if __name__ == "__main__":
    main()
