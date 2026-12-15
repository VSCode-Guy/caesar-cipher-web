from src import cipher_logic


def test_encrypt_decrypt_round_trip():
    original = "Hello, world!"

    for shift in (0, 1, 5, 95, -7):
        assert cipher_logic.decrypt(cipher_logic.encrypt(original, shift), shift) == original


def test_transform_preserves_unknown_characters():
    assert cipher_logic.transform("🌍", 1) == "🌍"
