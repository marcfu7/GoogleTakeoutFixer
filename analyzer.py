from pathlib import Path


def run_analyze(root_path):
    root = Path(root_path)

    print("Google Photos Takeout Analysis")
    print("==============================")
    print()
    print(f"Root: {root}")
    print()
    print("Analyze Mode")
    print("------------")
    print("Basic analyzer module connected.")