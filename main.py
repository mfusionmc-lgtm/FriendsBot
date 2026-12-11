import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8965673167:AAEfRYXY1m8ZEw97KMbh3nooVLCURGoHodw"
ADMIN_ID = 6611404883

users = {}
waiting = []
pairs = {}
banned = set()

logging.basicConfig(level=logging.INFO)

# ===== LANGUAGE TEXTS =====
LANGS = {
    "en": {
        "welcome": "👋 Welcome to Friends Club Network!\n\nSelect Your Language:",
        "ask_name": "What is your Name?",
        "ask_age": "How old are you? (Ex: 18)",
        "ask_age_error": "❌ Must be 13+ ! Enter age again.",
        "ask_gender": "What is your Gender?",
        "ask_city": "Your City / Country? Ex: Dhaka, BD",
        "done": "✅ Profile Done!",
        "find": "🔍 Find Friend",
        "stop": "🛑 Stop Chat",
        "profile": "👤 My Profile",
        "like": "❤️ Like",
        "next": "⏭️ Next",
        "report": "🚨 Report",
        "coins": "🪙 My Coins",
        "vip": "👑 Buy VIP",
        "filter": "⚙️ Filter",
        "edit": "✏️ Edit Profile",
        "searching": "🔍 Searching for a friend... ⏳",
        "found": "🎉 Friend Found!",
        "already": "You are already chatting!",
        "no_coin": "❌ Coins finished! Type /daily or buy VIP!",
        "chat_closed": "🛑 Chat closed.",
        "partner_left": "🛑 Your partner left the chat.",
        "send_first": "First press 🔍 Find Friend!",
        "like_sent": "❤️ Like sent!",
        "reported": "🚨 Reported. Chat closed.",
        "daily": "🎁 Daily Bonus! +10 Coins! Total: ",
        "male": "👦 Male",
        "female": "👧 Female",
    },
    "bn": {
        "welcome": "👋 Friends Club Network e Welcome!\n\nTomar Language Select Koro:",
        "ask_name": "Tomar Naam ki?",
        "ask_age": "Tomar Age koto? (Jemon 18)",
        "ask_age_error": "❌ 13+ hote hobe! Age abar dao.",
        "ask_gender": "Tomar Gender ki?",
        "ask_city": "Tomar City / Country koi? Jemon: Dhaka, BD",
        "done": "✅ Profile Done!",
        "find": "🔍 Friend Khujo",
        "stop": "🛑 Chat Bondho",
        "profile": "👤 Amar Profile",
        "like": "❤️ Like",
        "next": "⏭️ Next",
        "report": "🚨 Report",
        "coins": "🪙 Amar Coins",
        "vip": "👑 VIP Kino",
        "filter": "⚙️ Filter",
        "edit": "✏️ Profile Edit",
        "searching": "🔍 Friend khujtesi... ⏳",
        "found": "🎉 Friend Pawa Gese!",
        "already": "Tumi already chat e aso!",
        "no_coin": "❌ Coin sesh! /daily likho ba VIP nao!",
        "chat_closed": "🛑 Chat bondho hoise.",
        "partner_left": "🛑 Tomar partner chat bondho korse.",
        "send_first": "Age 🔍 Find Friend chap dao!",
        "like_sent": "❤️ Like pathano hoise!",
        "reported": "🚨 Report kora hoise.",
        "daily": "🎁 Daily Bonus! +10 Coins! Total: ",
        "male": "👦 Chele",
        "female": "👧 Meye",
    },
    "hi": {
        "welcome": "👋 Friends Club Network me Welcome!\n\nApni Language Select Karo:",
        "ask_name": "Aapka Naam kya hai?",
        "ask_age": "Aapki Age kitni hai? (Jemon 18)",
        "ask_age_error": "❌ 13+ hona chahiye!",
        "ask_gender": "Aapka Gender kya hai?",
        "ask_city": "Aapka City / Country? Ex: Delhi, IN",
        "done": "✅ Profile Done!",
        "find": "🔍 Dost Dhundo",
        "stop": "🛑 Chat Band Karo",
        "profile": "👤 Meri Profile",
        "like": "❤️ Like",
        "next": "⏭️ Next",
        "report": "🚨 Report",
        "coins": "🪙 Mere Coins",
        "vip": "👑 VIP Kharido",
        "filter": "⚙️ Filter",
        "edit": "✏️ Profile Edit",
        "searching": "🔍 Dost dhund rahe hai... ⏳",
        "found": "🎉 Dost Mil Gaya!",
        "already": "Aap already chat me ho!",
        "no_coin": "❌ Coins khatam! /daily likho!",
        "chat_closed": "🛑 Chat band ho gaya.",
        "partner_left": "🛑 Aapka partner chala gaya.",
        "send_first": "Pehle 🔍 Find Friend dabao!",
        "like_sent": "❤️ Like bhej diya!",
        "reported": "🚨 Report kar diya.",
        "daily": "🎁 Daily Bonus! +10 Coins! Total: ",
        "male": "👦 Ladka",
        "female": "👧 Ladki",
    },
    "ur": {
        "welcome": "👋 Friends Club Network me Khush Amdeed!\n\nApni Language Select Karein:",
        "ask_name": "Aapka Naam kya hai?",
        "ask_age": "Aapki Age kitni hai? (Jemon 18)",
        "ask_age_error": "❌ 13+ hona zaroori hai!",
        "ask_gender": "Aapka Gender kya hai?",
        "ask_city": "Aapka City / Country? Ex: Lahore, PK",
        "done": "✅ Profile Done!",
        "find": "🔍 Dost Dhundo",
        "stop": "🛑 Chat Band Karein",
        "profile": "👤 Meri Profile",
        "like": "❤️ Like",
        "next": "⏭️ Next",
        "report": "🚨 Report",
        "coins": "🪙 Mere Coins",
        "vip": "👑 VIP Kharidein",
        "filter": "⚙️ Filter",
        "edit": "✏️ Profile Edit",
        "searching": "🔍 Dost dhund rahe hain... ⏳",
        "found": "🎉 Dost Mil Gaya!",
        "already": "Aap pehle se chat me hain!",
        "no_coin": "❌ Coins khatam! /daily likhein!",
        "chat_closed": "🛑 Chat band ho gaya.",
        "partner_left": "🛑 Aapka partner chala gaya.",
        "send_first": "Pehle 🔍 Find Friend dabayein!",
        "like_sent": "❤️ Like bhej diya!",
        "reported": "🚨 Report kar diya.",
        "daily": "🎁 Daily Bonus! +10 Coins! Total: ",
        "male": "👦 Ladka",
        "female": "👧 Ladki",
    }
}

def T(uid, key):
    lang = users.get(uid, {}).get("lang", "en")
    return LANGS.get(lang, LANGS["en"]).get(key, key)

def get_main(uid):
    return ReplyKeyboardMarkup([
        [T(uid, "find"), T(uid, "stop")],
        [T(uid, "profile"), T(uid, "like")],
        [T(uid, "next"), T(uid, "report")],
        [T(uid, "coins"), T(uid, "vip")],
        [T(uid, "filter"), T(uid, "edit")]
    ], resize_keyboard=True)

def get_coins(uid):
    return users.get(uid, {}).get("coins", 20)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid in banned:
        await update.message.reply_text("⛔ You are banned!")
        return
    # Referral bonus
    if context.args and context.args[0].startswith("ref_"):
        try:
            ref_id = int(context.args[0].replace("ref_", ""))
            if ref_id != uid and ref_id in users:
                users[ref_id]["coins"] = users[ref_id].get("coins", 20) + 10
                await context.bot.send_message(ref_id, "🎉 New friend joined! +10 coins!")
        except: pass

    if uid not in users:
        users[uid] = {"step": "lang", "coins": 20, "vip": False, "filter_gender": "Anyone", "filter_country": "Anywhere", "lang": "en"}
        await update.message.reply_text(
            "👋 Welcome to Friends Club Network!\n\nSelect Your Language / Tomar Language Select Koro:\n\n🇬🇧 English\n🇧🇩 Bangla\n🇮🇳 Hindi\n🇵🇰 Urdu",
            reply_markup=ReplyKeyboardMarkup([["🇬🇧 English", "🇧🇩 Bangla"], ["🇮🇳 Hindi", "🇵🇰 Urdu"]], resize_keyboard=True, one_time_keyboard=True)
        )
    else:
        await update.message.reply_text(f"Welcome back! 🪙 Coins: {get_coins(uid)}", reply_markup=get_main(uid))

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text or ""
    if uid in banned:
        return

    # --- LANGUAGE SELECT - SOBAR AGE ---
    if uid in users and users[uid].get("step") == "lang":
        mapping = {"🇬🇧 English": "en", "🇧🇩 Bangla": "bn", "🇮🇳 Hindi": "hi", "🇵🇰 Urdu": "ur", "English": "en", "Bangla": "bn", "Hindi": "hi", "Urdu": "ur"}
        lang = mapping.get(text, "en")
        users[uid]["lang"] = lang
        users[uid]["step"] = "name"
        await update.message.reply_text(T(uid, "ask_name"))
        return

    # --- PROFILE SETUP ---
    if uid in users and users[uid].get("step"):
        step = users[uid]["step"]
        if step == "name":
            users[uid]["name"] = text; users[uid]["step"] = "age"
            await update.message.reply_text(T(uid, "ask_age"))
            return
        if step == "age":
            if not text.isdigit() or int(text) < 13:
                await update.message.reply_text(T(uid, "ask_age_error"))
                return
            users[uid]["age"] = int(text); users[uid]["step"] = "gender"
            await update.message.reply_text(T(uid, "ask_gender"), reply_markup=ReplyKeyboardMarkup([[T(uid, "male"), T(uid, "female")]], resize_keyboard=True, one_time_keyboard=True))
            return
        if step == "gender":
            users[uid]["gender"] = text; users[uid]["step"] = "city"
            await update.message.reply_text(T(uid, "ask_city"))
            return
        if step == "city":
            users[uid]["city"] = text; users[uid]["step"] = None
            await update.message.reply_text(f"{T(uid, 'done')}\n👤 {users[uid]['name']} | 🎂 {users[uid]['age']} | {users[uid]['gender']} | 📍 {users[uid]['city']}\n🪙 Bonus: 20 Coins!", reply_markup=get_main(uid))
            return

    # --- BUTTONS - Language onujayi match korbe ---
    if text in [LANGS[l]["profile"] for l in LANGS]:
        p = users[uid]
        await update.message.reply_text(f"👤 {p['name']}\n🎂 {p['age']}\n{p['gender']}\n📍 {p['city']}\n🪙 Coins: {p['coins']}\n👑 VIP: {'YES ✅' if p['vip'] else 'NO ❌'}\n\nReferral:\nhttps://t.me/{context.bot.username}?start=ref_{uid}")
        return
    if text in [LANGS[l]["coins"] for l in LANGS]:
        await update.message.reply_text(f"🪙 Coins: {get_coins(uid)}\n1 chat = 2 coins\nDaily /daily = +10 coins")
        return
    if text in [LANGS[l]["vip"] for l in LANGS]:
        await update.message.reply_text("👑 VIP: Unlimited Chat, Gender Filter, No Ads.\nContact Admin for VIP!")
        return
    if text in [LANGS[l]["filter"] for l in LANGS]:
        await update.message.reply_text("⚙️ Filter:\n/filter_male /filter_female /filter_any\n/filter_bd /filter_anycountry")
        return
    if text in [LANGS[l]["edit"] for l in LANGS]:
        users[uid]["step"] = "lang"
        await update.message.reply_text("Select Language:", reply_markup=ReplyKeyboardMarkup([["🇬🇧 English", "🇧🇩 Bangla"], ["🇮🇳 Hindi", "🇵🇰 Urdu"]], resize_keyboard=True))
        return

    if text in [LANGS[l]["find"] for l in LANGS]:
        if uid in pairs:
            await update.message.reply_text(T(uid, "already")); return
        if not users[uid].get("vip") and get_coins(uid) < 2:
            await update.message.reply_text(T(uid, "no_coin")); return
        my_filter = users[uid].get("filter_gender", "Anyone")
        found = None
        for i, wid in enumerate(waiting):
            wp = users.get(wid, {})
            if my_filter != "Anyone" and my_filter not in wp.get("gender", ""):
                continue
            if users[uid].get("filter_country") == "BD" and "BD" not in wp.get("city", ""):
                continue
            found = waiting.pop(i); break
        if found is not None:
            if not users[uid].get("vip"):
                users[uid]["coins"] -= 2
            pairs[uid] = found; pairs[found] = uid
            p = users[found]
            await update.message.reply_text(f"{T(uid, 'found')}\n👤 {p['name']} | 🎂 {p['age']} | {p['gender']} | 📍 {p['city']}")
            await context.bot.send_message(found, f"{T(found, 'found')}\n👤 {users[uid]['name']} | 🎂 {users[uid]['age']} | {users[uid]['gender']} | 📍 {users[uid]['city']}")
        else:
            waiting.append(uid)
            await update.message.reply_text(T(uid, "searching"))
        return

    if text in [LANGS[l]["stop"] for l in LANGS]:
        await stop_chat(update, context); return
    if text in [LANGS[l]["next"] for l in LANGS]:
        await stop_chat(update, context, silent=True)
        await update.message.reply_text(T(uid, "searching"))
        waiting.append(uid); return
    if text in [LANGS[l]["like"] for l in LANGS]:
        if uid in pairs:
            await context.bot.send_message(pairs[uid], "❤️ Like!")
            await update.message.reply_text(T(uid, "like_sent"))
        return
    if text in [LANGS[l]["report"] for l in LANGS]:
        if uid in pairs:
            partner = pairs[uid]
            del pairs[partner]; del pairs[uid]
            await context.bot.send_message(partner, "⚠️ Reported.")
            await update.message.reply_text(T(uid, "reported"))
        return

    # --- COMMANDS ---
    if text == "/daily":
        users[uid]["coins"] = get_coins(uid) + 10
        await update.message.reply_text(f"{T(uid, 'daily')}{get_coins(uid)}")
        return
    if text == "/filter_male":
        users[uid]["filter_gender"] = "Male"; await update.message.reply_text("Filter: Male ✅"); return
    if text == "/filter_female":
        users[uid]["filter_gender"] = "Female"; await update.message.reply_text("Filter: Female ✅"); return
    if text == "/filter_any":
        users[uid]["filter_gender"] = "Anyone"; await update.message.reply_text("Filter: Anyone ✅"); return
    if text == "/filter_bd":
        users[uid]["filter_country"] = "BD"; await update.message.reply_text("Filter: Only BD ✅"); return
    if text == "/filter_anycountry":
        users[uid]["filter_country"] = "Anywhere"; await update.message.reply_text("Filter: Any Country ✅"); return

    # --- ADMIN ---
    if uid == ADMIN_ID:
        if text.startswith("/ban "):
            target = int(text.split()[1]); banned.add(target)
            await update.message.reply_text(f"User {target} banned!"); return
        if text == "/stats":
            await update.message.reply_text(f"📊 Stats:\nTotal Users: {len(users)}\nChatting: {len(pairs)//2}\nWaiting: {len(waiting)}"); return
        if text.startswith("/broadcast "):
            msg = text.replace("/broadcast ", "")
            for u in list(users.keys()):
                try: await context.bot.send_message(u, f"📢 Admin:\n{msg}")
                except: pass
            await update.message.reply_text("Broadcast done!"); return
        if text.startswith("/givevip "):
            target = int(text.split()[1]); users[target]["vip"] = True
            await update.message.reply_text(f"User {target} VIP!"); return

    if uid in pairs:
        await context.bot.send_message(pairs[uid], f"💬 Stranger: {text}")
    else:
        await update.message.reply_text(T(uid, "send_first"), reply_markup=get_main(uid))

async def stop_chat(update, context, silent=False):
    uid = update.effective_user.id
    if uid in pairs:
        partner = pairs[uid]; del pairs[partner]; del pairs[uid]
        if not silent:
            await update.message.reply_text(T(uid, "chat_closed"), reply_markup=get_main(uid))
            await context.bot.send_message(partner, T(partner, "partner_left"))
    elif uid in waiting:
        waiting.remove(uid); await update.message.reply_text(T(uid, "chat_closed"))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()