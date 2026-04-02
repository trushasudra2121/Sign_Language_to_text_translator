# src/sentence_builder.py

def build_sentence(words):
    words = [w.lower() for w in words]

    # Remove duplicates (keep order)
    seen = []
    for w in words:
        if w not in seen:
            seen.append(w)
    words = seen

    # Smart sentence rules
    if "hello" in words:
        return "Hello! how are you?"

    if "thank_you" in words:
        return "Thank you."

    if "help" in words:
        return "Please help me."

    if "stop" in words:
        return "Stop."

    # Food / Drink logic
    if "drink" in words and "water" in words:
        return "I need to drink water."

    if "drink" in words:
        return "I want to drink something."

    if "eat" in words and "food" in words:
        return "I want to eat food."

    if "eat" in words:
        return "I want to eat."

    # Yes / No
    if words == ["yes"]:
        return "Yes."

    if words == ["no"]:
        return "No."

    # General fallback (auto sentence)
    sentence = " ".join(words)
    return sentence.capitalize() + "."