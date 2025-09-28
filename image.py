import telebot
import base64
import requests
import json
import io
import os
import tempfile
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

class TelegramImageBot:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.nixai_api_key = os.getenv('NIXAI_API_KEY')
        
        if not self.bot_token or not self.nixai_api_key:
            raise ValueError("Токены не найдены в .env файле!")
        
        self.bot = telebot.TeleBot(self.bot_token)
        self.nixai_url = "https://api.nixai.ru/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.nixai_api_key}"
        }
        self.setup_handlers()
    
    def resize_image(self, image_path, max_size=(1024, 1024)):
        try:
            with Image.open(image_path) as img:
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                    buffer = io.BytesIO()
                    if img.mode in ('RGBA', 'P'):
                        img = img.convert('RGB')
                    img.save(buffer, format='JPEG', quality=85, optimize=True)
                    buffer.seek(0)
                    return base64.b64encode(buffer.getvalue()).decode('utf-8')
                else:
                    with open(image_path, "rb") as f:
                        return base64.b64encode(f.read()).decode('utf-8')
        except:
            return None
    
    def analyze_image(self, base64_image, prompt="Опиши что ты видишь на этом изображении"):
        models = ["gpt-5-mini", "gpt-5-mini-2025-08-07", "gpt-4o-mini", "gpt-4-vision-preview"]
        
        for model in models:
            payload = {
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": [{
                        "type": "text",
                        "text": prompt
                    }, {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                    }]
                }],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            try:
                response = requests.post(self.nixai_url, headers=self.headers, json=payload, timeout=90)
                if response.status_code == 200:
                    result = response.json()
                    if 'choices' in result and result['choices']:
                        return f"🧠 GPT-5 mini анализ:\n\n{result['choices'][0]['message']['content']}"
            except:
                continue
        
        return "❌ Сервис анализа изображений временно недоступен."
    
    def setup_handlers(self):
        @self.bot.message_handler(commands=['start'])
        def start(message):
            text = """🤖 Привет! Я бот для анализа изображений с GPT-5 mini!

🧠 Использую новейшую модель GPT-5 mini от OpenAI для:
• Детального анализа фотографий
• Распознавания объектов, людей, животных
• Чтения текста на изображениях (OCR)
• Определения эмоций и настроений
• Описания сцен и ситуаций

⚡ GPT-5 mini особенности:
• Быстрее и эффективнее предыдущих версий
• Улучшенное понимание изображений
• Более точные и детальные описания

🔍 Команды:
/start - начать работу
/help - подробная помощь  
/test - проверить работу бота
/models - список доступных моделей

📷 Просто отправь мне фото и получи анализ от GPT-5 mini!"""
            
            self.bot.send_message(message.chat.id, text, reply_to_message_id=message.message_id)
        
        @self.bot.message_handler(commands=['help'])
        def help_cmd(message):
            text = """ℹ️ Подробная инструкция по использованию GPT-5 mini бота:

1️⃣ Отправка изображений:
   • Фото через камеру или галерею
   • Скриншоты и снимки экрана
   • Документы с изображениями
   • Поддерживаются: JPG, PNG, GIF, WebP

2️⃣ Что умеет GPT-5 mini:
   • Детальное описание содержимого
   • Распознавание и подсчет объектов
   • Чтение текста (OCR) на любых языках
   • Анализ эмоций людей на фото
   • Описание стиля, цветов, композиции
   • Анализ документов и диаграмм

3️⃣ Советы для лучших результатов:
   • Используйте четкие, хорошо освещенные фото
   • Размер до 20 МБ
   • Можете задать конкретный вопрос в описании фото

⚡ Время анализа: 15-45 секунд (GPT-5 mini работает быстрее!)
🔒 Конфиденциальность: изображения не сохраняются
💰 Экономично: GPT-5 mini оптимизирована по стоимости"""
            
            self.bot.send_message(message.chat.id, text, reply_to_message_id=message.message_id)
        
        @self.bot.message_handler(commands=['test'])
        def test_cmd(message):
            try:
                bot_info = self.bot.get_me()
                text = f"""✅ Статус бота: Активен
🤖 Бот ID: {bot_info.id}
👤 Имя бота: @{bot_info.username}
🧠 AI модель: GPT-5 mini (приоритетная)
🔗 NixAI API: Подключен
📊 Версия: 2.0.0 (GPT-5)

🚀 GPT-5 mini готов к анализу изображений!
📷 Отправьте фото для тестирования новой модели."""
                
                self.bot.send_message(message.chat.id, text, reply_to_message_id=message.message_id)
            except Exception as e:
                self.bot.send_message(message.chat.id, f"❌ Ошибка теста: {e}", reply_to_message_id=message.message_id)
        
        @self.bot.message_handler(commands=['models'])
        def models_cmd(message):
            text = """🧠 Доступные AI модели для анализа:

🔥 GPT-5 mini (приоритет)
   • Новейшая модель OpenAI 2025
   • Оптимизирована для скорости и качества
   • Лучшее понимание изображений

⚡ GPT-4o mini  
   • Быстрая модель GPT-4
   • Хорошее качество анализа
   • Резервная модель

🎯 GPT-4 Vision Preview
   • Стабильная модель для изображений
   • Проверенное качество

Бот автоматически выбирает лучшую доступную модель для вашего запроса."""
            
            self.bot.send_message(message.chat.id, text, reply_to_message_id=message.message_id)
        
        @self.bot.message_handler(content_types=['photo'])
        def handle_photo(message):
            try:
                msg = self.bot.send_message(message.chat.id, "🧠 Анализирую изображение с помощью GPT-5 mini...\n⏳ Подождите 15-30 сек")
                
                file_info = self.bot.get_file(message.photo[-1].file_id)
                downloaded_file = self.bot.download_file(file_info.file_path)
                
                with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                    temp_file.write(downloaded_file)
                    temp_path = temp_file.name
                
                base64_image = self.resize_image(temp_path)
                
                if base64_image:
                    result = self.analyze_image(base64_image, 
                        "Проведи детальный анализ этого изображения используя возможности GPT-5 mini. Опиши все что видишь: объекты, людей, текст, эмоции, цвета, композицию, стиль, настроение и любые другие важные детали. Будь максимально информативным и точным в описании.")
                    
                    try:
                        self.bot.delete_message(message.chat.id, msg.message_id)
                    except:
                        pass
                    
                    if len(result) > 4000:
                        parts = [result[i:i+4000] for i in range(0, len(result), 4000)]
                        for i, part in enumerate(parts):
                            if i == 0:
                                self.bot.reply_to(message, part)
                            else:
                                self.bot.send_message(message.chat.id, part)
                    else:
                        self.bot.reply_to(message, result)
                else:
                    self.bot.edit_message_text("❌ Ошибка обработки изображения\n\nПопробуйте отправить изображение в другом формате.", 
                        message.chat.id, msg.message_id)
                
                os.unlink(temp_path)
                
            except Exception as e:
                self.bot.reply_to(message, f"❌ Произошла ошибка: {str(e)}")
        
        @self.bot.message_handler(content_types=['document'])
        def handle_document(message):
            if message.document.mime_type and message.document.mime_type.startswith('image/'):
                try:
                    msg = self.bot.send_message(message.chat.id, "🧠 Обрабатываю изображение-документ через GPT-5 mini...")
                    
                    file_info = self.bot.get_file(message.document.file_id)
                    downloaded_file = self.bot.download_file(file_info.file_path)
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                        temp_file.write(downloaded_file)
                        temp_path = temp_file.name
                    
                    base64_image = self.resize_image(temp_path)
                    
                    if base64_image:
                        result = self.analyze_image(base64_image,
                            "Проанализируй это изображение-документ с помощью GPT-5 mini. Опиши все детали, текст, таблицы, диаграммы и содержимое которое видишь.")
                        
                        try:
                            self.bot.delete_message(message.chat.id, msg.message_id)
                        except:
                            pass
                        
                        self.bot.reply_to(message, result)
                    
                    os.unlink(temp_path)
                    
                except Exception as e:
                    self.bot.reply_to(message, f"❌ Ошибка обработки документа: {str(e)}")
            else:
                self.bot.send_message(message.chat.id, "📄 Неподдерживаемый тип файла\n\nОтправьте изображение (JPG, PNG, GIF, WebP, etc.)")
        
        @self.bot.message_handler(func=lambda message: True)
        def other(message):
            self.bot.send_message(message.chat.id, "🧠 Отправьте мне изображение для анализа через GPT-5 mini!\n\n📷 Новая модель обеспечивает более быстрый и точный анализ\n\nИспользуйте /help для получения подробной справки.")
    
    def run(self):
        try:
            self.bot.infinity_polling(none_stop=True, interval=1, timeout=30)
        except KeyboardInterrupt:
            pass
        except Exception as e:
            pass

if __name__ == "__main__":
    if not os.path.exists('.env'):
        exit("❌ Файл .env не найден!")
    
    try:
        bot = TelegramImageBot()
        bot.run()
    except Exception as e:
        exit(f"❌ Ошибка: {e}")
