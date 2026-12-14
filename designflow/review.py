"""Compare measurements to project-specific rules; never infer policy."""
import json
import math
import re

from .images import inspect_image, open_still


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def read_object(path, keys):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_pairs)
    if type(data) is not dict or set(data) != set(keys.split()):
        raise ValueError(f"{path.name}: expected exactly these keys: {keys}")
    return data


def number(value, *, positive=False):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or value < 0 or (positive and not value)):
        raise ValueError("expected a finite, nonnegative measurement or positive minimum")
    return value


def strings(values, *, colors=False):
    if not isinstance(values, list) or not values:
        raise ValueError("supply a non-empty list")
    if any(not isinstance(s, str) or not s.strip() for s in values):
        raise ValueError("expected non-empty strings")
    if colors:
        if any(not re.fullmatch("#[0-9a-fA-F]{6}", s) for s in values):
            raise ValueError("colors must be #RRGGBB")
        return [s.upper() for s in values]
    return values


def issue(rule, expected, actual):
    return {"rule": rule, "expected": expected, "actual": actual}


def vi(standard, sample):
    rules = read_object(standard, "palette fonts min_logo_px min_clearance_px")
    usage = read_object(sample, "colors fonts logo_px clearance_px")
    issues = []
    for field, key in [("colors", "palette"), ("fonts", "fonts")]:
        allowed = strings(rules[key], colors=field == "colors")
        for value in strings(usage[field], colors=field == "colors"):
            if value not in allowed:
                issues.append(issue(field, allowed, value))
    for field in ["logo_px", "clearance_px"]:
        minimum = number(rules["min_" + field], positive=field == "logo_px")
        actual = number(usage[field])
        if actual < minimum:
            issues.append(issue("min_" + field, minimum, actual))
    return [{"file": sample.name, "issues": issues}]


def commerce(standard, path):
    rules = read_object(standard, "width height formats max_bytes allow_transparency")
    if any(type(rules[k]) is not int or rules[k] <= 0 for k in ("width", "height", "max_bytes")):
        raise ValueError("dimensions and byte limit must be positive integers")
    if type(rules["allow_transparency"]) is not bool:
        raise ValueError("allow_transparency must be boolean")
    if not set(strings(rules["formats"])) <= {"PNG", "JPEG", "WEBP"}:
        raise ValueError("expected PNG, JPEG or WEBP")
    issues = []
    with open_still(path) as (image, fmt):
        data = inspect_image(image, fmt)
        data["bytes"] = path.stat().st_size
        for key in ["width", "height"]:
            if data[key] != rules[key]:
                issues.append(issue(key, rules[key], data[key]))
        if fmt not in rules["formats"]:
            issues.append(issue("formats", rules["formats"], fmt))
        if data["bytes"] > rules["max_bytes"]:
            issues.append(issue("max_bytes", rules["max_bytes"], data["bytes"]))
        if not rules["allow_transparency"] and data["transparent"]:
            issues.append(issue("allow_transparency", False, True))
    return [{"file": path.name, **data, "issues": issues}]
