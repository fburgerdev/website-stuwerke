"""Dietary evidence from Düsseldorf's MOCCA menu display."""

import re


# The display's images/additives/4.png, 13.png and 14.png depict a pig,
# chicken and cow respectively. The allergens directory reuses the numbers.
_SPECIES_CODES = {"4", "13", "14"}
_COMPONENT = re.compile(r'<table\s+class="article-component-header"\s*>', re.I)
_ICON = re.compile(r'<img\b[^>]*\ssrc="images[/\\]additives[/\\](\d+)\.png\s*"', re.I)


def duesseldorf_notes(item):
    """Return species notes only if every selectable component carries one.

    The counter header combines the icons of all its alternatives. A meat
    topping on a pasta counter cannot establish the diet of the whole counter.
    """
    components = _COMPONENT.split(item)[1:]
    for component in components:
        panel = re.search(r'<table\s+class="components"\s*>(.*?)</tr>', component, re.I | re.S)
        if not panel or _SPECIES_CODES.isdisjoint(_ICON.findall(panel[1])):
            return []
    # Different meat options establish meat but not a common species.
    return ["Fleisch"] if components else []
