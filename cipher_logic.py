ALPHABET = '*80`qNa%h9jF1~z,yu_P4-wQ]$/Es|[xWV?Z GSltUJ!)5dR+XBIT#L7McDkY:e^v}KA<6.2\'m(\\@on;>C3=f&"giOprbH{'


def transform(message: str, shift: int) -> str:
    """Apply a Caesar-style shift using the custom 95-character alphabet."""
    alphabet_length = len(ALPHABET)
    result = []

    for letter in message:
        index = ALPHABET.find(letter)
        if index == -1:
            result.append(letter)
        else:
            result.append(ALPHABET[(index + shift) % alphabet_length])

    return ''.join(result)


def encrypt(message: str, shift: int) -> str:
    return transform(message, shift)


def decrypt(message: str, shift: int) -> str:
    return transform(message, -shift)


def shifted_alphabet(shift: int) -> list[tuple[str, str]]:
    return [
        (letter, ALPHABET[(index + shift) % len(ALPHABET)])
        for index, letter in enumerate(ALPHABET)
    ]


def analyze(message: str) -> list[tuple[int, str, int]]:
    """Return likely decryptions ranked by a simple language-frequency score."""
    clues = (
        ' the ', ' and ', ' is ', ' to ', ' in ', ' it ', ' you ',
        ' that ', ' of ', ' for ', ' are ', ' with ', ' on ', ' have ',
        ' this ', 'hello', 'world', 'secret', 'password', 'message',
        'what', 'when', 'where', 'good', 'time', 'today', 'tomorrow',
    )
    candidates = []

    for shift in range(len(ALPHABET)):
        candidate = decrypt(message, shift).lower()
        score = sum(candidate.count(word) * 10 for word in clues)
        score += (
            candidate.count(' ')
            + candidate.count('e')
            + candidate.count('t')
            + candidate.count('a')
            + candidate.count('o')
            + candidate.count('i')
        )
        candidates.append((shift, candidate, score))

    return sorted(candidates, key=lambda item: item[2], reverse=True)
