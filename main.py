from flask import Flask
import threading, os
import os
import time
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.environ.get("TOKEN")
users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    if user_id not in users:
        users[user_id] = {"balance": 50, "last_mine": 0, "referrals": 0}
        if context.args:
            try:
                referrer = int(context.args[0])
                if referrer in users and referrer != user_id:
                    users[referrer]["balance"] += 50
                    users[referrer]["referrals"] += 1
            except: pass
        msg = f"Welcome {name} to BOOYAH COIN! 🎉\n\nNee Welcome Bonus: 50 BOOYAH\n\nPlay. Mine. Booyah!"
    else:
        msg = f"Welcome back {name}! 💪\nBalance: {users[user_id]['balance']} BOOYAH"
    keyboard = [
        [InlineKeyboardButton("⛏️ MINE", callback_data="mine")],
        [InlineKeyboardButton("💰 Balance", callback_data="balance"), InlineKeyboardButton("👥 Referral", callback_data="refer")],
        [InlineKeyboardButton("🏆 Leaderboard", callback_data="leader"), InlineKeyboardButton("💸 Withdraw", callback_data="withdraw")]
    ]
    await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if user_id not in users:
        users[user_id] = {"balance": 50, "last_mine": 0, "referrals": 0}
    data = query.data
    now = time.time()
    if data == "mine":
        if now - users[user_id]["last_mine"] >= 4*3600:
            users[user_id]["balance"] += 10
            users[user_id]["last_mine"] = now
            text = f"✅ Mined! +10 BOOYAH\nNew Balance: {users[user_id]['balance']}\n\nMalli 4 hours taruvatha ra mava!"
        else:
            left = int((4*3600 - (now - users[user_id]["last_mine"]))//60)
            text = f"⏳ Wait mava! Inka {left} mins undi."
    elif data == "balance":
        text = f"💰 Nee Balance: {users[user_id]['balance']} BOOYAH\nReferrals: {users[user_id]['referrals']}"
    elif data == "refer":
        link = f"https://t.me/booyahcoin_bot?start={user_id}"
        text = f"👥 Nee Referral Link:\n{link}\n\nOkkaru join ayithe neeku +50 BOOYAH!"
    elif data == "leader":
        top = sorted(users.items(), key=lambda x: x[1]["balance"], reverse=True)[:5]
        text = "🏆 Top Miners:\n" + "\n".join([f"{i+1}. User {uid} - {d['balance']}" for i, (uid, d) in enumerate(top)])
    elif data == "withdraw":
        bal = users[user_id]["balance"]
        if bal >= 1000:
            text = "💸 Withdraw Request Received!\nManam manual ga check chesi pampistham. Admin: @booyahinranked"
        else:
            text = f"❌ Min 1000 BOOYAH kavali. Neeku ippudu {bal} undi."
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [
        [InlineKeyboardButton("⛏️ MINE", callback_data="mine")],
        [InlineKeyboardButton("💰 Balance", callback_data="balance"), InlineKeyboardButton("👥 Referral", callback_data="refer")],
        [InlineKeyboardButton("🏆 Leaderboard", callback_data="leader"), InlineKeyboardButton("💸 Withdraw", callback_data="withdraw")]
    ]
    await query.edit_message_text("BOOYAH COIN - Main Menu", reply_markup=InlineKeyboardMarkup(keyboard))

web_app = Flask(__name__)
@web_app.route('/')
def home():
    return "Bot is Live!"

def run_web():
    web_app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

threading.Thread(target=run_web, daemon=True).start()
    
asyncio.set_event_loop(asyncio.new_event_loop())
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button, pattern="^(mine|balance|refer|leader|withdraw)$"))
app.add_handler(CallbackQueryHandler(back, pattern="^back$"))
app.run_polling()
