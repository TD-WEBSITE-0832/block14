import asyncio
import random
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Bot tokenini shu yerga qo'ying
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# O'yin holatlarini saqlash
user_games = {}

# O'yin maydoni o'lchami
GRID_SIZE = 8

class SnakeGame:
    def __init__(self):
        self.snake = [(4, 4)]  # Ilon boshlang'ich pozitsiyasi
        self.direction = "RIGHT"
        self.food = self._place_food()
        self.score = 0
        self.game_over = False
    
    def _place_food(self):
        while True:
            food = (random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1))
            if food not in self.snake:
                return food
    
    def move(self):
        if self.game_over:
            return False
        
        head = self.snake[0]
        if self.direction == "UP":
            new_head = (head[0] - 1, head[1])
        elif self.direction == "DOWN":
            new_head = (head[0] + 1, head[1])
        elif self.direction == "LEFT":
            new_head = (head[0], head[1] - 1)
        else:  # RIGHT
            new_head = (head[0], head[1] + 1)
        
        # Chegarani tekshirish
        if (new_head[0] < 0 or new_head[0] >= GRID_SIZE or 
            new_head[1] < 0 or new_head[1] >= GRID_SIZE):
            self.game_over = True
            return False
        
        # O'ziga urilishni tekshirish
        if new_head in self.snake:
            self.game_over = True
            return False
        
        self.snake.insert(0, new_head)
        
        # Ovqat yeyish
        if new_head == self.food:
            self.score += 10
            self.food = self._place_food()
        else:
            self.snake.pop()
        
        return True
    
    def change_direction(self, new_direction):
        opposite = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
        if opposite.get(new_direction) != self.direction:
            self.direction = new_direction
    
    def get_board(self):
        board = [["⬜" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # Ovqatni chizish
        board[self.food[0]][self.food[1]] = "🍎"
        
        # Ilonni chizish
        for i, segment in enumerate(self.snake):
            if i == 0:
                board[segment[0]][segment[1]] = "🐍"  # Bosh
            else:
                board[segment[0]][segment[1]] = "🟢"  # Tanasi
        
        return "\n".join(["".join(row) for row in board])

def get_game_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬆️", callback_data="move_UP")
        ],
        [
            InlineKeyboardButton(text="⬅️", callback_data="move_LEFT"),
            InlineKeyboardButton(text="⬇️", callback_data="move_DOWN"),
            InlineKeyboardButton(text="➡️", callback_data="move_RIGHT")
        ],
        [
            InlineKeyboardButton(text="🔄 Yangilash", callback_data="game_restart")
        ]
    ])
    return keyboard

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🐍 ILON O'YINI\n\n"
        "O'yinni boshlash uchun /play buyrug'ini yuboring!\n\n"
        "📋 Qoidalar:\n"
        "• Ilonni yuqori, past, chap, o'ng tugmalar bilan boshqaring\n"
        "• 🍎 olmani yeb ochko to'plang\n"
        "• Devorga yoki o'zingizga urilmang!",
        parse_mode="HTML"
    )

@dp.message(Command("play"))
async def cmd_play(message: types.Message):
    user_id = message.from_user.id
    game = SnakeGame()
    user_games[user_id] = game
    
    board = game.get_board()
    await message.answer(
        f"🐍 ILON O'YINI\n\n"
        f"{board}\n\n"
        f"⭐ Ochko: {game.score}\n\n"
        f"Yo'nalishni tanlang:",
        reply_markup=get_game_keyboard()
    )

@dp.callback_query(lambda c: c.data.startswith("move_"))
async def process_move(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    
    if user_id not in user_games:
        await callback_query.answer("O'yin boshlanmagan! /play buyrug'ini yuboring.")
        return
    
    game = user_games[user_id]
    direction = callback_query.data.replace("move_", "")
    
    game.change_direction(direction)
    game.move()
    
    board = game.get_board()
    
    if game.game_over:
        await callback_query.message.edit_text(
            f"💀 O'YIN TUGADI!\n\n"
            f"{board}\n\n"
            f"⭐ Yakuniy ochko: {game.score}\n\n"
            f"Qayta o'ynash uchun /play",
            reply_markup=None
        )
        del user_games[user_id]
    else:
        await callback_query.message.edit_text(
            f"🐍 ILON O'YINI\n\n"
            f"{board}\n\n"
            f"⭐ Ochko: {game.score}\n\n"
            f"Yo'nalishni tanlang:",
            reply_markup=get_game_keyboard()
        )
    
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "game_restart")
async def process_restart(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    game = SnakeGame()
    user_games[user_id] = game
    
    board = game.get_board()
    await callback_query.message.edit_text(
        f"🐍 ILON O'YINI\n\n"
        f"{board}\n\n"
        f"⭐ Ochko: {game.score}\n\n"
        f"Yo'nalishni tanlang:",
        reply_markup=get_game_keyboard()
    )
    await callback_query.answer("O'yin yangilandi!")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    print("Bot ishga tushdi...")
    print("Bot tokenini snake_bot.py faylida BOT_TOKEN o'zgaruvchisiga qo'ying!")
    asyncio.run(main())
