from pathlib import Path

import pytest

from app.services import agent_lookup

NPM_SHIM = """@ECHO off
GOTO start
:find_dp0
SET dp0=%~dp0
EXIT /b
:start
SETLOCAL
CALL :find_dp0

IF EXIST "%dp0%\\node.exe" (
  SET "_prog=%dp0%\\node.exe"
) ELSE (
  SET "_prog=node"
  SET PATHEXT=%PATHEXT:;.JS;=;%
)

endLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\\node_modules\\@openai\\codex\\bin\\codex.js" %*
"""
EXE_SHIM = '@ECHO off\r\n"%~dp0\\..\\tool\\agent.exe" %*\r\n'
ODD_SHIM = "@ECHO off\r\ncall something-else %*\r\n"


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, "utf-8")
    return path


def test_an_npm_shim_runs_its_script_with_the_node_beside_it(tmp_path):
    shim = write(tmp_path / "npm" / "codex.cmd", NPM_SHIM)
    node = write(tmp_path / "npm" / "node.exe")
    script = write(tmp_path / "npm" / "node_modules" / "@openai" / "codex" / "bin" / "codex.js")
    argv = agent_lookup.start_argv([str(shim), "--", "a & b"], {"COMSPEC": "cmd.exe", "PATH": ""}, "win32")
    assert argv == [str(node), str(script), "--", "a & b"]


def test_an_npm_shim_without_node_beside_it_uses_the_node_on_path(tmp_path):
    shim = write(tmp_path / "npm" / "codex.cmd", NPM_SHIM)
    script = write(tmp_path / "npm" / "node_modules" / "@openai" / "codex" / "bin" / "codex.js")
    node = write(tmp_path / "nodejs" / "node.exe")
    node.chmod(0o755)
    argv = agent_lookup.start_argv([str(shim), "--version"], {"PATH": str(node.parent)}, "win32")
    assert argv == [str(node), str(script), "--version"]


def test_a_shim_that_names_a_program_runs_that_program(tmp_path):
    shim = write(tmp_path / "bin" / "agent.cmd", EXE_SHIM)
    exe = write(tmp_path / "tool" / "agent.exe")
    assert agent_lookup.start_argv([str(shim), "x"], {}, "win32") == [str(exe), "x"]


@pytest.mark.parametrize("word", ["line\nbreak", "tab\there\x07", "100%", "%PATH%", 'say "hi"', "a&b", "a|b", "a>b", "a<b", "a^b", "(a)", "a!b", "nul\x00", "del\x7f", "a)b"])
def test_the_command_interpreter_is_not_given_words_it_would_read_as_more_than_text(tmp_path, word):
    shim = write(tmp_path / "odd.cmd", ODD_SHIM)
    with pytest.raises(agent_lookup.UnsafeCommand):
        agent_lookup.start_argv([str(shim), word], {"COMSPEC": "cmd.exe"}, "win32")


@pytest.mark.parametrize("word", ["fix a & b (now)", "a | b", "say ^ hi", "wow !", "two > one"])
def test_a_word_with_a_space_is_still_refused_when_it_carries_a_special_character(tmp_path, word):
    shim = write(tmp_path / "my tools" / "odd.cmd", ODD_SHIM)
    with pytest.raises(agent_lookup.UnsafeCommand):
        agent_lookup.start_argv([str(shim), word], {"COMSPEC": "cmd.exe"}, "win32")


def test_a_refusal_names_the_characters_and_suggests_stdin_or_a_file(tmp_path):
    shim = write(tmp_path / "odd.cmd", ODD_SHIM)
    with pytest.raises(agent_lookup.UnsafeCommand) as refused:
        agent_lookup.start_argv([str(shim), "--", "a long prompt & more"], {"COMSPEC": "cmd.exe"}, "win32")
    message = str(refused.value)
    assert "stdin or a file" in message and "& | < > ^ ( ) ! %" in message


def test_the_shim_path_itself_is_checked_too(tmp_path):
    shim = write(tmp_path / "100%" / "odd.cmd", ODD_SHIM)
    with pytest.raises(agent_lookup.UnsafeCommand):
        agent_lookup.start_argv([str(shim), "--version"], {"COMSPEC": "cmd.exe"}, "win32")


def test_an_npm_shim_never_goes_through_the_command_interpreter_whatever_the_words(tmp_path):
    shim = write(tmp_path / "npm" / "codex.cmd", NPM_SHIM)
    write(tmp_path / "npm" / "node.exe")
    write(tmp_path / "npm" / "node_modules" / "@openai" / "codex" / "bin" / "codex.js")
    words = ["%PATH%", 'say "hi"', "a|b", "x\ny", "(a) ^ !b"]
    argv = agent_lookup.start_argv([str(shim), *words], {"COMSPEC": "cmd.exe", "PATH": ""}, "win32")
    assert "cmd.exe" not in argv and "/c" not in argv and argv[2:] == words


def test_plain_words_still_reach_the_command_interpreter(tmp_path):
    shim = write(tmp_path / "my tools" / "odd.cmd", ODD_SHIM)
    words = [str(shim), "--version", "fix the totals", "", "a=b,c;d"]
    assert agent_lookup.start_argv(words, {"COMSPEC": "cmd.exe"}, "win32") == ["cmd.exe", "/c", *words]


@pytest.mark.parametrize("ending", [".cmd.", ".CMD", ".bat . ", ".Bat.."])
def test_a_shim_name_with_trailing_dots_or_spaces_is_still_a_shim(tmp_path, ending):
    shim = write(tmp_path / f"odd{ending}", ODD_SHIM)
    with pytest.raises(agent_lookup.UnsafeCommand):
        agent_lookup.start_argv([str(shim), "a&b"], {"COMSPEC": "cmd.exe"}, "win32")


def test_a_refused_command_is_a_start_error_so_a_check_reports_it_broken(tmp_path):
    shim = write(tmp_path / "a&b" / "odd.cmd", ODD_SHIM)
    assert issubclass(agent_lookup.UnsafeCommand, OSError)
    found = agent_lookup.Found(program="codex", title="Codex", path=str(shim), state="runs")
    agent_lookup.check(found, {"COMSPEC": "cmd.exe"}, 5, True, "win32")
    assert found.state == "broken" and "command interpreter" in found.error


def test_a_program_file_is_started_directly_on_windows():
    assert agent_lookup.start_argv(["C:\\tools\\claude.exe", "a&b%"], {}, "win32") == ["C:\\tools\\claude.exe", "a&b%"]
