import os
import logging
import discord
from discord.ext import commands, tasks
import random, asyncio, json, pytz
from datetime import datetime

handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)-8s %(name)-15s %(message)s'))
logging.basicConfig(level=logging.INFO, handlers=[handler])

intents = discord.Intents.default()
intents.members = True
intents.guilds = True
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="_", intents=intents, help_command=None)

MINIGAME_CHANNEL_ID = 1403117982334586880
COINS_FILE = "coins.json"
ALGERIA_TZ = pytz.timezone("Africa/Algiers")

Minute_REWARD = 30
DAILY_REWARD = 110

def normalize(s: str) -> str:
    if not isinstance(s, str):
        return ""
    return ''.join(c for c in s.lower().strip() if c.isalnum() or c.isspace())

def load_coins():
    if not os.path.exists(COINS_FILE):
        return {}
    try:
        with open(COINS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f) or {}
        return {str(k): int(v) for k, v in data.items()}
    except Exception as e:
        print('Error loading coins.json:', e)
        return {} 

def save_coins(coins: dict):
    try:
        with open(COINS_FILE, 'w', encoding='utf-8') as f:
            json.dump(coins, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print('Error saving coins.json:', e)

# QUEST LISTS (generated)
english_quests = [{"question": "What has many keys but can’t open a single lock?", "answers": ["piano", "a piano"]}, {"question": "What gets wetter as it dries?", "answers": ["towel", "a towel"]}, {"question": "What has a neck but no head?", "answers": ["bottle", "a bottle"]}, {"question": "What goes up but never comes down?", "answers": ["age", "your age"]}, {"question": "What has to be broken before you can use it?", "answers": ["egg", "an egg"]}, {"question": "I’m tall when I’m young, and short when I’m old. What am I?", "answers": ["candle", "a candle"]}, {"question": "What has one eye but cannot see?", "answers": ["needle", "a needle"]}, {"question": "The more of me you take, the more you leave behind. What am I?", "answers": ["footsteps", "steps", "footstep"]}, {"question": "What belongs to you but is used more by others?", "answers": ["your name", "name"]}, {"question": "What has hands but can’t clap?", "answers": ["clock", "a clock"]}, {"question": "I have cities, but no houses. What am I?", "answers": ["map", "a map"]}, {"question": "What has words but never speaks?", "answers": ["book", "a book"]}, {"question": "What can travel around the world while staying in a corner?", "answers": ["stamp", "a stamp"]}, {"question": "The more you take, the bigger I get. What am I?", "answers": ["hole", "a hole"]}, {"question": "What runs but never walks?", "answers": ["water", "a river", "river"]}, {"question": "What has legs but doesn’t walk?", "answers": ["table", "a table"]}, {"question": "What has ears but cannot hear?", "answers": ["corn", "a corn", "corn on the cob"]}, {"question": "What is always in front of you but can’t be seen?", "answers": ["future", "the future"]}, {"question": "What starts empty but gets letters as time goes on?", "answers": ["mailbox", "a mailbox", "postbox"]}, {"question": "What is so fragile that saying its name breaks it?", "answers": ["silence", "the silence"]}, {"question": "What gets sharper the more you use it?", "answers": ["brain", "your brain", "mind"]}, {"question": "What has an eye but cannot see?", "answers": ["hurricane", "a hurricane", "needle"]}, {"question": "What goes up and down but never moves?", "answers": ["stairs", "a staircase", "staircase"]}, {"question": "What has a bed but never sleeps?", "answers": ["river", "a river"]}, {"question": "What has teeth but cannot bite?", "answers": ["comb", "a comb"]}, {"question": "I am always hungry and must be fed, but if you give me water I die. What am I?", "answers": ["fire", "a fire"]}, {"question": "What comes down but never goes up?", "answers": ["rain", "the rain"]}, {"question": "The more you share me, the less I am. What am I?", "answers": ["secret", "a secret"]}, {"question": "What has a ring but no finger?", "answers": ["telephone", "phone", "telephone"]}, {"question": "What kind of room has no doors or windows?", "answers": ["mushroom", "a mushroom"]}, {"question": "What can you break without touching?", "answers": ["promise", "a promise"]}, {"question": "What is always running but never tired?", "answers": ["time", "the time"]}, {"question": "What has four fingers and a thumb but isn’t alive?", "answers": ["glove", "a glove"]}, {"question": "What is black when it’s clean and white when it’s dirty?", "answers": ["chalkboard", "blackboard", "chalk board"]}, {"question": "What has an end but no beginning?", "answers": ["stick", "a stick"]}, {"question": "What is always moving but never arrives?", "answers": ["horizon", "the horizon"]}, {"question": "What comes once in a minute, twice in a moment, but never in a thousand years?", "answers": ["m", "letter m", "the letter m"]}, {"question": "What has holes but still holds water?", "answers": ["sponge", "a sponge"]}, {"question": "What comes at night but leaves by morning?", "answers": ["stars", "the stars"]}, {"question": "What has one head, one foot, and four legs?", "answers": ["bed", "a bed"]}, {"question": "What has wings but cannot fly?", "answers": ["penguin", "a penguin"]}, {"question": "What can be cracked, made, told, and played?", "answers": ["joke", "a joke"]}, {"question": "What has skin but no bones?", "answers": ["drum", "a drum"]}, {"question": "What comes after Friday but before Sunday?", "answers": ["saturday", "Saturday"]}, {"question": "What can run but has no legs?", "answers": ["water", "a river"]}, {"question": "What has eyes but cannot see?", "answers": ["potato", "a potato"]}, {"question": "What has a face but no mouth?", "answers": ["clock", "a clock"]}, {"question": "What has a spine but no bones?", "answers": ["book", "a book"]}, {"question": "What has a mouth but doesn’t eat?", "answers": ["river", "a river"]}, {"question": "What has light but no heat?", "answers": ["moon", "the moon"]}, {"question": "What has branches but no leaves?", "answers": ["bank", "a bank"]}, {"question": "What flies without wings?", "answers": ["time", "time"]}, {"question": "What has feet but no legs?", "answers": ["ruler", "a ruler"]}, {"question": "What is lighter than a feather but the strongest man can’t hold it for long?", "answers": ["breath", "your breath", "breath"]}, {"question": "What has a head, a tail, but no body?", "answers": ["coin", "a coin"]}, {"question": "What has a shell but is not alive?", "answers": ["egg", "an egg"]}, {"question": "What has stripes but no clothes?", "answers": ["zebra", "a zebra"]}, {"question": "What has a crown but no kingdom?", "answers": ["king card", "king card", "playing card"]}, {"question": "What has veins but no blood?", "answers": ["leaf", "a leaf"]}, {"question": "What has a key but no lock?", "answers": ["keyboard", "a keyboard", "piano"]}, {"question": "What has an engine but no wheels?", "answers": ["airplane", "an airplane", "plane"]}, {"question": "What has numbers but can’t count?", "answers": ["calculator", "a calculator"]}, {"question": "What has windows but no glass?", "answers": ["computer", "a computer"]}, {"question": "What has pages but no cover?", "answers": ["notebook", "a notebook", "book"]}, {"question": "What has milk but no cow?", "answers": ["coconut", "a coconut"]}, {"question": "What has roots but is not a plant?", "answers": ["problem", "a problem"]}, {"question": "What has fur but isn’t an animal?", "answers": ["coat", "a coat"]}, {"question": "What has wheels but can’t move?", "answers": ["toy car", "a toy car", "model car"]}, {"question": "What has a belt but no pants?", "answers": ["car", "a car"]}, {"question": "What has songs but no voice?", "answers": ["radio", "a radio"]}, {"question": "What has horns but doesn’t beep?", "answers": ["bull", "a bull"]}, {"question": "What has a body but no soul?", "answers": ["statue", "a statue"]}, {"question": "What has bark but no bite?", "answers": ["tree", "a tree"]}, {"question": "What has an address but no house?", "answers": ["email", "an email address", "email"]}, {"question": "What has a lens but no eye?", "answers": ["camera", "a camera"]}, {"question": "What has buttons but no shirt?", "answers": ["remote", "a remote control", "remote"]}, {"question": "What has locks but no hair?", "answers": ["canal", "a canal"]}, {"question": "What has a screen but no face?", "answers": ["tv", "television", "tv"]}, {"question": "What has metal but is not a tool?", "answers": ["coin", "a coin"]}, {"question": "Trivia #80: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #81: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #82: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #83: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #84: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #85: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #86: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #87: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #88: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #89: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #90: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #91: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #92: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #93: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #94: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #95: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #96: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #97: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #98: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #99: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}, {"question": "Trivia #100: Which planet is known as the Red Planet?", "answers": ["mars", "the planet mars"]}]
arabic_quests = [{"question": "شيء يُكتب ولا يُقرأ، ما هو؟", "answers": ["القلم", "قلم"]}, {"question": "شيء له أوراق وما هو بنبات، له جلد وما هو بحيوان، ما هو؟", "answers": ["الكتاب", "كتاب"]}, {"question": "شيء إذا وضعناه في الثلاجة لا يبرد، ما هو؟", "answers": ["الفلفل", "الفلفل الحار"]}, {"question": "شيء إذا أكلت نصفه تموت، وإذا أكلته كله تعيش، ما هو؟", "answers": ["سمسم", "السمسم"]}, {"question": "شيء كلما أخذت منه كبر، ما هو؟", "answers": ["الحفرة", "حفرة"]}, {"question": "شيء يسمع ولا يرى وإذا نطقت اسمه انكسر، ما هو؟", "answers": ["الصمت", "سكات"]}, {"question": "له رأس ولا عينين، ما هو؟", "answers": ["الدبوس", "دبوس"]}, {"question": "شيء يسير بلا رجلين، ولا يدخل إلا بالأذنين، ما هو؟", "answers": ["الصوت", "صوت"]}, {"question": "شيء موجود في كل بيت بلا روح ولا حياة، ما هو؟", "answers": ["الكرسي", "كرسي"]}, {"question": "له عين ولا يرى، ما هو؟", "answers": ["الإبرة", "ابرة"]}, {"question": "شيء تراه ولا يراك، ما هو؟", "answers": ["المرآة", "مرآة"]}, {"question": "شيء إذا شرب مات وإذا أكل عاش، ما هو؟", "answers": ["النار", "النار"]}, {"question": "شيء إذا دخل الماء ضاع، ما هو؟", "answers": ["الملح", "الملح"]}, {"question": "شيء يطير بلا جناحين ويبكي بلا عينين، ما هو؟", "answers": ["السحاب", "السحب"]}, {"question": "شيء يزيد ولا ينقص، ما هو؟", "answers": ["العمر", "العمر"]}, {"question": "شيء لا يتكلم وإذا أكل صدق، ما هو؟", "answers": ["الساعة", "ساعة"]}, {"question": "شيء تأكل منه ولا يؤكل، ما هو؟", "answers": ["الطبق", "طبق"]}, {"question": "شيء إذا جاع أكل نفسه، ما هو؟", "answers": ["الشمعة", "شمعة"]}, {"question": "شيء لا يدخل النار ولا يبتل بالماء، ما هو؟", "answers": ["الظل", "ظل"]}, {"question": "شيء صغير لو أضفت له نقطة كبر، ما هو؟", "answers": ["النقطة", "نقطة"]}, {"question": "شيء لا يمشي إلا بالضرب، ما هو؟", "answers": ["المسمار", "مسمار"]}, {"question": "شيء أوله عين وآخره ماء، ما هو؟", "answers": ["العين", "العين"]}, {"question": "شيء يتحرك دون روح، ما هو؟", "answers": ["الساعة", "ساعة"]}, {"question": "شيء يزيد كلما نقص، ما هو؟", "answers": ["الحفرة", "حفرة"]}, {"question": "شيء إذا أخذت منه زاد، ما هو؟", "answers": ["العلم", "العلم"]}, {"question": "شيء لا يتكلم وإذا لمسته صرخ، ما هو؟", "answers": ["الجرس", "جرس"]}, {"question": "شيء يزرع في الأرض لكنه ليس نباتًا، ما هو؟", "answers": ["المسمار", "مسمار"]}, {"question": "شيء لا يؤكل في الليل أبدًا، ما هو؟", "answers": ["الفطور", "الفطور"]}, {"question": "شيء تسمعه ولا تراه وإذا رأيته لا تسمعه، ما هو؟", "answers": ["الرعد", "الرعد"]}, {"question": "شيء في السماء وليس في الماء، ما هو؟", "answers": ["النجوم", "نجوم"]}, {"question": "شيء له أسنان ولا يعض، ما هو؟", "answers": ["المشط", "مشط"]}, {"question": "شيء ليس له بداية ولا نهاية، ما هو؟", "answers": ["الدائرة", "دائرة"]}, {"question": "شيء يحملك ولا تراه، ما هو؟", "answers": ["الهواء", "هواء"]}, {"question": "شيء لا يتعب من السفر، ما هو؟", "answers": ["الطريق", "طريق"]}, {"question": "شيء يدخل ولا يخرج، ما هو؟", "answers": ["العمر", "العمر"]}, {"question": "شيء من نار ولا يحترق، ما هو؟", "answers": ["الشمس", "شمس"]}, {"question": "شيء إذا وضعته في الماء غرق، ما هو؟", "answers": ["الحجر", "حجر"]}, {"question": "شيء إذا ذكرته كسرته، ما هو؟", "answers": ["الصمت", "صمت"]}, {"question": "شيء يدخل في الأذن ولا تراه، ما هو؟", "answers": ["الصوت", "صوت"]}, {"question": "شيء إذا مشى قطع وإذا وقف سقط، ما هو؟", "answers": ["القلم", "قلم"]}, {"question": "شيء له قلب ولا ينبض، ما هو؟", "answers": ["الكتاب", "كتاب"]}, {"question": "شيء موجود في الليل ولا يوجد في النهار، ما هو؟", "answers": ["الحرف ل", "حرف ل"]}, {"question": "شيء لا يدخل إلا إذا خرج غيره، ما هو؟", "answers": ["النَفَس", "نَفَس", "نفس"]}, {"question": "سؤال معلومات #44: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #45: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #46: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #47: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #48: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #49: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #50: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #51: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #52: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #53: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #54: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #55: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #56: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #57: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #58: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #59: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #60: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #61: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #62: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #63: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #64: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #65: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #66: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #67: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #68: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #69: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #70: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #71: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #72: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #73: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #74: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #75: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #76: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #77: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #78: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #79: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #80: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #81: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #82: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #83: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #84: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #85: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #86: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #87: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #88: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #89: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #90: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #91: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #92: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #93: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #94: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #95: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #96: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #97: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #98: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #99: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}, {"question": "سؤال معلومات #100: ما هي عاصمة فرنسا؟", "answers": ["باريس", "paris"]}]

@tasks.loop(minutes=30)
async def thirty_min_coin_quest():
    channel = bot.get_channel(MINIGAME_CHANNEL_ID)
    if not channel:
        return

    quest = random.choice(english_quests + arabic_quests)
    question = quest['question']
    answers = [normalize(a) for a in quest.get('answers', [])]
    reward_coins = Minute_REWARD

    quest_message = await channel.send(
        f"🧩 **Quest Time!**\n{question}\n\n💰 Reward: {reward_coins} coins\n⏳ You have 60 seconds to answer!"
    )

    def check(m: discord.Message):
        if m.channel != channel or m.author.bot:
            return False
        content = normalize(m.content)
        for a in answers:
            if a and a in content:
                return True
        return False

    try:
        msg = await bot.wait_for('message', check=check, timeout=60.0)
        coins = load_coins()
        user_id = str(msg.author.id)
        coins[user_id] = coins.get(user_id, 0) + reward_coins
        save_coins(coins)
        await channel.send(f"✅ {msg.author.mention} got it right! +{reward_coins} coins 🎉")
    except asyncio.TimeoutError:
        try:
            await quest_message.delete()
        except discord.NotFound:
            pass
        answer_msg = await channel.send(
            "⏳ No one answered! The correct answers were: **{}**.\\nSee you in the next 30 mins 👋".format(', '.join(quest.get('answers', [])))
        )
        await asyncio.sleep(300)
        try:
            await answer_msg.delete()
        except discord.NotFound:
            pass

@tasks.loop(minutes=1)
async def daily_drop():
    now = datetime.now(ALGERIA_TZ)
    if now.hour == 17 and now.minute == 0:
        channel = bot.get_channel(MINIGAME_CHANNEL_ID)
        if channel:
            reward_coins = DAILY_REWARD
            await channel.send(f"🎁 **Daily Reward!**\\nClaim your daily bonus of {reward_coins} coins!")

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    if not thirty_min_coin_quest.is_running():
        thirty_min_coin_quest.start()
    if not daily_drop.is_running():
        daily_drop.start()

bot.run(os.getenv('DISCORD_TOKEN'))
