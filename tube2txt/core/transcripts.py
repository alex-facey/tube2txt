from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled


# so the runner can tell a caption error appart from other errors and put it in the right lsit at the end
class NoCaptions(Exception):
    pass


def to_text(snippets):
    lines = [snippet["text"].replace("\n", " ").strip() for snippet in snippets]
    return "\n".join(line for line in lines if line)

# these are the two that tell us that captions/the transcript wil be unaavailable
def get_transcript(video_id):
    try:
        fetched = YouTubeTranscriptApi().fetch(video_id)
    except (TranscriptsDisabled, NoTranscriptFound) as error:
        raise NoCaptions(video_id) from error
    return [
        {"text": snippet.text, "start": snippet.start, "duration": snippet.duration}
        for snippet in fetched
    ]
