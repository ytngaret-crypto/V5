"""Compatibility fixes for old Pyrogram builds on newer Telegram channel IDs."""
def patch_pyrogram_peer_ids():
    try:
        import pyrogram.utils as u
        original = u.get_peer_type
        def get_peer_type(peer_id: int) -> str:
            if peer_id < 0 and str(peer_id).startswith("-100"):
                return "channel"
            return original(peer_id)
        u.get_peer_type = get_peer_type
    except Exception:
        pass
