from features import FEATURES, CATEGORIES

def menu_text():
    lines = ["🤖 <b>UBOT — ALL COMMANDS</b>", ""]
    for title, names in CATEGORIES.items():
        lines.append(f"<b>{title}</b>")
        for name in names:
            label = FEATURES[name][0]
            lines.append(f"• <code>.{name if name != 'music' else 'song'}</code> — {label}")
        lines.append("")
    lines += [
        "<b>⚙️ SYSTEM</b>",
        "• <code>.menu</code> — daftar semua fitur",
        "• <code>.help</code> — bantuan",
        "• <code>.setadmin ID</code> — jadikan admin",
        "• <code>.allow FEATURE admin|member</code>",
        "• <code>.deny FEATURE admin|member</code>",
        "• <code>.settings</code> — lihat pengaturan",
        "• <code>.set FEATURE KEY VALUE</code>",
        "• <code>.on FEATURE</code> / <code>.off FEATURE</code>",
        "• <code>.setpay qris</code> — reply foto QRIS",
        "• <code>.jtarget add|del @username</code> / <code>.jtarget list</code>",
    ]
    return "\n".join(lines)
