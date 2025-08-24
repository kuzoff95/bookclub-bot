import os
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, ContextTypes, ConversationHandler, filters

# Подставляем ваш токен
TOKEN = "8303703054:AAHO1Wl2QvRpVNxJfWLPtYSEo8ihz0lFV7U"

ASK_INTRO = 1  # состояние диалога

# Функция приветствия новых участников
async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.new_chat_members:
        for user in update.message.new_chat_members:
            if user.is_bot:
                continue
            mention = user.mention_html()
            text = (
                f"👋 Добро пожаловать в чат книжного клуба «Почитаемое место», {mention}!\n\n"
                "Здесь мы собираемся, чтобы обсуждать книги, делиться впечатлениями и находить единомышленников.\n\n"
                "Расскажите о себе:\n"
                "— Какой вы читатель? (классику, современную прозу, нон-фикшн, фантастику, поэзию и т. д.)\n"
                "— Что хотели бы найти для себя в клубе?\n"
                "— Какие у вас ожидания от участия?\n\n"
                "Мы ценим уважительное общение, открытость и любовь к книгам."
            )
            await update.effective_chat.send_message(text, parse_mode="HTML")

# Команда /introduce для оформления представления
async def introduce_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = (
        "Напишите одним сообщением о себе:\n"
        "— Какой вы читатель\n"
        "— Что ищете в клубе\n"
        "— Какие у вас ожидания от участия\n\n"
        "Когда будете готовы — пришлите текст, и я красиво оформлю его в общий чат."
    )
    await update.message.reply_text(prompt)
    return ASK_INTRO

async def introduce_receive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    mention = user.mention_html()
    intro_text = update.message.text.strip()
    msg = f"📝 Представляется {mention}:\n{intro_text}"
    await update.effective_chat.send_message(msg, parse_mode="HTML")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ок, отменили. Можно написать /introduce позже.")
    return ConversationHandler.END

def main():
    app = Application.builder().token(TOKEN).build()

    # Приветствие новых участников
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_member))

    # Диалог /introduce
    conv = ConversationHandler(
        entry_points=[CommandHandler("introduce", introduce_start)],
        states={ASK_INTRO: [MessageHandler(filters.TEXT & ~filters.COMMAND, introduce_receive)]},
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )
    app.add_handler(conv)

    app.run_polling()

if __name__ == "__main__":
    main()
