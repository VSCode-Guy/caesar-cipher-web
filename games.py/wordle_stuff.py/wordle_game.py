import random
import string

from spellchecker import SpellChecker
from wordfreq import iter_wordlist

WORDLE_EXCLUDED_WORDS = {"lekas", "tryon"}

curated_answer_words = [
    "aback", "abase", "abate", "abbey", "abbot", "abhor", "abide", "abode",
    "abort", "about", "above", "abuse", "abyss", "acorn", "acrid", "actor",
    "acute", "adapt", "adept", "admit", "adopt", "adore", "adult", "after",
    "again", "agent", "agile", "aging", "agony", "agree", "ahead", "aisle",
    "alarm", "album", "alert", "algae", "alias", "align", "alike", "alive",
    "alley", "allow", "alone", "along", "alpha", "altar", "alter", "amend",
    "among", "ample", "angel", "anger", "angle", "angry", "ankle", "annex",
    "annoy", "anode", "antic", "apart", "apple", "apply", "apron", "aptly",
    "arena", "argue", "arise", "armor", "aroma", "array", "arrow", "arson",
    "asset", "atlas", "audio", "audit", "avoid", "await", "awake", "award",
    "aware", "awful", "bacon", "badge", "badly", "bagel", "baker", "banal",
    "banjo", "barge", "baron", "basic", "basil", "basin", "basis", "batch",
    "bathe", "baton", "beach", "beard", "beast", "began", "begin", "begun",
    "being", "below", "bench", "berry", "berth", "bible", "birth", "black",
    "blade", "blame", "bland", "blank", "blast", "blaze", "bleak", "bleed",
    "blend", "bless", "blind", "blink", "bliss", "block", "bloke", "blond",
    "blood", "bloom", "blown", "board", "boast", "bonus", "boost", "booth",
    "bound", "bowel", "brain", "brake", "brand", "brass", "brave", "bravo",
    "bread", "break", "breed", "brick", "bride", "brief", "bring", "brink",
    "broad", "broke", "brood", "brown", "brush", "built", "bunch", "bunny",
    "burst", "buyer", "cabin", "cable", "cacao", "cache", "cadet", "camel",
    "cameo", "canal", "candy", "canon", "caper", "cargo", "carry", "carve",
    "caste", "catch", "cater", "cause", "cedar", "chain", "chair", "chalk",
    "champ", "chant", "chaos", "charm", "chart", "chase", "cheap", "cheat",
    "check", "cheek", "cheer", "chess", "chest", "chief", "child", "chill",
    "chime", "china", "chirp", "choir", "choke", "chord", "chore", "chose",
    "chunk", "cider", "cigar", "cinch", "civic", "civil", "claim", "clamp",
    "clang", "clank", "clash", "clasp", "class", "clean", "clear", "cleat",
    "cleft", "clerk", "click", "cliff", "climb", "cling", "cloak", "clock",
    "clone", "close", "cloth", "cloud", "clout", "clown", "coach", "coast",
    "cocoa", "colon", "color", "could", "count", "court", "cover", "crack",
    "craft", "crash", "crate", "crawl", "crazy", "cream", "creek", "creep",
    "crept", "crest", "cried", "crime", "crisp", "cross", "crowd", "crown",
    "crude", "cruel", "crumb", "crush", "crust", "curve", "cycle", "daily",
    "dairy", "dance", "dated", "dealt", "death", "debut", "delay", "delta",
    "demon", "dense", "depot", "depth", "derby", "deter", "devil", "diary",
    "dirty", "disco", "ditch", "ditto", "dizzy", "dodge", "donor", "doubt",
    "dozen", "draft", "drain", "drake", "drama", "drank", "drape", "drawn",
    "dread", "dream", "dress", "dried", "drift", "drill", "drink", "drive",
    "drove", "drown", "dusty", "dwell", "dying", "eager", "eagle", "early",
    "earth", "easel", "eaten", "eater", "ebony", "elbow", "elder", "elect",
    "elite", "elude", "email", "ember", "empty", "enemy", "enjoy", "enter",
    "entry", "equal", "equip", "erase", "erect", "error", "essay", "event",
    "every", "exact", "exalt", "excel", "exile", "exist", "extra", "fable",
    "facet", "faint", "fairy", "faith", "false", "fancy", "fatal", "fault",
    "favor", "feast", "fence", "ferry", "fetch", "fever", "fewer", "fiber",
    "field", "fiery", "fifth", "fifty", "fight", "filet", "final", "first",
    "fixed", "flare", "flash", "flask", "fleet", "flesh", "flick", "fling",
    "float", "flock", "flood", "floor", "flora", "flour", "fluid", "flush",
    "flute", "focus", "force", "forge", "forth", "forty", "forum", "found",
    "foyer", "frame", "frank", "fraud", "freak", "freed", "fresh", "fried",
    "front", "frost", "fruit", "fully", "funny", "gamer", "gamma", "gavel",
    "gauge", "gaudy", "ghost", "giant", "given", "giver", "gland", "glare",
    "glass", "glaze", "gleam", "glean", "glide", "globe", "gloom", "glory",
    "glove", "going", "grace", "grade", "grain", "grand", "grant", "grape",
    "graph", "grasp", "grass", "grate", "grave", "great", "greed", "green",
    "greet", "grief", "grill", "grime", "grind", "gripe", "groan", "groin",
    "groom", "gross", "group", "grove", "growl", "grown", "guard", "guess",
    "guest", "guide", "guild", "guilt", "guise", "habit", "haiku", "hairy",
    "halve", "handy", "happy", "hardy", "harsh", "haste", "hasty", "haunt",
    "haven", "havoc", "hazel", "heady", "heard", "heart", "heath", "heavy",
    "hedge", "hello", "hence", "hilly", "hinge", "hippo", "hobby", "hoist",
    "honey", "honor", "horde", "horse", "hotel", "hound", "house", "human",
    "humid", "humor", "hurry", "ideal", "image", "imply", "inbox", "incur",
    "index", "inert", "infer", "input", "intro", "ionic", "irony", "issue",
    "ivory", "jazzy", "jeans", "jelly", "jewel", "jiffy", "joint", "joker",
    "judge", "juice", "juicy", "jumbo", "jumpy", "karma", "kayak", "kebab",
    "khaki", "ketch", "knife", "knock", "known", "koala", "krill", "label",
    "labor", "laden", "lance", "large", "laser", "later", "latte", "laugh",
    "layer", "leach", "leaky", "learn", "lease", "least", "leave", "ledge",
    "legal", "lemon", "level", "lever", "light", "lilac", "limit", "lined",
    "linen", "liner", "liver", "llama", "local", "lodge", "logic", "loose",
    "loser", "lover", "lower", "loyal", "lucky", "lunar", "lunch", "lying",
    "macho", "macro", "madam", "magic", "major", "maker", "manic", "maple",
    "march", "marry", "marsh", "match", "maybe", "mayor", "mealy", "medal",
    "media", "melee", "melon", "mercy", "merge", "merit", "merry", "metal",
    "meter", "metro", "micro", "might", "minor", "minus", "mixed", "mixer",
    "model", "modem", "moist", "money", "month", "moral", "motor", "motto",
    "mount", "mourn", "mouse", "mouth", "movie", "music", "musty", "nadir",
    "naive", "nanny", "nasal", "nasty", "naval", "navel", "needs", "nerve",
    "never", "newly", "newer", "nicer", "niche", "night", "ninth", "noble",
    "noise", "noisy", "north", "notch", "noted", "novel", "nurse", "nutty",
    "oasis", "occur", "ocean", "octal", "offer", "often", "older", "olive",
    "omega", "onion", "onset", "opera", "optic", "orbit", "order", "organ",
    "other", "ought", "outer", "overt", "owner", "oxide", "pagan", "paint",
    "panel", "panic", "paper", "parka", "parse", "party", "pasta", "paste",
    "patch", "patio", "pause", "peace", "peach", "pearl", "penal", "penny",
    "phase", "phone", "photo", "piano", "piece", "pilot", "pinch", "pinky",
    "pitch", "place", "plain", "plane", "plank", "plant", "plate", "plaza",
    "plead", "pluck", "point", "polar", "porch", "power", "press", "price",
    "pride", "prime", "print", "prior", "prize", "probe", "proof", "proud",
    "prove", "proxy", "prune", "pulse", "punch", "pupil", "purge", "purse",
    "quack", "quail", "quake", "qualm", "quart", "queen", "query", "quest",
    "quick", "quiet", "quilt", "quirk", "quite", "quota", "quote", "rabbi",
    "radar", "radio", "raise", "rally", "ranch", "range", "rapid", "ratio",
    "reach", "react", "ready", "realm", "rebel", "refer", "relay", "relax",
    "relic", "renew", "repay", "reply", "reset", "resin", "retro", "rhyme",
    "rider", "ridge", "rifle", "right", "rigid", "rinse", "ripen", "rival",
    "river", "roast", "robot", "rocky", "rogue", "roomy", "rotor", "rough",
    "round", "route", "royal", "ruler", "rural", "sadly", "safer", "saint",
    "salad", "salon", "salsa", "salty", "sandy", "satin", "sauce", "scale",
    "scare", "scarf", "scary", "scene", "scent", "scope", "score", "scout",
    "scrap", "screw", "serve", "setup", "seven", "sewer", "shade", "shady",
    "shaft", "shake", "shall", "shame", "shape", "share", "shark", "sharp",
    "shave", "shawl", "shear", "sheen", "sheep", "sheer", "sheet", "shelf",
    "shell", "shift", "shine", "shiny", "shirt", "shock", "shone", "shook",
    "shoot", "shore", "short", "shout", "shown", "shrub", "shrug", "siege",
    "sight", "sigma", "silly", "since", "sinus", "sixth", "skill", "skimp",
    "skirt", "skull", "skunk", "slain", "slang", "slash", "slate", "slave",
    "sleep", "sleek", "slice", "slide", "slime", "sling", "slope", "sloth",
    "small", "smart", "smash", "smell", "smile", "smoke", "smoky", "snack",
    "snake", "snare", "sneak", "snore", "snowy", "sober", "solar", "solid",
    "solve", "sonar", "sorry", "sound", "south", "space", "spare", "spark",
    "speak", "spear", "speed", "spell", "spend", "spent", "spice", "spicy",
    "spill", "spine", "spite", "split", "spoil", "spoke", "spool", "sport",
    "spray", "spree", "squad", "stack", "staff", "stage", "stain", "stair",
    "stake", "stale", "stalk", "stall", "stamp", "stand", "stare", "stark",
    "start", "state", "steam", "steel", "steep", "steer", "stern", "stick",
    "stiff", "still", "stock", "stoic", "stole", "stone", "stood", "stool",
    "store", "storm", "story", "stove", "strap", "straw", "stray", "strip",
    "strut", "stuck", "study", "stuff", "stung", "stunk", "stunt", "style",
    "sugar", "suite", "sulky", "sunny", "super", "surge", "sushi", "swami",
    "table", "taken", "taste", "teach", "teeth", "tempo", "thank", "their",
    "theme", "there", "these", "thick", "thief", "thing", "think", "third",
    "those", "three", "threw", "throw", "tight", "timer", "tired", "title",
    "today", "token", "tooth", "topic", "total", "touch", "tough", "tower",
    "toxic", "trace", "track", "trade", "train", "treat", "trend", "trial",
    "tribe", "trick", "tried", "troop", "truck", "truly", "trust", "truth",
    "twice", "under", "union", "unity", "until", "upper", "upset", "urban",
    "usage", "usual", "value", "video", "virus", "visit", "vital", "voice",
    "waste", "watch", "water", "weary", "weird", "whale", "wheat", "wheel",
    "where", "which", "while", "white", "whole", "whose", "witch", "woman",
    "women", "world", "worry", "worse", "worst", "worth", "would", "write",
    "wrong", "wrote", "yield", "young", "youth",
]

english_dictionary = SpellChecker(language="en")
english_words = {
    word.lower()
    for word in english_dictionary.word_frequency.dictionary
    if len(word) == 5 and word.isascii() and word.isalpha()
}
english_words.update(
    word.lower()
    for word in iter_wordlist("en", wordlist="large")
    if len(word) == 5 and word.isascii() and word.isalpha()
)
words = sorted(
    set(curated_answer_words).union(english_words - WORDLE_EXCLUDED_WORDS)
)
answer_words = sorted(set(curated_answer_words) - WORDLE_EXCLUDED_WORDS)
valid_guesses = set(words)

GREEN = "\033[42;30m"
YELLOW = "\033[43;30m"
GRAY = "\033[100;97m"
RESET = "\033[0m"


def score_guess(guess: str, answer: str) -> list[str]:
    result = ["absent"] * len(answer)
    remaining = {}

    for index, letter in enumerate(guess):
        if letter == answer[index]:
            result[index] = "correct"
        else:
            remaining[answer[index]] = remaining.get(answer[index], 0) + 1

    for index, letter in enumerate(guess):
        if result[index] == "absent" and remaining.get(letter, 0) > 0:
            result[index] = "present"
            remaining[letter] -= 1

    return result


def display_feedback(guess: str, result: list[str]) -> str:
    colors = {"correct": GREEN, "present": YELLOW, "absent": GRAY}
    return " ".join(
        f"{colors[state]} {letter.upper()} {RESET}"
        for letter, state in zip(guess, result)
    )


def display_board(guesses: list[tuple[str, list[str]]], guess_limit: int) -> str:
    rows = [display_feedback(guess, result) for guess, result in guesses]
    empty_row = " ".join(f"{GRAY}   {RESET}" for _ in range(5))
    rows.extend([empty_row] * (guess_limit - len(rows)))
    return "\n".join(rows)


def play() -> None:
    guess_limit = 6
    guess_count = 0
    chosen_word = random.choice(answer_words)
    eliminated_letters = set()
    guesses = []

    print(
        f"Wordle has {len(answer_words)} possible answers. "
        f"You have {guess_limit} guesses."
    )
    print(display_board(guesses, guess_limit))
    while guess_count < guess_limit:
        guess = input("Enter a 5-letter word: ").strip().lower()
        if len(guess) != 5 or not guess.isascii() or not guess.isalpha():
            print("Invalid guess. Enter exactly five letters (A-Z).")
            continue
        if guess not in valid_guesses:
            print("That word isn't in the English word list. Try another.")
            continue

        guess_count += 1
        result = score_guess(guess, chosen_word)
        guesses.append((guess, result))
        print(display_board(guesses, guess_limit))

        eliminated_letters.update(
            letter for letter in guess if letter not in chosen_word
        )
        remaining_letters = ''.join(
            letter
            for letter in string.ascii_uppercase
            if letter.lower() not in eliminated_letters
        )
        print(f"Letters not eliminated: {remaining_letters}")

        if guess == chosen_word:
            print(f"Congratulations! You guessed the word in {guess_count} guesses.")
            return

    print(f"Sorry, you've used all {guess_limit} guesses. The word was '{chosen_word}'.")


if __name__ == "__main__":
    play()
