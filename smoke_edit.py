"""End-to-end smoke tests for the prompt-driven image editor.

Runs a handful of free-form edit prompts against the real Gemini API and
reports pass/fail + latency. Outputs are saved under data/outputs/.
"""

import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=True)

from relight.containers import build_container  # noqa: E402
from relight.domain.models import EditRequest  # noqa: E402


CASES = [
    ("warm-sunset-left", "change the lighting to warm golden-hour sunset coming from the left"),
    ("beach-background", "replace the background with a beach at golden hour"),
    ("black-and-white", "make it black and white with cinematic contrast"),
]


def main(input_path: Path) -> int:
    image_bytes = input_path.read_bytes()
    container = build_container()
    service = container.edit_service()

    print(f"Input: {input_path} ({len(image_bytes)} bytes)")
    print(f"Model: {container.config.gemini_model()}")
    print()

    results = []
    for name, prompt in CASES:
        request = EditRequest(
            image_bytes=image_bytes,
            filename=input_path.name,
            prompt=prompt,
        )
        t0 = time.perf_counter()
        try:
            res = service.run(request)
            dt = time.perf_counter() - t0
            print(f"✓ {name:<24s}  {dt:6.2f}s  →  {res.output_path.name}")
            results.append((name, "ok", dt, res.output_path))
        except Exception as exc:
            dt = time.perf_counter() - t0
            print(f"✗ {name:<24s}  {dt:6.2f}s  !!  {type(exc).__name__}: {exc}")
            results.append((name, "fail", dt, str(exc)))

    passed = sum(1 for r in results if r[1] == "ok")
    print()
    print(f"Passed: {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: smoke_edit.py <image.png>")
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1])))
