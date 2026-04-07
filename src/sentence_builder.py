# src/sentence_builder.py

def build_sentence(words):
    words = [w.lower() for w in words]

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

        if word == "drink" and next_word == "water":
            phrases.append("I need to drink water.")
            i += 2
            continue

        if word == "drink":
            phrases.append("I want to drink something.")
            i += 1
            continue

        if word == "eat" and next_word == "food":
            phrases.append("I want to eat food.")
            i += 2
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

        fallback_words = [word]
        i += 1
        while i < len(cleaned) and cleaned[i] not in {
            "hello", "thank_you", "help", "stop",
            "drink", "water", "eat", "food",
            "yes", "no"
        }:
            fallback_words.append(cleaned[i])
            i += 1

        phrases.append(" ".join(fallback_words).capitalize() + ".")

    return " ".join(phrases)