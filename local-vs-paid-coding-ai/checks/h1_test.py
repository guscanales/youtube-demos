"""Hidden check for H1: regression test from the real fix, Textualize/rich PR #3938 (issue #3838)."""
from rich.console import Console


def test_soft_wrap_styled() -> None:
    console = Console(color_system="standard", width=80, force_terminal=True)
    with console.capture() as capture:
        console.print("soft wrap is on", style="blue on white", soft_wrap=True)
        console.print("Next line")
    assert capture.get() == "\x1b[34;47msoft wrap is on\x1b[0m\nNext line\n"
