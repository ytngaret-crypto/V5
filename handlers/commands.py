import base64
import io
import random
import aiohttp
from pyrogram import filters
from pyrogram.types import ChatPermissions

from features import FEATURES
from security import command_allowed, is_owner
from ui import menu_text

async def gemini(app, prompt, image_b64=None):
    key = app.cfg.gemini_api_key
    if not key:
        return "❌ GEMINI_API_KEY belum diisi di Railway Variables."
    model = app.cfg.gemini_model or "gemini-3.1-flash-lite"
    parts = [{"text": prompt}]
    if image_b64:
        parts.append({"inline_data": {"mime_type":"image/jpeg", "data":image_b64}})
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        timeout = aiohttp.ClientTimeout(total=60)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, params={"key":key},
                json={"contents":[{"parts":parts}]}) as r:
                data = await r.json()
                if r.status >= 400:
                    return "❌ Gemini error: " + str(data.get("error",{}).get("message","request gagal"))[:500]
        return data.get("candidates",[{}])[0].get("content",{}).get("parts",[{}])[0].get("text","Tidak ada jawaban.")
    except Exception as e:
        return f"❌ Gemini gagal: {e}"

def register_handlers(app):
    @app.on_message(filters.command("menu", prefixes="."))
    async def menu(_,m):
        if not await command_allowed(app,m,"menu"): return
        await m.reply_text(menu_text())

    @app.on_message(filters.command("help", prefixes="."))
    async def help(_,m):
        if not await command_allowed(app,m,"help"): return
        await m.reply_text("🤖 <b>UBot Help</b>\n\nGunakan <code>.menu</code> untuk daftar command.")

    @app.on_message(filters.command("hapus", prefixes="."))
    async def hapus(_,m):
        if not await command_allowed(app,m,"hapus"): return
        try:
            if m.reply_to_message:
                try: await m.reply_to_message.delete()
                except Exception: pass
                try: await m.delete()
                except Exception: pass
                return
            me = await app.get_me()
            async for msg in app.get_chat_history(m.chat.id, limit=100):
                if msg.id == m.id: continue
                if msg.from_user and msg.from_user.id == me.id:
                    try: await msg.delete()
                    except Exception: pass
                    break
            try: await m.delete()
            except Exception: pass
        except Exception:
            try: await m.delete()
            except Exception: pass

    @app.on_message(filters.command("ai", prefixes="."))
    async def ai(_,m):
        if not await command_allowed(app,m,"ai"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return await m.reply_text("Contoh: <code>.ai jelaskan Python</code>")
        await m.reply_text("🧠 "+await gemini(app,a[1]))

    @app.on_message(filters.command("textgen", prefixes="."))
    async def textgen(_,m):
        if not await command_allowed(app,m,"textgen"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return await m.reply_text("Contoh: <code>.textgen buat caption keren</code>")
        await m.reply_text(await gemini(app,"Buatkan teks sesuai permintaan berikut. Jawab langsung:\n"+a[1]))

    @app.on_message(filters.command("translate", prefixes="."))
    async def translate(_,m):
        if not await command_allowed(app,m,"translate"): return
        a=m.text.split(maxsplit=2)
        if len(a)<3: return await m.reply_text("Format: <code>.translate Inggris halo</code>")
        await m.reply_text(await gemini(app,f"Terjemahkan ke bahasa {a[1]}. Hanya hasil terjemahan:\n{a[2]}"))

    @app.on_message(filters.command("ocr", prefixes="."))
    async def ocr(_,m):
        if not await command_allowed(app,m,"ocr"): return
        target=m.reply_to_message if m.reply_to_message and m.reply_to_message.photo else (m if m.photo else None)
        if not target: return await m.reply_text("Reply foto dengan <code>.ocr</code>.")
        media=await app.download_media(target,in_memory=True)
        await m.reply_text(await gemini(app,"Baca semua teks pada gambar.",base64.b64encode(media.getvalue()).decode()))

    @app.on_message(filters.command("random", prefixes="."))
    async def random_cmd(_,m):
        if not await command_allowed(app,m,"random"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        items=[x.strip() for x in a[1].split("|") if x.strip()]
        if items: await m.reply_text("🎲 "+random.choice(items))

    @app.on_message(filters.command("texttools", prefixes="."))
    async def texttools(_,m):
        if not await command_allowed(app,m,"texttools"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        t=a[1]
        await m.reply_text(f"🔤 <b>Text Tools</b>\nKata: {len(t.split())}\nKarakter: {len(t)}\n\n{t.upper()}")

    @app.on_message(filters.command("qr", prefixes="."))
    async def qr(_,m):
        if not await command_allowed(app,m,"qr"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        try:
            import qrcode
            b=io.BytesIO(); b.name="qrcode.png"; qrcode.make(a[1]).save(b,"PNG"); b.seek(0)
            await m.reply_photo(b)
        except Exception as e: await m.reply_text(f"❌ QR gagal: {e}")

    @app.on_message(filters.command("movie", prefixes="."))
    async def movie(_,m):
        if not await command_allowed(app,m,"movie"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        if not app.cfg.tmdb_api_key: return await m.reply_text("❌ TMDB_API_KEY belum diisi.")
        try:
            async with aiohttp.ClientSession() as s:
                async with s.get("https://api.themoviedb.org/3/search/multi",
                    params={"api_key":app.cfg.tmdb_api_key,"query":a[1],"language":"id-ID"},
                    timeout=30) as r: d=await r.json()
            x=(d.get("results") or [None])[0]
            if not x: return await m.reply_text("Film tidak ditemukan.")
            await m.reply_text(f"🎬 <b>{x.get('title') or x.get('name')}</b>\n\n{x.get('overview') or '-'}")
        except Exception as e: await m.reply_text(f"❌ Movie gagal: {e}")

    @app.on_message(filters.command(["song","music"], prefixes="."))
    async def song(_,m):
        if not await command_allowed(app,m,"song"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        # iTunes public search endpoint; no API key required.
        try:
            async with aiohttp.ClientSession() as s:
                async with s.get("https://itunes.apple.com/search",
                    params={"term":a[1],"entity":"song","limit":5}, timeout=20) as r: d=await r.json()
            results=d.get("results",[])
            if not results: return await m.reply_text("🎵 Lagu tidak ditemukan.")
            lines=["🎵 <b>Hasil pencarian lagu</b>",""]
            for x in results:
                lines.append(f"• <b>{x.get('trackName','-')}</b> — {x.get('artistName','-')}")
            await m.reply_text("\n".join(lines))
        except Exception as e: await m.reply_text(f"❌ Song search gagal: {e}")

    @app.on_message(filters.command(["ban","unban","mute","unmute"], prefixes="."))
    async def moderation(_,m):
        if not m.chat or m.chat.type not in ("group","supergroup"): return
        cmd=m.command[0].lower()
        if not await command_allowed(app,m,cmd): return
        target=None
        if m.reply_to_message and m.reply_to_message.from_user:
            target=m.reply_to_message.from_user
        elif len(m.command)>1:
            try: target=await app.get_users(m.command[1])
            except Exception: return
        if not target: return await m.reply_text("Reply target atau gunakan @username/ID.")
        try:
            if cmd=="ban": await app.ban_chat_member(m.chat.id,target.id)
            elif cmd=="unban": await app.unban_chat_member(m.chat.id,target.id)
            elif cmd=="mute":
                await app.restrict_chat_member(m.chat.id,target.id,ChatPermissions())
            else:
                await app.restrict_chat_member(m.chat.id,target.id,ChatPermissions(
                    can_send_messages=True, can_send_media_messages=True,
                    can_send_other_messages=True, can_add_web_page_previews=True))
            await m.reply_text(f"✅ {cmd} berhasil.")
        except Exception as e: await m.reply_text(f"❌ {cmd} gagal: {e}")

    @app.on_message(filters.command("game", prefixes="."))
    async def game(_,m):
        if not await command_allowed(app,m,"game"): return
        await m.reply_text("🎮 <b>Game</b>\nGunakan <code>.random A|B|C</code> untuk random pilihan.")

    @app.on_message(filters.command("quiz", prefixes="."))
    async def quiz(_,m):
        if not await command_allowed(app,m,"quiz"): return
        a=m.text.split(maxsplit=1); topic=a[1] if len(a)>1 else "pengetahuan umum"
        await m.reply_text("🧩 "+await gemini(app,f"Buat 1 soal pilihan ganda tentang {topic}. Beri A-D dan kunci jawaban."))

    @app.on_message(filters.command("autoreply", prefixes="."))
    async def autoreply(_,m):
        if not await command_allowed(app,m,"autoreply"): return
        a=m.text.split(maxsplit=2)
        if len(a)<3: return await m.reply_text("Format: <code>.autoreply keyword balasan</code>")
        await app.db.add_autoreply(m.chat.id,a[1],a[2])
        await m.reply_text("✅ Auto-reply disimpan.")

    @app.on_message(filters.command("delreply", prefixes="."))
    async def delreply(_,m):
        if not await command_allowed(app,m,"delreply"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return
        await app.db.del_autoreply(m.chat.id,a[1]); await m.reply_text("✅ Dihapus.")

    @app.on_message(filters.command("listreply", prefixes="."))
    async def listreply(_,m):
        if not await command_allowed(app,m,"listreply"): return
        rows=await app.db.list_autoreplies(m.chat.id)
        text="\n".join(f"• {r['keyword']} → {r['response']}" for r in rows) or "Belum ada."
        await m.reply_text("📋 <b>Auto Reply</b>\n\n"+text)

    @app.on_message(filters.command("antispam", prefixes="."))
    async def antispam(_,m):
        if not await command_allowed(app,m,"antispam"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return await m.reply_text("Gunakan <code>.antispam on</code> atau <code>.antispam off</code>.")
        await app.db.set_setting(m.chat.id,"antispam","enabled",a[1].lower()=="on")
        await m.reply_text("🛡️ Anti Spam "+("aktif." if a[1].lower()=="on" else "nonaktif."))

    @app.on_message(filters.command("jashare", prefixes="."))
    async def jashare(_,m):
        if not await command_allowed(app,m,"jashare"): return
        a=m.text.split(maxsplit=1)
        if len(a)<2: return await m.reply_text("Format: <code>.jashare teks</code>")
        targets=await app.db.targets(app.owner_id)
        if not targets: return await m.reply_text("Belum ada target tersimpan.")
        sent=0
        for t in targets:
            try:
                await app.send_message(int(t["chat_id"]),a[1]); sent+=1
            except Exception: pass
        await m.reply_text(f"📢 Terkirim ke {sent}/{len(targets)} target.")


    @app.on_message(filters.command("jtarget", prefixes="."))
    async def jtarget(_,m):
        if not await is_owner(app,m): return
        a=m.command
        if len(a)<2:
            return await m.reply_text(
                "Format:\n<code>.jtarget add @username</code>\n"
                "<code>.jtarget del @username</code>\n<code>.jtarget list</code>"
            )
        action=a[1].lower()
        if action=="list":
            rows=await app.db.targets(app.owner_id)
            text="\n".join(f"• {r['chat_id']} — {r['label'] or '-'}" for r in rows) or "Belum ada target."
            return await m.reply_text("📢 <b>JaShare Targets</b>\n\n"+text)
        if len(a)<3: return
        try:
            chat=await app.get_chat(a[2])
        except Exception:
            return await m.reply_text("❌ Target tidak ditemukan/akun tidak dapat mengaksesnya.")
        if action=="add":
            await app.db.add_target(app.owner_id, chat.id, getattr(chat,"title",None) or getattr(chat,"username",None) or str(chat.id))
            await m.reply_text("✅ Target ditambahkan.")
        elif action=="del":
            await app.db.del_target(app.owner_id, chat.id)
            await m.reply_text("✅ Target dihapus.")

    @app.on_message(filters.command("pay", prefixes="."))
    async def pay(_,m):
        if not await command_allowed(app,m,"pay"): return
        p=await app.db.get_payment(app.owner_id)
        if not p: return await m.reply_text("Data payment belum diatur.")
        text="💳 <b>PEMBAYARAN</b>\n\n"
        for k,label in [("bank","Bank"),("account_number","No. Rek"),("account_name","A/N"),
                        ("ewallet","E-Wallet"),("ewallet_number","No. E-Wallet"),("description","Info")]:
            if p[k]: text += f"• <b>{label}:</b> {p[k]}\n"
        if p["qris_file_id"]:
            return await m.reply_photo(p["qris_file_id"],caption=text)
        await m.reply_text(text or "Data payment belum diatur.")

    @app.on_message(filters.command("setpay", prefixes="."))
    async def setpay(_,m):
        if not await is_owner(app,m): return
        a=m.text.split(maxsplit=2)
        if len(a)<3: return await m.reply_text("Format: <code>.setpay bank BCA</code>")
        mp={"bank":"bank","rekening":"account_number","nama":"account_name",
            "ewallet":"ewallet","ewallet_no":"ewallet_number","desc":"description"}
        key=mp.get(a[1].lower())
        if key:
            await app.db.set_payment(app.owner_id,**{key:a[2]})
            await m.reply_text("✅ Payment diperbarui.")
            return
        if a[1].lower() == "qris" and m.reply_to_message and m.reply_to_message.photo:
            file_id = m.reply_to_message.photo.file_id
            await app.db.set_payment(app.owner_id, qris_file_id=file_id)
            await m.reply_text("✅ QRIS disimpan. Gunakan <code>.pay</code> untuk menampilkannya.")

    @app.on_message(filters.command("setadmin", prefixes="."))
    async def setadmin(_,m):
        if not await is_owner(app,m): return
        target=None
        if m.reply_to_message and m.reply_to_message.from_user: target=m.reply_to_message.from_user.id
        elif len(m.command)>1 and m.command[1].lstrip("-").isdigit(): target=int(m.command[1])
        elif len(m.command)>1:
            try: target=(await app.get_users(m.command[1])).id
            except Exception: return
        if target: await app.db.set_role(target,"admin"); await m.reply_text("✅ Admin ditambahkan.")

    @app.on_message(filters.command(["allow","deny"], prefixes="."))
    async def permission(_,m):
        if not await is_owner(app,m): return
        a=m.command
        if len(a)<3 or a[1].lower() not in FEATURES or a[2].lower() not in ("admin","member"): return
        await app.db.set_permission(m.chat.id,a[1].lower(),a[2].lower(),a[0].lower()=="allow")
        await m.reply_text("✅ Permission diperbarui.")
