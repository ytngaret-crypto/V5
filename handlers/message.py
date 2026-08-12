import time
from pyrogram import filters
from security import is_allowed

_last = {}

def register_message_handlers(app):
    @app.on_message(filters.text)
    async def messages(_, m):
        if not m.from_user or not m.text or m.text.startswith("."):
            return
        try:
            if await app.db.get_setting(m.chat.id, "antispam", "enabled", False):
                key=(m.chat.id,m.from_user.id)
                now=time.monotonic()
                old=_last.get(key,0)
                _last[key]=now
                if now-old < 0.7:
                    try: await m.delete()
                    except Exception: pass
                    return
            if not await is_allowed(app,m,"autoreply"):
                return
            response=await app.db.find_autoreply(m.chat.id,m.text)
            if response:
                await m.reply_text(response)
        except Exception:
            return
