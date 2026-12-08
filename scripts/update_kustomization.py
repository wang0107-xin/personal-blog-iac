#!/usr/bin/env python3
"""Update image names and tags in deploy/kustomization.yaml without PyYAML."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def update_image_block(lines: list[str], name: str, reference: str) -> list[str]:
    image_name, image_tag = reference.rsplit(":", 1)
    in_images = False
    in_target = False
    found = False

    for index, line in enumerate(lines):
        if line.strip() == "images:":
            in_images = True
            continue
        if in_images and line.startswith("  - name: "):
            in_target = line.strip() == f"- name: {name}"
            found = found or in_target
            continue
        if in_target and line.startswith("    newName:"):
            lines[index] = f"    newName: {image_name}\n"
        elif in_target and line.startswith("    newTag:"):
            lines[index] = f"    newTag: {image_tag}\n"

    if not found:
        raise SystemExit(f"Image block not found: {name}")

    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="deploy/kustomization.yaml")
    parser.add_argument(
        "--image",
        action="append",
        required=True,
        help="NAME=FULL_IMAGE_REFERENCE, for example blog-backend=ghcr.io/acme/blog-backend:sha",
    )
    args = parser.parse_args()

    path = Path(args.file)
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)

    for assignment in args.image:
        if "=" not in assignment:
            raise SystemExit(f"Invalid image assignment: {assignment}")
        name, reference = assignment.split("=", 1)
        if not re.fullmatch(r"[a-z0-9][a-z0-9._/-]*", name):
            raise SystemExit(f"Invalid image name: {name}")
        lines = update_image_block(lines, name, reference)

    path.write_text("".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
