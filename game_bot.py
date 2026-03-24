import asyncio
import random
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Bot tokenini shu yerga qo'ying
BOT_TOKEN = "8759515297:AAEM1inbH9sgfd5bgwP1jP8rKT6RqQk3oas"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# O'yin holatlarini saqlash
user_games = {}

# ========== ILON O'YINI ==========
class SnakeGame:
    def __init__(self):
        self.grid_size = 8
        self.snake = [(4, 4)]
        self.direction = "RIGHT"
        self.food = self._place_food()
        self.score = 0
        self.game_over = False
    
    def _place_food(self):
        while True:
            food = (random.randint(0, self.grid_size-1), random.randint(0, self.grid_size-1))
            if food not in self.snake:
                return food
    
    def move(self):
        if self.game_over:
            return False
        
        head = self.snake[0]
        moves = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
        dy, dx = moves[self.direction]
        new_head = (head[0] + dy, head[1] + dx)
        
        # Chegarani tekshirish
        if not (0 <= new_head[0] < self.grid_size and 0 <= new_head[1] < self.grid_size):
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
        board = [["⬜" for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        board[self.food[0]][self.food[1]] = "🍎"
        for i, segment in enumerate(self.snake):
            board[segment[0]][segment[1]] = "🐍" if i == 0 else "🟢"
        return "\n".join(["".join(row) for row in board])

# ========== RACING CAR O'YINI ==========
class RacingGame:
    def __init__(self):
        self.width = 7
        self.height = 10
        self.player_x = 3
        self.score = 0
        self.speed = 1
        self.game_over = False
        self.obstacles = []  # [(y, x), ...]
        self.coins = []
    
    def spawn_obstacle(self):
        x = random.randint(0, self.width - 1)
        self.obstacles.append((0, x))
    
    def spawn_coin(self):
        if random.random() < 0.3:
            x = random.randint(0, self.width - 1)
            self.coins.append((0, x))
    
    def move(self):
        if self.game_over:
            return False
        
        # To'siqlarni tushirish
        new_obstacles = []
        for y, x in self.obstacles:
            if y + 1 < self.height:
                new_obstacles.append((y + 1, x))
        self.obstacles = new_obstacles
        
        # Tangalarni tushirish
        new_coins = []
        for y, x in self.coins:
            if y + 1 < self.height:
                new_coins.append((y + 1, x))
            else:
                self.score += 5  # Tanga yig'ildi
        self.coins = new_coins
        
        # Yangi to'siq va tanga yaratish
        if random.random() < 0.4:
            self.spawn_obstacle()
        self.spawn_coin()
        
        # Urilishni tekshirish
        if (self.height - 1, self.player_x) in self.obstacles:
            self.game_over = True
            return False
        
        self.score += 1
        return True
    
    def move_player(self, direction):
        if direction == "LEFT" and self.player_x > 0:
            self.player_x -= 1
        elif direction == "RIGHT" and self.player_x < self.width - 1:
            self.player_x += 1
    
    def get_board(self):
        board = [["⬛" for _ in range(self.width)] for _ in range(self.height)]
        
        # Yo'l chizish
        for y in range(self.height):
            for x in range(self.width):
                if x == 0 or x == self.width - 1:
                    board[y][x] = "🟫"  # Chegara
                else:
                    board[y][x] = "⬜"  # Yo'l
        
        # Tangalarni chizish
        for y, x in self.coins:
            if 0 <= y < self.height:
                board[y][x] = "🪙"
        
        # To'siqlarni chizish
        for y, x in self.obstacles:
            if 0 <= y < self.height:
                board[y][x] = "🚧"
        
        # Mashinani chizish
        board[self.height - 1][self.player_x] = "🏎️"
        
        return "\n".join(["".join(row) for row in board])

# ========== KLAVIATURALAR ==========
def get_snake_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬆️", callback_data="snake_UP")],
        [
            InlineKeyboardButton(text="⬅️", callback_data="snake_LEFT"),
            InlineKeyboardButton(text="⬇️", callback_data="snake_DOWN"),
            InlineKeyboardButton(text="➡️", callback_data="snake_RIGHT")
        ],
        [InlineKeyboardButton(text="🔄 Yangilash", callback_data="snake_restart")]
    ])

def get_racing_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬅️ Chapga", callback_data="race_LEFT"),
            InlineKeyboardButton(text="➡️ O'ngga", callback_data="race_RIGHT")
        ],
        [InlineKeyboardButton(text="🔄 Yangilash", callback_data="race_restart")]
    ])

def get_main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🐍 Ilon O'yini", callback_data="menu_snake"),
            InlineKeyboardButton(text="🏎️ Racing Car", callback_data="menu_racing")
        ]
    ])

# ========== KOMANDALAR ==========
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🎮 O'YINLAR BOTIGA XUSH KELIBSIZ!\n\n"
        "Quyidagi o'yinlardan birini tanlang:",
        reply_markup=get_main_keyboard()
    )

@dp.message(Command("play"))
async def cmd_play(message: types.Message):
    await cmd_start(message)

# ========== MENYU CALLBACK ==========
@dp.callback_query(lambda c: c.data == "menu_snake")
async def menu_snake(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    game = SnakeGame()
    user_games[user_id] = {"type": "snake", "game": game}
    
    await callback_query.message.edit_text(
        f"🐍 ILON O'YINI\n\n"
        f"{game.get_board()}\n\n"
        f"⭐ Ochko: {game.score}\n\n"
        f"Yo'nalishni tanlang:",
        reply_markup=get_snake_keyboard()
    )
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "menu_racing")
async def menu_racing(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    game = RacingGame()
    user_games[user_id] = {"type": "racing", "game": game}
    
    await callback_query.message.edit_text(
        f"🏎️ RACING CAR\n\n"
        f"{game.get_board()}\n\n"
        f"⭐ Ochko: {game.score}\n\n"
        f"Mashinani boshqaring:",
        reply_markup=get_racing_keyboard()
    )
    await callback_query.answer()

# ========== ILON O'YINI CALLBACK ==========
@dp.callback_query(lambda c: c.data.startswith("snake_"))
async def process_snake(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    action = callback_query.data.replace("snake_", "")
    
    if action == "restart":
        await menu_snake(callback_query)
        return
    
    if user_id not in user_games or user_games[user_id]["type"] != "snake":
        await callback_query.answer("O'yin boshlanmagan!")
        return
    
    game = user_games[user_id]["game"]
    game.change_direction(action)
    game.move()
    
    if game.game_over:
        await callback_query.message.edit_text(
            f"💀 O'YIN TUGADI!\n\n"
            f"{game.get_board()}\n\n"
            f"⭐ Yakuniy ochko: {game.score}\n\n"
            f"🔄 Yangilash tugmasini bosing",
            reply_markup=get_snake_keyboard()
        )
        del user_games[user_id]
    else:
        await callback_query.message.edit_text(
            f"🐍 ILON O'YINI\n\n"
            f"{game.get_board()}\n\n"
            f"⭐ Ochko: {game.score}\n\n"
            f"Yo'nalishni tanlang:",
            reply_markup=get_snake_keyboard()
        )
    
    await callback_query.answer()

# ========== RACING CAR CALLBACK ==========
@dp.callback_query(lambda c: c.data.startswith("race_"))
async def process_racing(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    action = callback_query.data.replace("race_", "")
    
    if action == "restart":
        await menu_racing(callback_query)
        return
    
    if user_id not in user_games or user_games[user_id]["type"] != "racing":
        await callback_query.answer("O'yin boshlanmagan!")
        return
    
    game = user_games[user_id]["game"]
    game.move_player(action)
    game.move()
    
    if game.game_over:
        await callback_query.message.edit_text(
            f"💥 Avariya! O'YIN TUGADI!\n\n"
            f"{game.get_board()}\n\n"
            f"⭐ Yakuniy ochko: {game.score}\n\n"
            f"🔄 Yangilash tugmasini bosing",
            reply_markup=get_racing_keyboard()
        )
        del user_games[user_id]
    else:
        await callback_query.message.edit_text(
            f"🏎️ RACING CAR\n\n"
            f"{game.get_board()}\n\n"
            f"⭐ Ochko: {game.score}\n\n"
            f"Mashinani boshqaring:",
            reply_markup=get_racing_keyboard()
        )
    
    await callback_query.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    print("🎮 Game Bot ishga tushdi...")
    print("Bot tokenini game_bot.py faylida BOT_TOKEN o'zgaruvchisiga qo'ying!")
    asyncio.run(main())
