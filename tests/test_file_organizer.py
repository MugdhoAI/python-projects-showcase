from pathlib import Path

import pytest

from file_organizer import get_category, main, organize_directory, unique_destination


def make_files(root: Path, names: list[str]) -> None:
    for name in names:
        (root / name).write_text("x", encoding="utf-8")


def test_get_category_by_extension():
    assert get_category(Path("photo.JPG")) == "Images"
    assert get_category(Path("notes.pdf")) == "Documents"
    assert get_category(Path("song.mp3")) == "Audio"
    assert get_category(Path("clip.mkv")) == "Video"
    assert get_category(Path("backup.zip")) == "Archives"
    assert get_category(Path("app.py")) == "Code"
    assert get_category(Path("mystery.xyz")) == "Other"
    assert get_category(Path("no_extension")) == "Other"
    assert get_category(Path("sheet.xlsx")) == "Documents"
    assert get_category(Path("data.csv")) == "Documents"
    assert get_category(Path("book.epub")) == "Documents"
    assert get_category(Path("scan.tiff")) == "Images"
    assert get_category(Path("icon.ico")) == "Images"
    assert get_category(Path("voice.aac")) == "Audio"
    assert get_category(Path("movie.flv")) == "Video"
    assert get_category(Path("photo.avif")) == "Images"
    assert get_category(Path("voice.opus")) == "Audio"
    assert get_category(Path("clip.m4v")) == "Video"
    assert get_category(Path("backup.zst")) == "Archives"
    assert get_category(Path("main.rs")) == "Code"
    assert get_category(Path("main.go")) == "Code"
    assert get_category(Path("setup.sh")) == "Code"


def test_organize_moves_files_into_categories(tmp_path):
    make_files(tmp_path, ["a.png", "b.txt", "c.mp3", "d.bin"])
    moves = organize_directory(tmp_path)
    assert len(moves) == 4
    assert (tmp_path / "Images" / "a.png").is_file()
    assert (tmp_path / "Documents" / "b.txt").is_file()
    assert (tmp_path / "Audio" / "c.mp3").is_file()
    assert (tmp_path / "Other" / "d.bin").is_file()


def test_hidden_files_are_skipped_by_default(tmp_path):
    make_files(tmp_path, [".env", "a.png"])
    moves = organize_directory(tmp_path)
    assert len(moves) == 1
    assert (tmp_path / ".env").is_file()
    assert (tmp_path / "Images" / "a.png").is_file()


def test_include_hidden_organizes_hidden_files(tmp_path):
    make_files(tmp_path, [".env", "a.png"])
    moves = organize_directory(tmp_path, include_hidden=True)
    assert len(moves) == 2
    assert (tmp_path / "Other" / ".env").is_file()
    assert (tmp_path / "Images" / "a.png").is_file()


def test_cli_include_hidden_flag(tmp_path, capsys):
    make_files(tmp_path, [".env"])
    assert main([str(tmp_path), "--include-hidden"]) == 0
    assert (tmp_path / "Other" / ".env").is_file()
    assert "1 file(s) organized" in capsys.readouterr().out


def test_dry_run_changes_nothing(tmp_path):
    make_files(tmp_path, ["a.png"])
    moves = organize_directory(tmp_path, dry_run=True)
    assert len(moves) == 1
    assert (tmp_path / "a.png").is_file()
    assert not (tmp_path / "Images").exists()


def test_subdirectories_are_left_alone(tmp_path):
    (tmp_path / "keep").mkdir()
    (tmp_path / "keep" / "inner.txt").write_text("x", encoding="utf-8")
    make_files(tmp_path, ["top.txt"])
    organize_directory(tmp_path)
    assert (tmp_path / "keep" / "inner.txt").is_file()
    assert (tmp_path / "Documents" / "top.txt").is_file()


def test_existing_files_are_never_overwritten(tmp_path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Images" / "a.png").write_text("original", encoding="utf-8")
    make_files(tmp_path, ["a.png"])
    organize_directory(tmp_path)
    assert (tmp_path / "Images" / "a.png").read_text(encoding="utf-8") == "original"
    assert (tmp_path / "Images" / "a_1.png").is_file()


def test_unique_destination_suffixes():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "f.txt"
        assert unique_destination(target) == target
        target.write_text("x", encoding="utf-8")
        assert unique_destination(target) == Path(tmp) / "f_1.txt"


def test_missing_directory_rejected(tmp_path):
    with pytest.raises(NotADirectoryError):
        organize_directory(tmp_path / "does-not-exist")


def test_recursive_removes_directories_left_empty(tmp_path):
    (tmp_path / "nested" / "deep").mkdir(parents=True)
    (tmp_path / "nested" / "photo.png").write_text("x", encoding="utf-8")
    (tmp_path / "nested" / "deep" / "notes.txt").write_text("x", encoding="utf-8")
    organize_directory(tmp_path, recursive=True)
    assert not (tmp_path / "nested").exists()
    assert (tmp_path / "Images" / "photo.png").is_file()
    assert (tmp_path / "Documents" / "notes.txt").is_file()


def test_recursive_keeps_directories_that_still_hold_files(tmp_path):
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "photo.png").write_text("x", encoding="utf-8")
    (tmp_path / "nested" / ".keep").write_text("x", encoding="utf-8")
    organize_directory(tmp_path, recursive=True)
    assert (tmp_path / "nested").is_dir()
    assert (tmp_path / "nested" / ".keep").is_file()
    assert (tmp_path / "Images" / "photo.png").is_file()


def test_dry_run_keeps_empty_directories(tmp_path):
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "photo.png").write_text("x", encoding="utf-8")
    organize_directory(tmp_path, dry_run=True, recursive=True)
    assert (tmp_path / "nested" / "photo.png").is_file()


def test_recursive_skips_hidden_directories(tmp_path):
    (tmp_path / ".git" / "hooks").mkdir(parents=True)
    (tmp_path / ".git" / "config").write_text("x", encoding="utf-8")
    (tmp_path / ".git" / "hooks" / "pre-commit").write_text("x", encoding="utf-8")
    make_files(tmp_path, ["top.png"])
    moves = organize_directory(tmp_path, recursive=True)
    assert len(moves) == 1
    assert (tmp_path / ".git" / "config").is_file()
    assert (tmp_path / ".git" / "hooks" / "pre-commit").is_file()
    assert (tmp_path / "Images" / "top.png").is_file()


def test_recursive_include_hidden_enters_hidden_directories(tmp_path):
    (tmp_path / ".config").mkdir()
    (tmp_path / ".config" / "notes.txt").write_text("x", encoding="utf-8")
    moves = organize_directory(tmp_path, recursive=True, include_hidden=True)
    assert len(moves) == 1
    assert (tmp_path / "Documents" / "notes.txt").is_file()


def test_recursive_organizes_nested_files(tmp_path):
    (tmp_path / "nested" / "deep").mkdir(parents=True)
    (tmp_path / "nested" / "photo.png").write_text("x", encoding="utf-8")
    (tmp_path / "nested" / "deep" / "notes.txt").write_text("x", encoding="utf-8")
    make_files(tmp_path, ["top.mp3"])
    moves = organize_directory(tmp_path, recursive=True)
    assert len(moves) == 3
    assert (tmp_path / "Images" / "photo.png").is_file()
    assert (tmp_path / "Documents" / "notes.txt").is_file()
    assert (tmp_path / "Audio" / "top.mp3").is_file()


def test_recursive_leaves_already_organized_files(tmp_path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Images" / "done.png").write_text("x", encoding="utf-8")
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "new.png").write_text("x", encoding="utf-8")
    moves = organize_directory(tmp_path, recursive=True)
    assert len(moves) == 1
    assert (tmp_path / "Images" / "done.png").is_file()
    assert (tmp_path / "Images" / "new.png").is_file()


def test_recursive_resorts_files_in_the_wrong_category(tmp_path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Images" / "notes.txt").write_text("x", encoding="utf-8")
    (tmp_path / "Images" / "done.png").write_text("x", encoding="utf-8")
    moves = organize_directory(tmp_path, recursive=True)
    assert len(moves) == 1
    assert (tmp_path / "Documents" / "notes.txt").is_file()
    assert (tmp_path / "Images" / "done.png").is_file()


def test_recursive_keeps_same_named_files_from_different_folders(tmp_path):
    (tmp_path / "one").mkdir()
    (tmp_path / "two").mkdir()
    (tmp_path / "one" / "notes.txt").write_text("one", encoding="utf-8")
    (tmp_path / "two" / "notes.txt").write_text("two", encoding="utf-8")
    organize_directory(tmp_path, recursive=True)
    assert (tmp_path / "Documents" / "notes.txt").is_file()
    assert (tmp_path / "Documents" / "notes_1.txt").is_file()
    contents = {
        (tmp_path / "Documents" / "notes.txt").read_text(encoding="utf-8"),
        (tmp_path / "Documents" / "notes_1.txt").read_text(encoding="utf-8"),
    }
    assert contents == {"one", "two"}


def test_recursive_case_only_name_clash_gets_a_suffix(tmp_path):
    (tmp_path / "one").mkdir()
    (tmp_path / "two").mkdir()
    (tmp_path / "one" / "Notes.txt").write_text("one", encoding="utf-8")
    (tmp_path / "two" / "notes.txt").write_text("two", encoding="utf-8")
    organize_directory(tmp_path, recursive=True)
    names = sorted(path.name for path in (tmp_path / "Documents").iterdir())
    assert names == ["Notes.txt", "notes_1.txt"]


def test_cli_prints_per_category_summary(tmp_path, capsys):
    make_files(tmp_path, ["a.png", "b.png", "c.txt"])
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Images: 2 file(s)" in out
    assert "Documents: 1 file(s)" in out
    assert "3 file(s) organized" in out


def test_cli_dry_run_summary_says_planned(tmp_path, capsys):
    make_files(tmp_path, ["a.png"])
    assert main([str(tmp_path), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "Images: 1 file(s)" in out
    assert "1 file(s) planned" in out
    assert (tmp_path / "a.png").is_file()


def test_cli_organizes_end_to_end(tmp_path, capsys):
    make_files(tmp_path, ["a.png", "b.txt"])
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "moved: a.png -> Images/a.png" in out
    assert "moved: b.txt -> Documents/b.txt" in out
    assert (tmp_path / "Images" / "a.png").is_file()
    assert (tmp_path / "Documents" / "b.txt").is_file()


def test_cli_missing_directory_returns_error(tmp_path, capsys):
    assert main([str(tmp_path / "does-not-exist")]) == 2
    assert "error:" in capsys.readouterr().err


def test_cli_move_failure_returns_error(tmp_path, monkeypatch, capsys):
    import file_organizer

    def fail(*args, **kwargs):
        raise PermissionError("permission denied")

    monkeypatch.setattr(file_organizer, "organize_directory", fail)
    assert main([str(tmp_path)]) == 2
    assert "error: permission denied" in capsys.readouterr().err


def test_recursive_dry_run_changes_nothing(tmp_path):
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "photo.png").write_text("x", encoding="utf-8")
    moves = organize_directory(tmp_path, dry_run=True, recursive=True)
    assert len(moves) == 1
    assert (tmp_path / "nested" / "photo.png").is_file()
    assert not (tmp_path / "Images").exists()
