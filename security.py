from features import COMMAND_FEATURES

async def is_owner(app, message):
    if not message.from_user:
        return False
    return int(message.from_user.id) == int(getattr(app, "owner_id", 0))

async def is_allowed(app, message, feature):
    if await is_owner(app, message):
        return True
    if not message.from_user:
        return False
    role = await app.db.get_role(message.from_user.id)
    if role not in ("admin", "member"):
        return False
    scope = message.chat.id if message.chat else message.from_user.id
    return await app.db.permission(scope, feature, role)

async def command_allowed(app, message, command):
    feature = COMMAND_FEATURES.get(command.lower().lstrip("."))
    if not feature:
        return False
    return await is_allowed(app, message, feature)

command_is_allowed = command_allowed
