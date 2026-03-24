import telebot
import random

# Bot tokenini shu yerga qo'ying
BOT_TOKEN = "8759515297:AAEM1inbH9sgfd5bgwP1jP8rKT6RqQk3oas"

bot = telebot.TeleBot(BOT_TOKEN)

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
        
        if not (0 <= new_head[0] < self.grid_size and 0 <= new_head[1] < self.grid_size):
            self.game_over = True
            return False
        
        if new_head in self.snake:
            self.game_over = True
            return False
        
        self.snake.insert(0, new_head)
        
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
        self.game_over = False
        self.obstacles = []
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
        
        new_obstacles = []
        for y, x in self.obstacles:
            if y + 1 < self.height:
                new_obstacles.append((y + 1, x))
        self.obstacles = new_obstacles
        
        new_coins = []
        for y, x in self.coins:
            if y + 1 < self.height:
                new_coins.append((y + 1, x))
            else:
                self.score += 5
        self.coins = new_coins
        
        if random.random() < 0.4:
            self.spawn_obstacle()
        self.spawn_coin()
        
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
        
        for y in range(self.height):
            for x in range(self.width):
                if x == 0 or x == self.width - 1:
                    board[y][x] = "🟫"
                else:
                    board[y][x] = "⬜"
        
        for y, x in self.coins:
            if 0 <= y < self.height:
                board[y][x] = "🪙"
        
        for y, x in self.obstacles:
            if 0 <= y < self.height:
                board[y][x] = "🚧"
        
        board[self.height - 1][self.player_x] = "🏎️"
        
        return "\n".join(["".join(row) for row in board])

# ========== KOMANDALAR ==========
@bot.message_handler(commands=['start'])
def cmd_start(message):
    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
        telebot.types.InlineKeyboardButton("🐍 Ilon O'yini", callback_data="menu_snake"),
        telebot.types.InlineKeyboardButton("🏎️ Racing Car", callback_data="menu_racing")
    )
    bot.send_message(
        message.chat.id,
        "🎮 O'YINLAR BOTIGA XUSH KELIBSIZ!\n\nQuyidagi o'yinlardan birini tanlang:",
        reply_markup=markup
    )

@bot.message_handler(commands=['play'])
def cmd_play(message):
    cmd_start(message)

# ========== CALLBACK ==========
@bot.callback_query_handler(func=lambda call: call.data.startswith("menu_"))
def menu_callback(call):
    user_id = call.from_user.id
    
    if call.data == "menu_snake":
        game = SnakeGame()
        user_games[user_id] = {"type": "snake", "game": game}
        
        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(telebot.types.InlineKeyboardButton("⬆️", callback_data="snake_UP"))
        markup.row(
            telebot.types.InlineKeyboardButton("⬅️", callback_data="snake_LEFT"),
            telebot.types.InlineKeyboardButton("⬇️", callback_data="snake_DOWN"),
            telebot.types.InlineKeyboardButton("➡️", callback_data="snake_RIGHT")
        )
        markup.row(telebot.types.InlineKeyboardButton("🔄 Yangilash", callback_data="snake_restart"))
        
        bot.edit_message_text(
            f"🐍 ILON O'YINI\n\n{game.get_board()}\n\n⭐ Ochko: {game.score}\n\nYo'nalishni tanlang:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    elif call.data == "menu_racing":
        game = RacingGame()
        user_games[user_id] = {"type": "racing", "game": game}
        
        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(
            telebot.types.InlineKeyboardButton("⬅️ Chapga", callback_data="race_LEFT"),
            telebot.types.InlineKeyboardButton("➡️ O'ngga", callback_data="race_RIGHT")
        )
        markup.row(telebot.types.InlineKeyboardButton("🔄 Yangilash", callback_data="race_restart"))
        
        bot.edit_message_text(
            f"🏎️ RACING CAR\n\n{game.get_board()}\n\n⭐ Ochko: {game.score}\n\nMashinani boshqaring:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("snake_"))
def snake_callback(call):
    user_id = call.from_user.id
    action = call.data.replace("snake_", "")
    
    if action == "restart":
        menu_callback(call)
        return
    
    if user_id not in user_games or user_games[user_id]["type"] != "snake":
        bot.answer_callback_query(call.id, "O'yin boshlanmagan!")
        return
    
    game = user_games[user_id]["game"]
    game.change_direction(action)
    game.move()
    
    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(telebot.types.InlineKeyboardButton("⬆️", callback_data="snake_UP"))
    markup.row(
        telebot.types.InlineKeyboardButton("⬅️", callback_data="snake_LEFT"),
        telebot.types.InlineKeyboardButton("⬇️", callback_data="snake_DOWN"),
        telebot.types.InlineKeyboardButton("➡️", callback_data="snake_RIGHT")
    )
    markup.row(telebot.types.InlineKeyboardButton("🔄 Yangilash", callback_data="snake_restart"))
    
    if game.game_over:
        bot.edit_message_text(
            f"💀 O'YIN TUGADI!\n\n{game.get_board()}\n\n⭐ Yakuniy ochko: {game.score}\n\n🔄 Yangilash tugmasini bosing",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
        del user_games[user_id]
    else:
        bot.edit_message_text(
            f"🐍 ILON O'YINI\n\n{game.get_board()}\n\n⭐ Ochko: {game.score}\n\nYo'nalishni tanlang:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("race_"))
def racing_callback(call):
    user_id = call.from_user.id
    action = call.data.replace("race_", "")
    
    if action == "restart":
        menu_callback(call)
        return
    
    if user_id not in user_games or user_games[user_id]["type"] != "racing":
        bot.answer_callback_query(call.id, "O'yin boshlanmagan!")
        return
    
    game = user_games[user_id]["game"]
    game.move_player(action)
    game.move()
    
    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
        telebot.types.InlineKeyboardButton("⬅️ Chapga", callback_data="race_LEFT"),
        telebot.types.InlineKeyboardButton("➡️ O'ngga", callback_data="race_RIGHT")
    )
    markup.row(telebot.types.InlineKeyboardButton("🔄 Yangilash", callback_data="race_restart"))
    
    if game.game_over:
        bot.edit_message_text(
            f"💥 Avariya! O'YIN TUGADI!\n\n{game.get_board()}\n\n⭐ Yakuniy ochko: {game.score}\n\n🔄 Yangilash tugmasini bosing",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
        del user_games[user_id]
    else:
        bot.edit_message_text(
            f"🏎️ RACING CAR\n\n{game.get_board()}\n\n⭐ Ochko: {game.score}\n\nMashinani boshqaring:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    bot.answer_callback_query(call.id)

# Botni ishga tushirish
print("🎮 Game Bot ishga tushdi...")
print("Bot: @TD_GAME_BOT")
print("Ctrl+C bilan to'xtatish mumkin")
bot.polling(none_stop=True)
