"""Classify English community posts from the command line.

    py -3.14 backend/aiModel/predict.py "Can't find insulin anywhere in Sfax"
    py -3.14 backend/aiModel/predict.py            # runs the built-in demo
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from app.ai.community_analyzer import CommunityPostAnalyzer

MEANING = {"NEED": "shortage / cannot find", "Available": "medicine available", "NR": "not relevant"}
DEMO = [
    "Can't find insulin anywhere in Sfax, my father needs it urgently",
    "Good news: the pharmacy near the hospital got Ventolin back in stock",
    "Is it safe to take ibuprofen with Plavix?",
    "Third pharmacy today with no Keppra, when will it come back?",
    "Picked up my Levothyrox today without any problem",
    "Happy Eid everyone!",
]


def main():
    analyzer = CommunityPostAnalyzer()
    analyzer.load()
    texts = sys.argv[1:] or DEMO
    print(f"model: {analyzer.model_version}\n")
    for text in texts:
        result = analyzer.analyze(text)
        label = result["label"]
        if label is None:
            print(f"> {text}\n  {result['status']} ({result['error_code']})\n")
            continue
        flag = "  (human review recommended)" if result["status"] == "requires_review" else ""
        print(f"> {text}\n  {label:<9} = {MEANING[label]}, calibrated confidence {result['confidence']:.0%}{flag}\n")


if __name__ == "__main__":
    main()
