from tube2txt.core import tokens


def test_about_four_characters_make_a_token():
    assert tokens.estimate("") == 0
    assert tokens.estimate("abcd") == 1
    assert tokens.estimate("abcde") == 2
