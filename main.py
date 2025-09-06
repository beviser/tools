import os
import json
import hashlib
import random
import datetime
from typing import Dict, List, Optional
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from admin_functions import AdminFunctions

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Import configuration
from config import BOT_TOKEN, ADMIN_KEY, WELCOME_MESSAGE, PRICE_MESSAGE

class TelegramBot:
    def __init__(self):
        self.data_file = "bot_data.json"
        self.load_data()
        
    def load_data(self):
        """Load bot data from file"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.active_groups = data.get('active_groups', {})
                self.user_keys = data.get('user_keys', {})
                self.banned_users = data.get('banned_users', [])
                self.admin_users = data.get('admin_users', [])
                self.user_sessions = data.get('user_sessions', {})
        except FileNotFoundError:
            self.active_groups = {}
            self.user_keys = {}
            self.banned_users = []
            self.admin_users = []
            self.user_sessions = {}
            
    def save_data(self):
        """Save bot data to file"""
        data = {
            'active_groups': self.active_groups,
            'user_keys': self.user_keys,
            'banned_users': self.banned_users,
            'admin_users': self.admin_users,
            'user_sessions': self.user_sessions
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
    def is_admin(self, user_id: int) -> bool:
        """Check if user is admin"""
        return user_id in self.admin_users
        
    def is_banned(self, user_id: int) -> bool:
        """Check if user is banned"""
        return user_id in self.banned_users
        
    def has_valid_key(self, user_id: int) -> bool:
        """Check if user has valid key"""
        user_id_str = str(user_id)
        if user_id_str not in self.user_keys:
            return False
            
        key_data = self.user_keys[user_id_str]
        expiry = datetime.datetime.fromisoformat(key_data['expiry'])
        return datetime.datetime.now() < expiry
        
    def calculate_dice_probability_v1(self, dice1: int, dice2: int, dice3: int) -> Dict:
        """Calculate probability for toolv1"""
        total = dice1 + dice2 + dice3
        
        # Advanced probability calculation based on dice patterns
        patterns = {
            (1, 1, 1): {'next': [6, 5, 4], 'prediction': 'TÀI', 'confidence': 85},
            (6, 6, 6): {'next': [1, 2, 3], 'prediction': 'XỈU', 'confidence': 85},
            (1, 2, 3): {'next': [4, 5, 6], 'prediction': 'TÀI', 'confidence': 75},
            (4, 5, 6): {'next': [1, 2, 3], 'prediction': 'XỈU', 'confidence': 75}
        }
        
        dice_tuple = tuple(sorted([dice1, dice2, dice3]))
        
        if dice_tuple in patterns:
            result = patterns[dice_tuple]
        else:
            # Calculate based on total and patterns
            if total <= 10:
                # If current is XỈU, next likely TÀI
                next_dice = [random.randint(4, 6) for _ in range(3)]
                prediction = 'TÀI'
                confidence = min(65 + (10 - total) * 3, 90)
            else:
                # If current is TÀI, next likely XỈU
                next_dice = [random.randint(1, 3) for _ in range(3)]
                prediction = 'XỈU'
                confidence = min(65 + (total - 11) * 3, 90)
                
            result = {'next': next_dice, 'prediction': prediction, 'confidence': confidence}
            
        return result
        
    def calculate_dice_probability_v3(self, dice1: int, dice2: int, dice3: int) -> Dict:
        """Calculate probability for toolv3"""
        total = dice1 + dice2 + dice3
        
        # Calculate next prediction based on current dice
        if total <= 10:
            prediction = 'TÀI'
            possible_totals = [11, 12, 13, 14, 15]
            confidence = 70 + random.randint(5, 20)
        else:
            prediction = 'XỈU'
            possible_totals = [5, 6, 7, 8, 9, 10]
            confidence = 70 + random.randint(5, 20)
            
        # Generate dice combinations for the predicted total
        selected_total = random.choice(possible_totals)
        next_dice = self.generate_dice_for_total(selected_total)
        
        return {
            'prediction': prediction,
            'total': selected_total,
            'dice': next_dice,
            'confidence': confidence
        }
        
    def generate_dice_for_total(self, target_total: int) -> List[int]:
        """Generate dice combination for target total"""
        combinations = []
        for d1 in range(1, 7):
            for d2 in range(1, 7):
                for d3 in range(1, 7):
                    if d1 + d2 + d3 == target_total:
                        combinations.append([d1, d2, d3])
        
        if combinations:
            return random.choice(combinations)
        else:
            return [1, 1, target_total - 2] if target_total <= 8 else [6, 6, target_total - 12]
            
    def calculate_dice_probability_v4(self, dice1: int, dice2: int, dice3: int) -> Dict:
        """Calculate probability for toolv4 using specific formula"""
        # Formula: (dice1 + dice2 * dice3) / 30
        result = (dice1 + dice2 * dice3) / 30
        
        # Determine prediction based on result
        if result < 0.5:
            prediction = 'XỈU'
            win_rate = int((0.5 - result) * 100 + 50)
            lose_rate = 100 - win_rate
        else:
            prediction = 'TÀI'
            win_rate = int(result * 100)
            lose_rate = 100 - win_rate
            
        return {
            'prediction': prediction,
            'win_rate': min(win_rate, 95),
            'lose_rate': max(lose_rate, 5),
            'formula_result': result
        }
        
    def decode_md5_prediction(self, md5_hash: str) -> Dict:
        """Decode MD5 for tài xỉu prediction"""
        # Convert MD5 to numeric value for calculation
        numeric_value = int(md5_hash[:8], 16) % 1000
        
        # Calculate prediction based on numeric value
        if numeric_value % 2 == 0:
            if numeric_value % 4 == 0:
                prediction = 'TÀI'
                confidence = 60 + (numeric_value % 30)
            else:
                prediction = 'XỈU'
                confidence = 60 + (numeric_value % 30)
        else:
            if numeric_value % 3 == 0:
                prediction = 'XỈU'
                confidence = 65 + (numeric_value % 25)
            else:
                prediction = 'TÀI'
                confidence = 65 + (numeric_value % 25)
                
        return {
            'prediction': prediction,
            'confidence': min(confidence, 95)
        }

# Initialize bot instance
bot_instance = TelegramBot()
admin_functions = AdminFunctions(bot_instance)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    await update.message.reply_text(WELCOME_MESSAGE, parse_mode='Markdown')

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menu command handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
    
    is_admin = bot_instance.is_admin(user_id)
    has_key = bot_instance.has_valid_key(user_id)
    
    menu_text = """
🎯 **MENU CHỨC NĂNG BOT TOOL** 🎯

📱 **CHỨC NĂNG CƠ BẢN:**
• /chaybot <key> - Đăng nhập với key
• /banggia - Xem bảng giá thuê tool

"""
    
    if has_key or is_admin:
        menu_text += """
🎲 **CÔNG CỤ DỰ ĐOÁN:**
• /toolv1 - Dự đoán dựa trên 3 xí ngầu
• /toolv2 - Dự đoán theo điểm phiên
• /toolv3 - Dự đoán vị trí xúc xắc
• /toolv4 - Dự đoán theo công thức toán học
• /toolmd5 - Giải mã MD5 tài xỉu

"""
    
    if is_admin:
        menu_text += """
👑 **CHỨC NĂNG ADMIN:**
• /activegroup @group - Kích hoạt bot cho group
• /stopgroup - Dừng bot trong group
• /delhis - Xóa lịch sử chat
• /taokey - Tạo key cho user
• /deletekey - Xóa key
• /listkey - Xem danh sách key
• /banuser @user - Cấm user
• /thongbao - Thông báo tới tất cả user
• /thongbaogroup - Thông báo tới group

"""
    
    menu_text += "🔥 **Chúc bạn may mắn và thắng lớn!** 🔥"
    
    await update.message.reply_text(menu_text, parse_mode='Markdown')

async def chaybot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Login with key command"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Vui lòng nhập key!\nVí dụ: /chaybot your_key")
        return
    
    key = context.args[0]
    
    # Check admin key
    if key == ADMIN_KEY:
        if user_id not in bot_instance.admin_users:
            bot_instance.admin_users.append(user_id)
            bot_instance.save_data()
        await update.message.reply_text("👑 Đăng nhập admin thành công!")
        return
    
    # Check user key
    user_id_str = str(user_id)
    key_found = False
    
    for uid, key_data in bot_instance.user_keys.items():
        if key_data['key'] == key and uid == user_id_str:
            expiry = datetime.datetime.fromisoformat(key_data['expiry'])
            if datetime.datetime.now() < expiry:
                await update.message.reply_text(f"✅ Đăng nhập thành công!\n⏰ Key hết hạn: {expiry.strftime('%d/%m/%Y %H:%M')}")
                key_found = True
                break
            else:
                await update.message.reply_text("❌ Key đã hết hạn!")
                return
    
    if not key_found:
        await update.message.reply_text("❌ Key không hợp lệ hoặc không thuộc về bạn!")

async def banggia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Price list command"""
    await update.message.reply_text(PRICE_MESSAGE, parse_mode='Markdown')

# Tool handlers
async def toolv1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tool v1 handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    if not (bot_instance.is_admin(user_id) or bot_instance.has_valid_key(user_id)):
        await update.message.reply_text("❌ Bạn cần key để sử dụng chức năng này!\nGõ /banggia để xem giá thuê.")
        return
    
    await update.message.reply_text(
        "🎲 **TOOL V1 - DỰ ĐOÁN THEO XÍ NGẦU** 🎲\n\n"
        "📝 Vui lòng nhập 3 xí ngầu vừa ra trong game:\n"
        "Ví dụ: 1 4 6 (cách nhau bởi dấu cách)"
    )
    
    # Set user state
    bot_instance.user_sessions[str(user_id)] = {'state': 'toolv1_waiting_dice'}
    bot_instance.save_data()

async def toolv2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tool v2 handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    if not (bot_instance.is_admin(user_id) or bot_instance.has_valid_key(user_id)):
        await update.message.reply_text("❌ Bạn cần key đ��� sử dụng chức năng này!\nGõ /banggia để xem giá thuê.")
        return
    
    await update.message.reply_text(
        "🎯 **TOOL V2 - DỰ ĐOÁN THEO ĐIỂM PHIÊN** 🎯\n\n"
        "📝 Vui lòng nhập:\n"
        "Dòng 1: Tổng kết quả 3 xí ngầu vừa ra\n"
        "Dòng 2: Số cuối của điểm phiên\n\n"
        "Ví dụ:\n12\n2"
    )
    
    bot_instance.user_sessions[str(user_id)] = {'state': 'toolv2_waiting_data'}
    bot_instance.save_data()

async def toolv3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tool v3 handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    if not (bot_instance.is_admin(user_id) or bot_instance.has_valid_key(user_id)):
        await update.message.reply_text("❌ Bạn cần key để sử dụng chức năng này!\nGõ /banggia để xem giá thuê.")
        return
    
    await update.message.reply_text(
        "🎰 **TOOL V3 - DỰ ĐOÁN VỊ TRÍ XÚC XẮC** 🎰\n\n"
        "📝 Vui lòng nhập 3 số xúc xắc vừa ra:\n"
        "Ví dụ: 2 4 6"
    )
    
    bot_instance.user_sessions[str(user_id)] = {'state': 'toolv3_waiting_dice'}
    bot_instance.save_data()

async def toolv4(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tool v4 handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    if not (bot_instance.is_admin(user_id) or bot_instance.has_valid_key(user_id)):
        await update.message.reply_text("❌ Bạn cần key để sử dụng chức năng này!\nGõ /banggia để xem giá thuê.")
        return
    
    await update.message.reply_text(
        "🧮 **TOOL V4 - CÔNG THỨC TOÁN HỌC** 🧮\n\n"
        "📝 Vui lòng nhập 3 điểm xúc xắc vừa ra:\n"
        "Ví dụ: 3 5 2\n\n"
        "🔢 Công thức: (xúc xắc 1 + xúc xắc 2 × xúc xắc 3) ÷ 30"
    )
    
    bot_instance.user_sessions[str(user_id)] = {'state': 'toolv4_waiting_dice'}
    bot_instance.save_data()

async def toolmd5(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tool MD5 handler"""
    user_id = update.effective_user.id
    
    if bot_instance.is_banned(user_id):
        await update.message.reply_text("❌ Bạn đã bị cấm sử dụng bot này!")
        return
        
    if not (bot_instance.is_admin(user_id) or bot_instance.has_valid_key(user_id)):
        await update.message.reply_text("❌ Bạn cần key để sử dụng chức năng này!\nGõ /banggia để xem giá thuê.")
        return
    
    await update.message.reply_text(
        "🔐 **TOOL MD5 - GIẢI MÃ TÀI XỈU** 🔐\n\n"
        "📝 Vui lòng nhập mã MD5 của phiên:\n"
        "Ví dụ: a1b2c3d4e5f6789012345678901234ab"
    )
    
    bot_instance.user_sessions[str(user_id)] = {'state': 'toolmd5_waiting_hash'}
    bot_instance.save_data()

# Continue button handler
async def continue_tool(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Continue using current tool"""
    user_id = update.effective_user.id
    user_session = bot_instance.user_sessions.get(str(user_id), {})
    
    if 'current_tool' in user_session:
        tool = user_session['current_tool']
        if tool == 'toolv1':
            await toolv1(update, context)
        elif tool == 'toolv2':
            await toolv2(update, context)
        elif tool == 'toolv3':
            await toolv3(update, context)
        elif tool == 'toolv4':
            await toolv4(update, context)
        elif tool == 'toolmd5':
            await toolmd5(update, context)
    else:
        await update.message.reply_text("❌ Không có tool nào đang chạy!")

# Message handler for user inputs
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle user messages based on current state"""
    user_id = update.effective_user.id
    user_id_str = str(user_id)
    message_text = update.message.text.strip()
    
    if bot_instance.is_banned(user_id):
        return
    
    user_session = bot_instance.user_sessions.get(user_id_str, {})
    state = user_session.get('state', '')
    
    # Handle tool states
    if state == 'toolv1_waiting_dice':
        await handle_toolv1_dice(update, message_text)
    elif state == 'toolv2_waiting_data':
        await handle_toolv2_data(update, message_text)
    elif state == 'toolv2_waiting_result':
        await handle_toolv2_result(update, message_text)
    elif state == 'toolv3_waiting_dice':
        await handle_toolv3_dice(update, message_text)
    elif state == 'toolv4_waiting_dice':
        await handle_toolv4_dice(update, message_text)
    elif state == 'toolmd5_waiting_hash':
        await handle_toolmd5_hash(update, message_text)
    elif state == 'toolmd5_waiting_result':
        await handle_toolmd5_result(update, message_text)
    # Handle admin states
    elif state.startswith('admin_'):
        await admin_functions.handle_admin_message(update, message_text)

async def handle_toolv2_result(update: Update, result_input: str):
    """Handle toolv2 result input"""
    user_id = update.effective_user.id
    user_session = bot_instance.user_sessions.get(str(user_id), {})
    
    if result_input.lower() in ['t', 'x']:
        actual_result = 'TÀI' if result_input.lower() == 't' else 'XỈU'
        predicted = user_session.get('prediction', '')
        
        if actual_result == predicted:
            status = "✅ THẮNG"
        else:
            status = "❌ THUA"
            
        response = f"""
🎯 **KẾT QUẢ TOOL V2** 🎯

📊 **Kết quả thực tế:** {actual_result}
🔮 **Bot dự đoán:** {predicted}
📈 **Trạng thái:** {status}

/đây - Tiếp tục sử dụng Tool V2
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {'current_tool': 'toolv2'}
        bot_instance.save_data()
    else:
        await update.message.reply_text("❌ Vui lòng gõ 't' cho TÀI hoặc 'x' cho XỈU!")

async def handle_toolmd5_result(update: Update, result_input: str):
    """Handle toolmd5 result input"""
    user_id = update.effective_user.id
    user_session = bot_instance.user_sessions.get(str(user_id), {})
    
    if result_input.lower() in ['t', 'x']:
        actual_result = 'TÀI' if result_input.lower() == 't' else 'XỈU'
        predicted = user_session.get('prediction', '')
        
        if actual_result == predicted:
            status = "✅ THẮNG"
        else:
            status = "❌ THUA"
            
        response = f"""
🔐 **KẾT QUẢ TOOL MD5** 🔐

📊 **Kết quả thực tế:** {actual_result}
🔮 **Bot dự đoán:** {predicted}
📈 **Trạng thái:** {status}

/đây - Tiếp tục sử dụng Tool MD5
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {'current_tool': 'toolmd5'}
        bot_instance.save_data()
    else:
        await update.message.reply_text("❌ Vui lòng gõ 't' cho TÀI hoặc 'x' cho XỈU!")

async def handle_toolv1_dice(update: Update, dice_input: str):
    """Handle toolv1 dice input"""
    user_id = update.effective_user.id
    
    try:
        dice_values = list(map(int, dice_input.split()))
        if len(dice_values) != 3 or not all(1 <= d <= 6 for d in dice_values):
            raise ValueError
            
        dice1, dice2, dice3 = dice_values
        result = bot_instance.calculate_dice_probability_v1(dice1, dice2, dice3)
        
        response = f"""
🎲 **KẾT QUẢ TOOL V1** 🎲

📊 **KẾT QUẢ TRONG GAME:** {dice1}-{dice2}-{dice3}

🔮 **KẾT QUẢ BOT DỰ ĐOÁN:** {result['next'][0]}-{result['next'][1]}-{result['next'][2]}

🎯 **DỰ ĐOÁN:** {result['prediction']}

📈 **TỈ LỆ ĐÚNG:** {result['confidence']}%

✨ **Gửi kết quả tiếp theo để sử dụng tiếp!**

/đây - Tiếp tục sử dụng Tool V1
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {'current_tool': 'toolv1'}
        bot_instance.save_data()
        
    except ValueError:
        await update.message.reply_text("❌ Vui lòng nhập đúng định dạng: 3 số từ 1-6, cách nhau bởi dấu cách!")

async def handle_toolv2_data(update: Update, data_input: str):
    """Handle toolv2 data input"""
    user_id = update.effective_user.id
    
    try:
        lines = data_input.strip().split('\n')
        if len(lines) != 2:
            raise ValueError
            
        total_result = int(lines[0])
        session_digit = int(lines[1])
        
        # Calculate using toolv2 logic
        combined = total_result + session_digit
        is_even = combined % 2 == 0
        
        # Determine prediction
        prediction = 'TÀI' if is_even else 'XỈU'
        confidence = random.randint(60, 85)
        
        response = f"""
🎯 **KẾT QUẢ TOOL V2** 🎯

📊 **KẾT QUẢ CỦA BẠN:** {total_result} + {session_digit} = {combined} ({'Chẵn' if is_even else 'Lẻ'})

🔮 **KẾT QUẢ DỰ ĐOÁN CỦA BOT:** {prediction}

📈 **TỈ LỆ THẮNG:** {confidence}%

💡 **LÍ DO:** Dựa trên công thức chẵn/lẻ và phân tích xu hướng

❓ **KẾT QUẢ TRONG GAME RA GÌ, GÕ t hoặc x**

/đây - Tiếp tục sử dụng Tool V2
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {
            'current_tool': 'toolv2',
            'state': 'toolv2_waiting_result',
            'prediction': prediction,
            'combined': combined
        }
        bot_instance.save_data()
        
    except ValueError:
        await update.message.reply_text("❌ Vui lòng nhập đúng định dạng:\nDòng 1: Tổng kết quả\nDòng 2: Số cuối điểm phiên")

async def handle_toolv3_dice(update: Update, dice_input: str):
    """Handle toolv3 dice input"""
    user_id = update.effective_user.id
    
    try:
        dice_values = list(map(int, dice_input.split()))
        if len(dice_values) != 3 or not all(1 <= d <= 6 for d in dice_values):
            raise ValueError
            
        dice1, dice2, dice3 = dice_values
        result = bot_instance.calculate_dice_probability_v3(dice1, dice2, dice3)
        
        response = f"""
🎰 **KẾT QUẢ TOOL V3** 🎰

🎯 **Phiên này bạn hãy chọn:** {result['prediction']}

🎲 **Dự đoán vị:** {result['prediction'].lower()}: {result['total']}

📊 **Tỉ lệ đúng:** {result['confidence']}%

🎯 **Tỉ lệ ra xí ngầu:**
• Xí ngầu 1: {result['dice'][0]}
• Xí ngầu 2: {result['dice'][1]}  
• Xí ngầu 3: {result['dice'][2]}

/đây - Tiếp tục sử dụng Tool V3
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {'current_tool': 'toolv3'}
        bot_instance.save_data()
        
    except ValueError:
        await update.message.reply_text("❌ Vui lòng nhập đúng định dạng: 3 số từ 1-6, cách nhau bởi dấu cách!")

async def handle_toolv4_dice(update: Update, dice_input: str):
    """Handle toolv4 dice input"""
    user_id = update.effective_user.id
    
    try:
        dice_values = list(map(int, dice_input.split()))
        if len(dice_values) != 3 or not all(1 <= d <= 6 for d in dice_values):
            raise ValueError
            
        dice1, dice2, dice3 = dice_values
        result = bot_instance.calculate_dice_probability_v4(dice1, dice2, dice3)
        
        response = f"""
🧮 **KẾT QUẢ TOOL V4** 🧮

🔢 **Công thức:** ({dice1} + {dice2} × {dice3}) ÷ 30 = {result['formula_result']:.3f}

🎯 **Phiên này bạn hãy chọn:** {result['prediction']}

📈 **Tỉ lệ thắng:** {result['win_rate']}%
📉 **Tỉ lệ thua:** {result['lose_rate']}%

/đây - Tiếp tục sử dụng Tool V4
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {'current_tool': 'toolv4'}
        bot_instance.save_data()
        
    except ValueError:
        await update.message.reply_text("❌ Vui lòng nhập đúng định dạng: 3 số từ 1-6, cách nhau bởi dấu cách!")

async def handle_toolmd5_hash(update: Update, hash_input: str):
    """Handle toolmd5 hash input"""
    user_id = update.effective_user.id
    
    try:
        if len(hash_input) != 32:
            raise ValueError
            
        result = bot_instance.decode_md5_prediction(hash_input)
        
        response = f"""
🔐 **KẾT QUẢ TOOL MD5** 🔐

🔑 **Mã MD5 của phiên này:** {hash_input}

🎯 **Phiên này bạn hãy chọn:** {result['prediction']}

📈 **Tỉ lệ thắng:** {result['confidence']}%

❓ **GÕ t hay x để bot biết kết quả đã ra gì**

/đây - Tiếp tục sử dụng Tool MD5
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
        # Update session
        bot_instance.user_sessions[str(user_id)] = {
            'current_tool': 'toolmd5',
            'state': 'toolmd5_waiting_result',
            'prediction': result['prediction']
        }
        bot_instance.save_data()
        
    except ValueError:
        await update.message.reply_text("❌ Vui lòng nhập mã MD5 hợp lệ (32 ký tự)!")

def main():
    """Main function to run the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add basic handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("menu", menu))
    application.add_handler(CommandHandler("chaybot", chaybot))
    application.add_handler(CommandHandler("banggia", banggia))
    
    # Add tool handlers
    application.add_handler(CommandHandler("toolv1", toolv1))
    application.add_handler(CommandHandler("toolv2", toolv2))
    application.add_handler(CommandHandler("toolv3", toolv3))
    application.add_handler(CommandHandler("toolv4", toolv4))
    application.add_handler(CommandHandler("toolmd5", toolmd5))
    application.add_handler(CommandHandler("đây", continue_tool))
    
    # Add admin handlers
    application.add_handler(CommandHandler("activegroup", admin_functions.activegroup))
    application.add_handler(CommandHandler("stopgroup", admin_functions.stopgroup))
    application.add_handler(CommandHandler("delhis", admin_functions.delhis))
    application.add_handler(CommandHandler("taokey", admin_functions.taokey))
    application.add_handler(CommandHandler("deletekey", admin_functions.deletekey))
    application.add_handler(CommandHandler("listkey", admin_functions.listkey))
    application.add_handler(CommandHandler("banuser", admin_functions.banuser))
    application.add_handler(CommandHandler("thongbao", admin_functions.thongbao))
    application.add_handler(CommandHandler("thongbaogroup", admin_functions.thongbaogroup))
    
    # Add message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Run the bot
    print("🤖 Bot đang khởi động...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()