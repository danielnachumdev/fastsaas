"""Unit tests for FileBuildId / EnvBuildId sources."""

from pathlib import Path

from fastsaas.build_id import EnvBuildId, FileBuildId


class TestFileBuildId:
    def test_reads_build_json(self, tmp_path: Path) -> None:
        build_file = tmp_path / "build.json"
        build_file.write_text('{"buildId": "abc123"}\n', encoding="utf-8")
        assert FileBuildId(build_file).current() == "abc123"

    def test_reloads_when_file_changes(self, tmp_path: Path) -> None:
        build_file = tmp_path / "build.json"
        build_file.write_text('{"buildId": "one"}', encoding="utf-8")
        source = FileBuildId(build_file)
        assert source.current() == "one"
        build_file.write_text('{"buildId": "two"}', encoding="utf-8")
        assert source.current() == "two"

    def test_missing_file_is_none(self, tmp_path: Path) -> None:
        assert FileBuildId(tmp_path / "absent.json").current() is None

    def test_unreadable_json_is_none(self, tmp_path: Path) -> None:
        build_file = tmp_path / "build.json"
        build_file.write_text("not json", encoding="utf-8")
        assert FileBuildId(build_file).current() is None

    def test_unsafe_id_is_none(self, tmp_path: Path) -> None:
        build_file = tmp_path / "build.json"
        build_file.write_text('{"buildId": "bad id!"}', encoding="utf-8")
        assert FileBuildId(build_file).current() is None


class TestEnvBuildId:
    def test_reads_env_var(self, monkeypatch) -> None:
        monkeypatch.setenv("MYAPP_BUILD_ID", "sha-123")
        assert EnvBuildId("MYAPP_BUILD_ID").current() == "sha-123"

    def test_falls_back_to_file(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.delenv("MYAPP_BUILD_ID", raising=False)
        build_file = tmp_path / "MYAPP_BUILD_ID"
        build_file.write_text(" file-sha \n", encoding="utf-8")
        assert EnvBuildId("MYAPP_BUILD_ID", file_path=build_file).current() == "file-sha"

    def test_absent_everywhere_is_none(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.delenv("MYAPP_BUILD_ID", raising=False)
        assert EnvBuildId("MYAPP_BUILD_ID", file_path=tmp_path / "absent").current() is None

    def test_unsafe_value_is_none(self, monkeypatch) -> None:
        monkeypatch.setenv("MYAPP_BUILD_ID", "bad id!")
        assert EnvBuildId("MYAPP_BUILD_ID").current() is None
