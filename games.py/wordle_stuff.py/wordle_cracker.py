import os
from collections import Counter

from wordle_game import score_guess, valid_guesses
from wordle_storage import (
    REJECTED_WORDS_FILE,
    load_rejected_words,
    remember_rejected_word,
    sync_rejected_words,
)

WORD_LENGTH = 5
MAX_GUESSES = 6
REPEAT_SUPPORT_THRESHOLD = 0.7
OPENING_GUESSES = ("raise", "slate", "crane", "trace", "stare", "crate")
STATE_TO_CODE = {"correct": "g", "present": "y", "absent": "b"}


def feedback_code(guess: str, answer: str) -> str:
    return "".join(STATE_TO_CODE[state] for state in score_guess(guess, answer))


def rank_guess(
    guess: str, letter_frequency: Counter, position_frequency: list[Counter]
) -> int:
    return sum(letter_frequency[letter] for letter in set(guess)) + sum(
        position_frequency[position][letter]
        for position, letter in enumerate(guess)
    )


def repeated_letter_support(guess: str, candidates: set[str]) -> float:
    repeated_letters = {
        letter: count
        for letter, count in Counter(guess).items()
        if count > 1
    }
    if not repeated_letters:
        return 1.0
    return min(
        sum(answer.count(letter) >= count for answer in candidates) / len(candidates)
        for letter, count in repeated_letters.items()
    )


def choose_guess(
    candidates: set[str],
    used_guesses: set[str],
    guess_bank: set[str] | None = None,
) -> str | None:
    if guess_bank is None:
        guess_bank = valid_guesses
    candidates.intersection_update(guess_bank)
    if not candidates:
        return None
    if len(candidates) == 1 and next(iter(candidates)) not in used_guesses:
        return next(iter(candidates))

    letter_frequency = Counter(
        letter for word in candidates for letter in set(word)
    )
    position_frequency = [
        Counter(word[position] for word in candidates)
        for position in range(WORD_LENGTH)
    ]
    rank = lambda word: rank_guess(word, letter_frequency, position_frequency)

    if not used_guesses:
        possible_guesses = {word for word in OPENING_GUESSES if word in guess_bank}
    else:
        first_candidate = next(iter(candidates))
        green_positions = {
            position: first_candidate[position]
            for position in range(WORD_LENGTH)
            if all(word[position] == first_candidate[position] for word in candidates)
        }
        required_counts = {
            letter: min(word.count(letter) for word in candidates)
            for letter in "abcdefghijklmnopqrstuvwxyz"
        }
        required_counts = {
            letter: count for letter, count in required_counts.items() if count > 0
        }
        ranked_candidates = sorted(
            candidates & (guess_bank - used_guesses),
            key=rank,
            reverse=True,
        )
        possible_guesses = set(ranked_candidates[:80])
        unique_candidates = [
            word for word in ranked_candidates if len(set(word)) == WORD_LENGTH
        ]
        possible_guesses.update(unique_candidates[:80])
        unique_probes = [
            word
            for word in guess_bank - used_guesses
            if len(set(word)) == WORD_LENGTH
            and all(
                word[position] == letter
                for position, letter in green_positions.items()
            )
            and all(
                word.count(letter) >= count
                for letter, count in required_counts.items()
            )
        ]
        possible_guesses.update(
            sorted(unique_probes, key=rank, reverse=True)[:80]
        )
        if len(candidates) <= 80:
            possible_guesses.update(candidates & (guess_bank - used_guesses))

    supported_guesses = {
        guess
        for guess in possible_guesses
        if repeated_letter_support(guess, candidates) >= REPEAT_SUPPORT_THRESHOLD
    }
    if supported_guesses:
        possible_guesses = supported_guesses
    elif used_guesses:
        unique_green_probes = [
            word
            for word in guess_bank - used_guesses
            if len(set(word)) == WORD_LENGTH
            and all(
                word[position] == letter
                for position, letter in green_positions.items()
            )
        ]
        if unique_green_probes:
            possible_guesses = set(
                sorted(unique_green_probes, key=rank, reverse=True)[:80]
            )
        else:
            best_support = max(
                repeated_letter_support(guess, candidates)
                for guess in possible_guesses
            )
            possible_guesses = {
                guess
                for guess in possible_guesses
                if repeated_letter_support(guess, candidates) == best_support
            }

    if not possible_guesses:
        unused_guesses = guess_bank - used_guesses
        if not unused_guesses:
            return None
        possible_guesses = set(sorted(unused_guesses, key=rank, reverse=True)[:80])

    best_guess = ""
    best_score = None
    for guess in possible_guesses:
        partitions = Counter(feedback_code(guess, answer) for answer in candidates)
        score = (
            sum(size * size for size in partitions.values()),
            max(partitions.values()),
            guess not in candidates,
            guess,
        )
        if best_score is None or score < best_score:
            best_guess = guess
            best_score = score

    return best_guess


def filter_candidates(
    candidates: set[str], guess: str, observed_feedback: str
) -> set[str]:
    return {
        answer
        for answer in candidates
        if feedback_code(guess, answer) == observed_feedback
    }


def read_feedback(guess: str, candidates: set[str]) -> str | None:
    while True:
        feedback = input(
            f"Feedback for {guess.upper()} "
            "(G=green, Y=yellow, B=gray; N=Wordle rejected it): "
        ).strip().lower()
        if feedback == "n":
            return None
        if len(feedback) != WORD_LENGTH or any(
            code not in "gyb" for code in feedback
        ):
            print("Enter five G/Y/B letters, or N if Wordle rejected the guess.")
            continue
        if not filter_candidates(candidates, guess, feedback):
            print("That feedback matches no possible word. Check it and try again.")
            continue
        return feedback


def crack_wordle() -> None:
    github_token = os.environ.get("GITHUB_TOKEN")
    rejected_words = load_rejected_words()
    if github_token:
        try:
            rejected_words = sync_rejected_words(github_token, rejected_words)
        except RuntimeError as error:
            print(f"Could not synchronize rejected guesses: {error}")
            return
    else:
        print(
            "Website sync is off. Set GITHUB_TOKEN to synchronize rejected "
            "guesses across the website and this computer."
        )

    guess_bank = set(valid_guesses) - rejected_words
    candidates = set(guess_bank)
    used_guesses = set()
    guess_count = 0

    print("Enter the colors Wordle shows after each suggested guess.")
    print("Use G for green, Y for yellow, and B for gray.")

    while guess_count < MAX_GUESSES:
        previous_guess = input(
            "Previously guessed word (press Enter when done): "
        ).strip().lower()
        if not previous_guess:
            break
        if (
            len(previous_guess) != WORD_LENGTH
            or not previous_guess.isascii()
            or not previous_guess.isalpha()
        ):
            print("Enter a valid five-letter word.")
            continue
        feedback = read_feedback(previous_guess, candidates)
        if feedback is None:
            print("Use a five-letter color pattern for a previously accepted guess.")
            continue
        used_guesses.add(previous_guess)
        guess_count += 1
        candidates = filter_candidates(candidates, previous_guess, feedback)
        if feedback == "g" * WORD_LENGTH:
            print(f"Solved in {guess_count} guesses!")
            return
        print(f"Possible answers remaining: {len(candidates)}")

    if guess_count == MAX_GUESSES:
        print("No guesses left.")
        return

    while guess_count < MAX_GUESSES:
        if github_token:
            try:
                rejected_words = sync_rejected_words(
                    github_token, load_rejected_words()
                )
            except RuntimeError as error:
                print(f"Could not synchronize rejected guesses: {error}")
                return
            guess_bank = set(valid_guesses) - rejected_words
            candidates.intersection_update(guess_bank)

        guess = choose_guess(candidates, used_guesses, guess_bank)
        if guess is None:
            print("No candidate guesses remain in the English word list.")
            return
        print(f"\nGuess {guess_count + 1}/{MAX_GUESSES}: {guess.upper()}")
        feedback = read_feedback(guess, candidates)
        if feedback is None:
            try:
                remember_rejected_word(guess, rejected_words, github_token)
            except RuntimeError as error:
                print(f"Could not save rejected guess: {error}")
                continue
            guess_bank.discard(guess)
            candidates.discard(guess)
            if github_token:
                print(
                    "That guess was synchronized as rejected, removed from "
                    "future suggestions."
                )
            else:
                print(
                    "That guess was saved locally only, removed from future "
                    "suggestions here."
                )
            continue

        used_guesses.add(guess)
        candidates = filter_candidates(candidates, guess, feedback)
        guess_count += 1

        if feedback == "g" * WORD_LENGTH:
            print(f"Solved in {guess_count} guesses!")
            return

        print(f"Possible answers remaining: {len(candidates)}")

    print("No guesses left. The answer may be missing from this word list.")


if __name__ == "__main__":
    crack_wordle()