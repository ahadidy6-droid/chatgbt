from discord.ext.commands.bot import logging
from highrise import (
    BaseBot,
    Highrise,
    __main__
)
from highrise.models import (
    AnchorPosition,
    ChannelEvent,
    ChannelRequest,
    ChatRequest,
    CurrencyItem,
    EmoteEvent,
    EmoteRequest,
    Error,
    FloorHitRequest,
    GetRoomUsersRequest,
    GetWalletRequest,
    IndicatorRequest,
    Item,
    Position,
    Reaction,
    ReactionEvent,
    ReactionRequest,
    SessionMetadata,
    TeleportRequest,
    TipReactionEvent,
    User
)

import json 
import time
from math import sqrt
import random
import asyncio
from emotes import emote_mapping, secili_emote, paid_emotes
import pytz
from datetime import datetime
import re
from ability.come import come_command
from typing import Any, Dict, List, Optional, Tuple, Union
from ability.uptime import uptime_command


import openai

# أضف مفتاح API الخاص بك هنا
OPENAI_API_KEY = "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"






name_ad = ["ABO_GHAITH"]
class BotDefinition:

    def __init__(self, bot, room_id, api_token):
      self.bot = bot
      self.room_id = room_id
      self.api_token = api_token
      self.following_username = None
      self.emote_looping = True
      self.user_emote_loops = {}
      self.loop_task = None
      self.looping_dance = {}    
      self.user_bets = {}  # لتعقب المبالغ التي يدفعها اللاعبون
      self.awaiting_tip = {}
      self.awaiting_number = {}        
      self.stop_delayed_messages_received = False
      self.bot_loop_task = None
      self.lock = asyncio.Lock()  # قفل لضمان التزامن
      self.dance_loop_running = False
      self.dance_loop_task = None
      self.delayed_message_task = None
      self.start_time = time.time()
      self.paid_emotes = {}
      self.secili_emote = {}
      self.highrise = None
      self.position_tasks = {}
      self.logger = logging.getLogger(__name__)
      logging.basicConfig(level=logging.INFO)




class MyBot(BaseBot):
  def __init__(self, bot, room_id, api_token):
    self.bot = bot
    self.room_id = room_id
    self.api_token = api_token
    self.following_username = None
    super().__init__()
    self.user_positions = {}
    self.emote_looping = True
    self.user_emote_loops = {}
    self.loop_task = None
    self.looping_dance = {}
    self.user_bets = {}  # لتعقب المبالغ التي يدفعها اللاعبون
    self.awaiting_tip = {}
    self.awaiting_number = {}
    self.stop_delayed_messages_received = False
    self.bot_loop_task = None
    self.lock = asyncio.Lock()  # قفل لضمان التزامن
    self.delayed_message_task = None
    self.start_time = time.time()
    self.paid_emotes = {}
    self.secili_emote = {}
    self.logger = logging.getLogger(__name__)
    logging.basicConfig(level=logging.INFO)
    self.dance_loop_running = False
    self.dance_loop_task = None
    self.reaction_loop_running = False
    self.bot_position = None
    self.available_emojis = ["heart"]  # قم بتحديث الرموز التعبيرية المتاحة
    self.position_tasks = {}


  async def on_start(self, session_metadata):
        logging.info("✅ البوت بدأ العمل بنجاح!")
        self.bot_ready = True
        await self.highrise.chat("✅ البوت متصل وجاهز!")
  
        try:
            # السير إلى الموقع المحدد
            await self.highrise.walk_to(Position(18, 1, 5, "FrontRight"))
            self.uptime = time.time()
    
        except Exception as e:
            print(f"Error in on_start: {e}")
  



 


  async def on_chat(self, user: User, message: str) -> None:
        if user.username == "__Egypt__":  # تجنب الرد على نفسه
            return

        response = await self.get_chatgpt_response(message)
        if response:
            await self.highrise.chat(f"@{user.username} {response}")



  async def get_chatgpt_response(self, prompt: str) -> str:
    try:
        openai.api_key = OPENAI_API_KEY
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        return response["choices"][0]["message"]["content"]
    except Exception as e:
        logging.error(f"❌ خطأ في OpenAI API: {e}")
        return "حدث خطأ أثناء الحصول على الرد."

  

 