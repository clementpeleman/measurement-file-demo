"""A deliberately failing check, only to show that main refuses it. Never merge."""


def test_deliberately_failing_check():
    assert False, "This check fails on purpose to show the protection of main."
