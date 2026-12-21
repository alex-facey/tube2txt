# the version with no window it does ne check and closes so nothing stays running
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

from tube2txt.core import settings, watcher

TASK_NAME = "Tube2Txt daily check"
SCHTASKS = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "schtasks.exe"
ROOT = Path(__file__).resolve().parent.parent

TASK_XML = """<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{day}T12:00:00</StartBoundary>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
  </Settings>
  <Actions>
    <Exec>
      <Command>{command}</Command>
      <Arguments>{arguments}</Arguments>
      <WorkingDirectory>{folder}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


def task_xml():
    # frozen tells the exe and the python version apart so the task gets right command
    if getattr(sys, "frozen", False):
        command, arguments, folder = Path(sys.executable), "--check", Path(sys.executable).parent
    else:
        command, arguments, folder = Path(sys.executable).with_name("pythonw.exe"), "-m tube2txt.cli", ROOT
    return TASK_XML.format(day=date.today().isoformat(), command=escape(str(command)), arguments=arguments, folder=escape(str(folder)))


def schtasks(*arguments):
    result = subprocess.run([str(SCHTASKS), *arguments], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    return result.returncode == 0


def daily_is_on():
    return schtasks("/Query", "/TN", TASK_NAME)

# adds or removes the iwndows taks, widnows does the waiting so the app doesnt have to stay open
def set_daily(on):
    if not on:
        return schtasks("/Delete", "/TN", TASK_NAME, "/F")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "task.xml"
        path.write_text(task_xml(), encoding="utf-16")
        return schtasks("/Create", "/TN", TASK_NAME, "/XML", str(path), "/F")


def main():
    saved = settings.load()
    if not saved["folder"] or not watcher.load()["channels"]:
        return 0
    try:
        watcher.check(saved["folder"], settings.clean_options(saved))
    except OSError:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
