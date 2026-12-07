#!/usr/bin/env python3
"""测试 copy_directory 的大小写不敏感合并行为"""

from pathlib import Path

import pytest

from lyra.utils import copy_directory


def _write(path: Path, content: bytes = b"x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def _is_case_insensitive_fs(tmp_path: Path) -> bool:
    probe = tmp_path / "CaseProbe"
    probe.write_bytes(b"")
    try:
        return (tmp_path / "caseprobe").exists()
    finally:
        probe.unlink()


def test_case_insensitive_overwrites_file(tmp_path: Path):
    """后写的仅大小写不同文件应覆盖前者，只保留一份"""
    src1 = tmp_path / "src1"
    src2 = tmp_path / "src2"
    dest = tmp_path / "dest"

    _write(src1 / "img" / "hair" / "Shoulder.png", b"old")
    _write(src2 / "img" / "hair" / "shoulder.png", b"new")

    copy_directory(src1, dest, case_insensitive=True)
    copy_directory(src2, dest, case_insensitive=True)

    hair_dir = dest / "img" / "hair"
    assert sorted(p.name for p in hair_dir.iterdir()) == ["shoulder.png"]
    assert (hair_dir / "shoulder.png").read_bytes() == b"new"


def test_case_insensitive_merges_directories(tmp_path: Path):
    """仅大小写不同的目录应合并为同一个目录"""
    src1 = tmp_path / "src1"
    src2 = tmp_path / "src2"
    dest = tmp_path / "dest"

    _write(src1 / "img" / "Clothes" / "a.png")
    _write(src2 / "img" / "clothes" / "b.png")

    copy_directory(src1, dest, case_insensitive=True)
    copy_directory(src2, dest, case_insensitive=True)

    dirs = [p for p in (dest / "img").iterdir() if p.is_dir()]
    assert len(dirs) == 1
    assert sorted(p.name for p in dirs[0].iterdir()) == ["a.png", "b.png"]


def test_file_replaced_by_directory(tmp_path: Path):
    """目标为文件而源为同名目录时，应删除文件并写入目录"""
    src1 = tmp_path / "src1"
    src2 = tmp_path / "src2"
    dest = tmp_path / "dest"

    _write(src1 / "img" / "foo", b"file")
    _write(src2 / "img" / "foo" / "bar.png", b"dir")

    copy_directory(src1, dest, case_insensitive=True)
    copy_directory(src2, dest, case_insensitive=True)

    assert (dest / "img" / "foo").is_dir()
    assert (dest / "img" / "foo" / "bar.png").read_bytes() == b"dir"


def test_directory_replaced_by_file(tmp_path: Path):
    """目标为目录而源为同名文件时，应删除目录并写入文件"""
    src1 = tmp_path / "src1"
    src2 = tmp_path / "src2"
    dest = tmp_path / "dest"

    _write(src1 / "img" / "foo" / "bar.png")
    _write(src2 / "img" / "foo", b"file")

    copy_directory(src1, dest, case_insensitive=True)
    copy_directory(src2, dest, case_insensitive=True)

    assert (dest / "img" / "foo").is_file()
    assert (dest / "img" / "foo").read_bytes() == b"file"


def test_default_keeps_both_cases(tmp_path: Path):
    """未启用 case_insensitive 时保持原有行为"""
    if _is_case_insensitive_fs(tmp_path):
        pytest.skip("当前文件系统大小写不敏感")

    src1 = tmp_path / "src1"
    src2 = tmp_path / "src2"
    dest = tmp_path / "dest"

    _write(src1 / "img" / "Shoulder.png", b"old")
    _write(src2 / "img" / "shoulder.png", b"new")

    copy_directory(src1, dest)
    copy_directory(src2, dest)

    hair_dir = dest / "img"
    assert sorted(p.name for p in hair_dir.iterdir()) == [
        "Shoulder.png",
        "shoulder.png",
    ]
