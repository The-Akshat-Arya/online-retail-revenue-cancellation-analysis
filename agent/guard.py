import re

NUMBER = re.compile(r"(\d[\d,]*(?:\.\d+)?)(\s*(?:million|thousand)\b)?", re.IGNORECASE)


def numbers_in(value):
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [abs(float(value))]
    if isinstance(value, str):
        return [float(n.replace(",", "")) for n, _ in NUMBER.findall(value)]
    if isinstance(value, dict):
        value = list(value.values())
    return [n for item in value for n in numbers_in(item)]


def unsupported_numbers(answer, result, question):
    allowed = numbers_in(result) + numbers_in(question)
    if isinstance(result, list):
        allowed += range(1, len(result) + 1)

    missing = []
    for match in NUMBER.finditer(answer):
        digits, unit = match.group(1).rstrip(",").replace(",", ""), (match.group(2) or "").strip().lower()
        places = len(digits.split(".")[1]) if "." in digits else 0
        scale = {"million": 1_000_000, "thousand": 1_000}.get(unit, 1)
        if not any(abs(round(a / scale, places) - float(digits)) < 1e-9 for a in allowed):
            missing.append(match.group(0).strip())
    return missing
