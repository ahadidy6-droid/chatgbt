import asyncio
import json
import logging
import threading
from flask import Flask, jsonify
from importlib import import_module, reload
from threading import Thread
from highrise.__main__ import *

logging.basicConfig(
    filename="bot_errors.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

class RunBot:
    def __init__(self, room_id, bot_token, bot_file, bot_class):
        self.room_id = room_id
        self.bot_token = bot_token
        self.bot_file = bot_file
        self.bot_class = bot_class
        self.bot_instance = None
        self.bot_ready = False
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.load_bot_instance()

    def load_bot_instance(self):
        try:
            logging.info("🔄 إعادة تحميل كود البوت...")
            self.bot_module = import_module(self.bot_file)
            reload(self.bot_module)
            self.bot_instance = getattr(self.bot_module, self.bot_class)(
                self.room_id, self.bot_token
            )
            self.bot_ready = True
            logging.info("✅ تم تحميل البوت بنجاح!")
        except Exception as e:
            self.bot_ready = False
            logging.error(f"❌ خطأ أثناء تحميل البوت: {str(e)}")

    async def start_bot(self):
        retry_count = 0
        while True:
            if self.bot_ready:
                try:
                    logging.info("🚀 تشغيل البوت...")
                    await main([BotDefinition(self.bot_instance, self.room_id, self.bot_token)])
                    retry_count = 0
                except Exception as e:
                    logging.error(f"❌ خطأ في البوت: {str(e)}. إعادة المحاولة...")
                    retry_count += 1
                    await asyncio.sleep(min(5 * retry_count, 60))
                    self.load_bot_instance()
            else:
                logging.error("⚠️ البوت غير جاهز. محاولة إعادة التحميل...")
                await asyncio.sleep(3)
                self.load_bot_instance()

    def run(self):
        asyncio.run(self.start_bot())

def start_bot():
    with open("config.json") as f:
        config = json.load(f)
    return RunBot(config["room_id"], config["bot_token"], config["bot_file"], config["bot_class"])

if __name__ == "__main__":
    bot_instance = start_bot()
    bot_instance.run()
