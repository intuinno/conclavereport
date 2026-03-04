from __future__ import annotations


def is_chat_authorized(chat_id: int, allowlist: set[int]) -> bool:
    if not allowlist:
        return True
    return chat_id in allowlist
