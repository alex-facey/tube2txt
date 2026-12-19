import math

CHARACTERS_PER_TOKEN = 4

# about 4 characters to make one token, which is close enough and needs no paid service
def estimate(text):
    return math.ceil(len(text) / CHARACTERS_PER_TOKEN)
