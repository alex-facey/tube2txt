#  cleaner file that tidies the captions before there written so it works for every file type
import re

TAG = re.compile(r"\[[^\]]*\]|♪")


def clean_line(text):
    return " ".join(TAG.sub(" ", text).split())

def clean(snippets):
    result = []
    for snippet in snippets:
        text = clean_line(snippet["text"])
        if text:
            result.append({**snippet, "text": text})
    return result
