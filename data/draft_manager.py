import json
from pathlib import Path

DRAFTS_FILE = Path("data/drafts.json")


def load_drafts():

    with open(DRAFTS_FILE, "r") as file:
        return json.load(file)


def save_draft(draft):

    drafts = load_drafts()

    drafts.append(draft)

    with open(DRAFTS_FILE, "w") as file:
        json.dump(drafts, file, indent=4)

    return True