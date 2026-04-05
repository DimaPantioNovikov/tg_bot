import sqlite3
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes


conn = sqlite3.connect("schedule.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT,
    time TEXT,
    subject TEXT
)
""")
conn.commit()


days = [
    "понеділок", "вівторок", "середа",
    "четвер", "пятниця", "субота", "неділя"
]



async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт!\n\n"
        "Додати розклад:\n"
        "день час предмет\n"
        "Приклад:\n"
        "понеділок 10:30 Python\n\n"
        "/show - показати розклад\n"
        "/clear - очистити все"
    )

async def add_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.split()

    if len(text) < 3:
        await update.message.reply_text("Неправильний формат!")
        return

    day = text[0].lower()
    time = text[1]
    subject = " ".join(text[2:])

    if day not in days:
        await update.message.reply_text("Невірний день тижня!")
        return

    cursor.execute(
        "INSERT INTO schedule (day, time, subject) VALUES (?, ?, ?)",
        (day, time, subject)
    )
    conn.commit()

    await update.message.reply_text(" Додано!")

async def show_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = ""

    for day in days:
        cursor.execute(
            "SELECT time, subject FROM schedule WHERE day=? ORDER BY time",
            (day,)
        )
        lessons = cursor.fetchall()

        if lessons:
            result += f"\n--- {day.upper()} ---\n"
            for time, subject in lessons:
                result += f"{time} - {subject}\n"

    if result == "":
        result = "Розклад пустий"

    await update.message.reply_text(result)

async def clear_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cursor.execute("DELETE FROM schedule")
    conn.commit()
    await update.message.reply_text("🗑 Розклад очищено!")


app = ApplicationBuilder().token("8218292630:AAEqC_BEHZts95dudoEkFQbY3m5FyYYKhrs").build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("show", show_schedule))
app.add_handler(CommandHandler("clear", clear_schedule))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, add_schedule))

app.run_polling()