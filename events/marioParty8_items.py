# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 09/30/2025
# License: MIT
# ============================================

from codes.marioParty8 import getCandyOddsEight, MP8_CANDY_FIELD_ORDER
from functions import createDialog

import pyperclip


def itemsEvent_mp8(candy_entries):
    if not candy_entries:
        createDialog("Error", "error", "Please fill out at least one box.", None)
        return

    candies = {}
    filled = False
    for candy_id, fields in candy_entries.items():
        converted = {}
        for key in MP8_CANDY_FIELD_ORDER:
            value = ""
            if isinstance(fields, dict):
                raw = fields.get(key, "")
                value = raw.get() if hasattr(raw, "get") else raw
            converted[key] = value
            if str(value).strip():
                filled = True
        candies[int(candy_id)] = converted

    if not filled:
        createDialog("Error", "error", "Please fill out at least one box.", None)
        return

    generated_code = getCandyOddsEight(candies).strip()
    pyperclip.copy(generated_code)
    print("Generated code copied to the clipboard.")
    createDialog("Operation Successful", "success", "Generated codes copied to clipboard!", None)
    return generated_code
