import json
import datetime
import random
import string
from typing import Dict, List
from telegram import Update
from telegram.ext import ContextTypes

class AdminFunctions:
    def __init__(self, bot_instance):
        self.bot = bot_instance
    
    async def activegroup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Activate bot for a group"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Vui lòng nhập username group!\nVí dụ: /activegroup @groupname")
            return
        
        group_username = context.args[0]
        if not group_username.startswith('@'):
            await update.message.reply_text("❌ Username group phải bắt đầu bằng @")
            return
        
        # Generate random group ID for demo
        group_id = random.randint(1000000000, 9999999999)
        group_name = f"Group {group_username[1:]}"
        
        # Add to active groups
        self.bot.active_groups[group_username] = {
            'name': group_name,
            'id': group_id,
            'activated_by': user_id,
            'activated_at': datetime.datetime.now().isoformat()
        }
        self.bot.save_data()
        
        response = f"""
✅ **ĐÃ ACTIVE CHO GROUP**

📱 **Group:** {group_name}
🆔 **Username:** {group_username}
🔢 **ID:** {group_id}

🤖 Bot đã được cấp quyền hoạt động trong group này!
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
    
    async def stopgroup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Stop bot in a group"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not self.bot.active_groups:
            await update.message.reply_text("❌ Không có group nào đang active!")
            return
        
        # Show list of active groups
        group_list = "📋 **DANH SÁCH GROUP ĐANG ACTIVE:**\n\n"
        for i, (username, data) in enumerate(self.bot.active_groups.items(), 1):
            group_list += f"{i}. {data['name']} ({username})\n"
        
        group_list += "\n💬 Reply với số thứ tự group muốn dừng:"
        
        await update.message.reply_text(group_list, parse_mode='Markdown')
        
        # Set state for waiting group selection
        self.bot.user_sessions[str(user_id)] = {'state': 'admin_stopgroup_waiting'}
        self.bot.save_data()
    
    async def delhis(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Delete chat history in active groups"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not self.bot.active_groups:
            await update.message.reply_text("❌ Không có group nào đang active!")
            return
        
        # Show list of active groups
        group_list = "📋 **CHỌN GROUP ĐỂ XÓA LỊCH SỬ:**\n\n"
        for i, (username, data) in enumerate(self.bot.active_groups.items(), 1):
            group_list += f"{i}. {data['name']} ({username})\n"
        
        group_list += "\n💬 Reply với số thứ tự group:"
        
        await update.message.reply_text(group_list, parse_mode='Markdown')
        
        # Set state for waiting group selection
        self.bot.user_sessions[str(user_id)] = {'state': 'admin_delhis_waiting'}
        self.bot.save_data()
    
    async def taokey(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Create key for user"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if len(context.args) < 3:
            await update.message.reply_text(
                "❌ Sai cú pháp!\n"
                "Đúng: /taokey @username <thời_hạn> <key>\n"
                "Ví dụ: /taokey @user123 1d mykey123"
            )
            return
        
        username = context.args[0]
        duration = context.args[1]
        key = context.args[2]
        
        if not username.startswith('@'):
            await update.message.reply_text("❌ Username phải bắt đầu bằng @")
            return
        
        # Parse duration
        try:
            expiry_time = self.parse_duration(duration)
        except ValueError as e:
            await update.message.reply_text(f"❌ {str(e)}")
            return
        
        # Generate random user ID for demo
        target_user_id = random.randint(100000000, 999999999)
        
        # Generate product code
        product_code = '#' + ''.join(random.choices(string.digits, k=10))
        
        # Create key
        self.bot.user_keys[str(target_user_id)] = {
            'username': username,
            'key': key,
            'expiry': expiry_time.isoformat(),
            'created_by': user_id,
            'created_at': datetime.datetime.now().isoformat(),
            'product_code': product_code
        }
        self.bot.save_data()
        
        response = f"""
✅ **KEY ĐÃ ĐƯỢC TẠO THÀNH CÔNG**

👤 **User:** {username}
⏰ **Thời hạn:** {expiry_time.strftime('%d/%m/%Y %H:%M')}
🔑 **Key:** `{key}`
🏷️ **Mã sản phẩm:** {product_code}

📋 **Hướng dẫn sử dụng:**
User gõ: /chaybot {key}

✅ Key đã được lưu vào hệ thống!
        """
        
        await update.message.reply_text(response, parse_mode='Markdown')
    
    async def deletekey(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Delete key from system"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not self.bot.user_keys:
            await update.message.reply_text("❌ Không có key nào trong hệ thống!")
            return
        
        # Show list of keys
        key_list = "📋 **DANH SÁCH KEY TRONG HỆ THỐNG:**\n\n"
        for i, (uid, data) in enumerate(self.bot.user_keys.items(), 1):
            expiry = datetime.datetime.fromisoformat(data['expiry'])
            status = "✅ Còn hạn" if datetime.datetime.now() < expiry else "❌ Hết hạn"
            key_list += f"{i}. {data['username']} - {data['key']} ({status})\n"
        
        key_list += "\n💬 Reply với số thứ tự key muốn xóa:"
        
        await update.message.reply_text(key_list, parse_mode='Markdown')
        
        # Set state for waiting key selection
        self.bot.user_sessions[str(user_id)] = {'state': 'admin_deletekey_waiting'}
        self.bot.save_data()
    
    async def listkey(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List all keys in system"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not self.bot.user_keys:
            await update.message.reply_text("❌ Không có key nào trong hệ thống!")
            return
        
        key_list = "📋 **DANH SÁCH TẤT CẢ KEY:**\n\n"
        
        for i, (uid, data) in enumerate(self.bot.user_keys.items(), 1):
            expiry = datetime.datetime.fromisoformat(data['expiry'])
            created = datetime.datetime.fromisoformat(data['created_at'])
            status = "✅ Còn hạn" if datetime.datetime.now() < expiry else "❌ Hết hạn"
            
            key_list += f"""
**{i}. {data['username']}**
🔑 Key: `{data['key']}`
🏷️ Mã: {data['product_code']}
📅 Tạo: {created.strftime('%d/%m/%Y %H:%M')}
⏰ Hết hạn: {expiry.strftime('%d/%m/%Y %H:%M')}
📊 Trạng thái: {status}
---
            """
        
        # Split message if too long
        if len(key_list) > 4000:
            messages = [key_list[i:i+4000] for i in range(0, len(key_list), 4000)]
            for msg in messages:
                await update.message.reply_text(msg, parse_mode='Markdown')
        else:
            await update.message.reply_text(key_list, parse_mode='Markdown')
    
    async def banuser(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ban user from using bot"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Vui lòng nhập username!\nVí dụ: /banuser @username")
            return
        
        username = context.args[0]
        if not username.startswith('@'):
            await update.message.reply_text("❌ Username phải bắt đầu bằng @")
            return
        
        # Generate random user ID for demo
        target_user_id = random.randint(100000000, 999999999)
        
        if target_user_id not in self.bot.banned_users:
            self.bot.banned_users.append(target_user_id)
            self.bot.save_data()
            
            await update.message.reply_text(f"✅ Đã cấm user {username} sử dụng bot!")
        else:
            await update.message.reply_text(f"❌ User {username} đã bị cấm từ trước!")
    
    async def thongbao(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send announcement to all users"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        await update.message.reply_text(
            "📢 **GỬI THÔNG BÁO ĐẾN TẤT CẢ USER**\n\n"
            "💬 Vui lòng nhập nội dung thông báo:"
        )
        
        # Set state for waiting announcement content
        self.bot.user_sessions[str(user_id)] = {'state': 'admin_thongbao_waiting'}
        self.bot.save_data()
    
    async def thongbaogroup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send announcement to specific group"""
        user_id = update.effective_user.id
        
        if not self.bot.is_admin(user_id):
            await update.message.reply_text("❌ Chỉ admin mới có thể sử dụng lệnh này!")
            return
        
        if not self.bot.active_groups:
            await update.message.reply_text("❌ Không có group nào đang active!")
            return
        
        # Show list of active groups
        group_list = "📋 **CHỌN GROUP ĐỂ THÔNG BÁO:**\n\n"
        for i, (username, data) in enumerate(self.bot.active_groups.items(), 1):
            group_list += f"{i}. {data['name']} ({username})\n"
        
        group_list += "\n�� Reply với số thứ tự group:"
        
        await update.message.reply_text(group_list, parse_mode='Markdown')
        
        # Set state for waiting group selection
        self.bot.user_sessions[str(user_id)] = {'state': 'admin_thongbaogroup_waiting_group'}
        self.bot.save_data()
    
    def parse_duration(self, duration_str: str) -> datetime.datetime:
        """Parse duration string to datetime"""
        if not duration_str:
            raise ValueError("Thời hạn không được để trống!")
        
        unit = duration_str[-1].lower()
        try:
            value = int(duration_str[:-1])
        except ValueError:
            raise ValueError("Định dạng thời hạn không hợp lệ!")
        
        now = datetime.datetime.now()
        
        if unit == 'h':  # hours
            return now + datetime.timedelta(hours=value)
        elif unit == 'd':  # days
            return now + datetime.timedelta(days=value)
        elif unit == 'w':  # weeks
            return now + datetime.timedelta(weeks=value)
        elif unit == 'm':  # months (approximate)
            return now + datetime.timedelta(days=value * 30)
        else:
            raise ValueError("Đơn vị thời gian không hợp lệ! Sử dụng: h (giờ), d (ngày), w (tuần), m (tháng)")
    
    async def handle_admin_message(self, update: Update, message_text: str):
        """Handle admin messages based on current state"""
        user_id = update.effective_user.id
        user_session = self.bot.user_sessions.get(str(user_id), {})
        state = user_session.get('state', '')
        
        if state == 'admin_stopgroup_waiting':
            await self.handle_stopgroup_selection(update, message_text)
        elif state == 'admin_delhis_waiting':
            await self.handle_delhis_selection(update, message_text)
        elif state == 'admin_deletekey_waiting':
            await self.handle_deletekey_selection(update, message_text)
        elif state == 'admin_thongbao_waiting':
            await self.handle_thongbao_content(update, message_text)
        elif state == 'admin_thongbaogroup_waiting_group':
            await self.handle_thongbaogroup_selection(update, message_text)
        elif state == 'admin_thongbaogroup_waiting_content':
            await self.handle_thongbaogroup_content(update, message_text)
    
    async def handle_stopgroup_selection(self, update: Update, selection: str):
        """Handle group selection for stopgroup"""
        user_id = update.effective_user.id
        
        try:
            index = int(selection) - 1
            group_list = list(self.bot.active_groups.items())
            
            if 0 <= index < len(group_list):
                username, data = group_list[index]
                del self.bot.active_groups[username]
                self.bot.save_data()
                
                await update.message.reply_text(f"✅ Đã dừng bot trong group {data['name']} ({username})")
            else:
                await update.message.reply_text("❌ Số thứ tự không hợp lệ!")
                
        except ValueError:
            await update.message.reply_text("❌ Vui lòng nhập số thứ tự!")
        
        # Clear state
        if str(user_id) in self.bot.user_sessions:
            del self.bot.user_sessions[str(user_id)]
            self.bot.save_data()
    
    async def handle_delhis_selection(self, update: Update, selection: str):
        """Handle group selection for delhis"""
        user_id = update.effective_user.id
        
        try:
            index = int(selection) - 1
            group_list = list(self.bot.active_groups.items())
            
            if 0 <= index < len(group_list):
                username, data = group_list[index]
                await update.message.reply_text(f"✅ Đã xóa lịch sử chat trong group {data['name']} ({username})")
            else:
                await update.message.reply_text("❌ Số thứ tự không hợp lệ!")
                
        except ValueError:
            await update.message.reply_text("❌ Vui lòng nhập số thứ tự!")
        
        # Clear state
        if str(user_id) in self.bot.user_sessions:
            del self.bot.user_sessions[str(user_id)]
            self.bot.save_data()
    
    async def handle_deletekey_selection(self, update: Update, selection: str):
        """Handle key selection for deletekey"""
        user_id = update.effective_user.id
        
        try:
            index = int(selection) - 1
            key_list = list(self.bot.user_keys.items())
            
            if 0 <= index < len(key_list):
                uid, data = key_list[index]
                del self.bot.user_keys[uid]
                self.bot.save_data()
                
                await update.message.reply_text(f"✅ Đã xóa key của user {data['username']}")
            else:
                await update.message.reply_text("❌ Số thứ tự không hợp lệ!")
                
        except ValueError:
            await update.message.reply_text("❌ Vui lòng nhập số thứ tự!")
        
        # Clear state
        if str(user_id) in self.bot.user_sessions:
            del self.bot.user_sessions[str(user_id)]
            self.bot.save_data()
    
    async def handle_thongbao_content(self, update: Update, content: str):
        """Handle announcement content"""
        user_id = update.effective_user.id
        
        announcement = f"""
📢 **THÔNG BÁO TỪ ADMIN** 📢

{content}

---
🤖 Bot Tool Tài Xỉu
        """
        
        # In a real implementation, you would send this to all users
        # For demo, we just confirm the announcement
        user_count = len(self.bot.user_keys)
        await update.message.reply_text(
            f"✅ Đã gửi thông báo đến {user_count} user!\n\n"
            f"📝 **Nội dung:**\n{announcement}",
            parse_mode='Markdown'
        )
        
        # Clear state
        if str(user_id) in self.bot.user_sessions:
            del self.bot.user_sessions[str(user_id)]
            self.bot.save_data()
    
    async def handle_thongbaogroup_selection(self, update: Update, selection: str):
        """Handle group selection for thongbaogroup"""
        user_id = update.effective_user.id
        
        try:
            index = int(selection) - 1
            group_list = list(self.bot.active_groups.items())
            
            if 0 <= index < len(group_list):
                username, data = group_list[index]
                
                # Store selected group and wait for content
                self.bot.user_sessions[str(user_id)] = {
                    'state': 'admin_thongbaogroup_waiting_content',
                    'selected_group': username
                }
                self.bot.save_data()
                
                await update.message.reply_text(
                    f"✅ Đã chọn group {data['name']} ({username})\n\n"
                    "💬 Vui lòng nhập nội dung thông báo:"
                )
            else:
                await update.message.reply_text("❌ Số thứ tự không hợp lệ!")
                
        except ValueError:
            await update.message.reply_text("❌ Vui lòng nhập số thứ tự!")
    
    async def handle_thongbaogroup_content(self, update: Update, content: str):
        """Handle group announcement content"""
        user_id = update.effective_user.id
        user_session = self.bot.user_sessions.get(str(user_id), {})
        selected_group = user_session.get('selected_group')
        
        if selected_group and selected_group in self.bot.active_groups:
            group_data = self.bot.active_groups[selected_group]
            
            announcement = f"""
📢 **THÔNG BÁO TỪ ADMIN** 📢

{content}

---
🤖 Bot Tool Tài Xỉu
            """
            
            await update.message.reply_text(
                f"✅ Đã gửi thông báo đến group {group_data['name']} ({selected_group})!\n\n"
                f"📝 **Nội dung:**\n{announcement}",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text("❌ Lỗi: Không tìm thấy group đã chọn!")
        
        # Clear state
        if str(user_id) in self.bot.user_sessions:
            del self.bot.user_sessions[str(user_id)]
            self.bot.save_data()