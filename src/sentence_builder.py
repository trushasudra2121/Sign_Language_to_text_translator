# src/sentence_builder.py

def build_sentence(words):
    words = [w.lower() for w in words]

    # 🔹 NEW: normalize some common variants
    normalization_map = {
        "thanks": "thank_you",
        "water_drink": "drink",
        "food_eat": "eat"
    }
    words = [normalization_map.get(w, w) for w in words]

    # Remove repeated consecutive words produced by stable detection
    cleaned = []
    for w in words:
        if not cleaned or w != cleaned[-1]:
            cleaned.append(w)

    phrases = []
    i = 0
    while i < len(cleaned):
        word = cleaned[i]
        next_word = cleaned[i + 1] if i + 1 < len(cleaned) else None
        next_next = cleaned[i + 2] if i + 2 < len(cleaned) else None

        # 🔥 NEW: TRIPLE WORD COMBINATIONS
        if word == "i" and next_word == "need" and next_next == "help":
            phrases.append("I need help.")
            i += 3
            continue

        if word == "i" and next_word == "want" and next_next == "water":
            phrases.append("I want water.")
            i += 3
            continue

        if word == "i" and next_word == "am" and next_next == "hungry":
            phrases.append("I am hungry.")
            i += 3
            continue

        # 🔥 NEW: DOUBLE WORD COMBINATIONS
        if word == "good" and next_word == "morning":
            phrases.append("Good morning.")
            i += 2
            continue

        if word == "good" and next_word == "afternoon":
            phrases.append("Good afternoon.")
            i += 2
            continue

        if word == "good" and next_word == "night":
            phrases.append("Good night.")
            i += 2
            continue

        if word == "how" and next_word == "are":
            phrases.append("How are you?")
            i += 2
            continue

        if word == "thank" and next_word == "you":
            phrases.append("Thank you.")
            i += 2
            continue

        if word == "call" and next_word == "doctor":
            phrases.append("Please call the doctor.")
            i += 2
            continue

        if word == "go" and next_word == "home":
            phrases.append("I want to go home.")
            i += 2
            continue

        if word == "drink" and next_word == "water":
            phrases.append("I need to drink water.")
            i += 2
            continue

        if word == "eat" and next_word == "food":
            phrases.append("I want to eat food.")
            i += 2
            continue

        # 🔹 YOUR ORIGINAL LOGIC (unchanged)
        if word == "hello":
            phrases.append("Hello! how are you?")
            i += 1
            continue

        if word == "thank_you":
            phrases.append("Thank you.")
            i += 1
            continue

        if word == "help":
            phrases.append("Please help me.")
            i += 1
            continue

        if word == "stop":
            phrases.append("Stop.")
            i += 1
            continue

        if word == "drink":
            phrases.append("I want to drink something.")
            i += 1
            continue

        if word == "eat":
            phrases.append("I want to eat.")
            i += 1
            continue

        if word == "yes":
            phrases.append("Yes.")
            i += 1
            continue

        if word == "no":
            phrases.append("No.")
            i += 1
            continue

        if word == "water":
            phrases.append("I want water.")
            i += 1
            continue

        # 🔹 FALLBACK (unchanged)
        fallback_words = [word]
        i += 1
        while i < len(cleaned) and cleaned[i] not in {
            "hello", "thank_you", "help", "stop",
            "drink", "water", "eat", "food",
            "yes", "no", "i", "need", "want",
            "good", "morning", "night", "afternoon",
            "how", "are", "call", "doctor", "go", "home"
        }:
            fallback_words.append(cleaned[i])
            i += 1

        sentence = " ".join(fallback_words).capitalize()

        sentence = sentence.replace(" i ", " I ")
        if sentence.startswith("i "):
            sentence = "I " + sentence[2:]

        phrases.append(sentence + ".")

    final_sentence = " ".join(phrases)
    final_sentence = final_sentence.replace(" .", ".").replace(" !", "!")

    return final_sentence