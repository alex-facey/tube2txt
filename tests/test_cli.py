from pathlib import Path
from xml.etree import ElementTree

import pytest

from tube2txt import cli

SPACE = "{http://schemas.microsoft.com/windows/2004/02/mit/task}"


@pytest.fixture
def calls(monkeypatch):
    seen = []
    monkeypatch.setattr(cli, "schtasks", lambda *arguments: seen.append(arguments) or True)
    return seen


def parse(xml):
    task = ElementTree.fromstring(xml.encode("utf-16"))
    return [task.find(f".//{SPACE}{tag}").text for tag in ("Command", "Arguments", "WorkingDirectory")]


def test_task_runs_the_check_from_the_project_folder(monkeypatch):
    monkeypatch.setattr(cli.sys, "executable", "C:/a & b/python.exe")
    assert parse(cli.task_xml()) == [str(Path("C:/a & b/pythonw.exe")), "-m tube2txt.cli", str(cli.ROOT)]


def test_the_exe_runs_itself_with_check(monkeypatch):
    monkeypatch.setattr(cli.sys, "frozen", True, raising=False)
    monkeypatch.setattr(cli.sys, "executable", "C:/a & b/Tube2Txt.exe")
    assert parse(cli.task_xml()) == [str(Path("C:/a & b/Tube2Txt.exe")), "--check", str(Path("C:/a & b"))]


def test_turning_daily_on_and_off(calls):
    assert cli.set_daily(True) is True
    assert cli.set_daily(False) is True
    assert [call[0] for call in calls] == ["/Create", "/Delete"]
    assert all(cli.TASK_NAME in call for call in calls)


@pytest.mark.parametrize("folder, channels, expected", [("C:/out", [1], 1), ("", [1], 0), ("C:/out", [], 0)])
def test_main_checks_only_when_there_is_something_to_do(monkeypatch, folder, channels, expected):
    checks = []
    monkeypatch.setattr(cli.settings, "load", lambda: {"folder": folder})
    monkeypatch.setattr(cli.watcher, "load", lambda: {"channels": channels})
    monkeypatch.setattr(cli.watcher, "check", lambda *arguments: checks.append(arguments))
    assert cli.main() == 0
    assert len(checks) == expected


def test_main_reports_a_folder_problem(monkeypatch):
    def cannot_write(*arguments):
        raise PermissionError("denied")

    monkeypatch.setattr(cli.settings, "load", lambda: {"folder": "C:/out"})
    monkeypatch.setattr(cli.watcher, "load", lambda: {"channels": [1]})
    monkeypatch.setattr(cli.watcher, "check", cannot_write)
    assert cli.main() == 1
