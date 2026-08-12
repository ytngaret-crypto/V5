from pyrogram import filters
from feature_defaults import DEFAULT_SETTINGS
from security import is_owner

def register_settings_handlers(app):
    @app.on_message(filters.command("settings", prefixes="."))
    async def settings(_, m):
        if not await is_owner(app, m):
            return
        if not m.chat:
            return
        a = m.text.split()
        if len(a) == 1:
            await m.reply_text(
                "⚙️ <b>Settings</b>\n\n" +
                "\n".join(f"• <code>{x}</code>" for x in DEFAULT_SETTINGS)
            )
            return
        feature = a[1].lower()
        if feature not in DEFAULT_SETTINGS:
            return
        values = dict(DEFAULT_SETTINGS[feature])
        values.update(await app.settings.all(m.chat.id, feature))
        await m.reply_text(
            f"⚙️ <b>{feature}</b>\n\n" +
            "\n".join(f"• <code>{k}</code> = <code>{v}</code>" for k,v in values.items())
        )

    @app.on_message(filters.command("set", prefixes="."))
    async def setv(_, m):
        if not await is_owner(app, m):
            return
        a = m.text.split(maxsplit=3)
        if len(a) < 4:
            return
        feature, key, value = a[1].lower(), a[2].lower(), a[3]
        if feature not in DEFAULT_SETTINGS or key not in DEFAULT_SETTINGS[feature]:
            return
        if value.lower() in ("on", "true", "yes"):
            value = True
        elif value.lower() in ("off", "false", "no"):
            value = False
        else:
            try:
                value = int(value)
            except ValueError:
                pass
        await app.settings.set(m.chat.id, feature, key, value)
        await m.reply_text(f"✅ <code>{feature}.{key}</code> = <code>{value}</code>")

    @app.on_message(filters.command("on", prefixes="."))
    async def on(_, m):
        if not await is_owner(app, m): return
        a=m.text.split()
        if len(a)!=2 or a[1].lower() not in DEFAULT_SETTINGS: return
        await app.settings.set(m.chat.id,a[1].lower(),"enabled",True)
        await m.reply_text(f"✅ <b>{a[1]}</b> aktif.")

    @app.on_message(filters.command("off", prefixes="."))
    async def off(_, m):
        if not await is_owner(app, m): return
        a=m.text.split()
        if len(a)!=2 or a[1].lower() not in DEFAULT_SETTINGS: return
        await app.settings.set(m.chat.id,a[1].lower(),"enabled",False)
        await m.reply_text(f"🔒 <b>{a[1]}</b> nonaktif.")
