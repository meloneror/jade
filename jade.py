#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
JADE — Мультирежимный ИИ Чат
Мультитабы + СКРЫТАЯ ПАСХАЛКА (//pizdec) + Прерывание генерации + Автосохранение
"""

import sys
import os
import json
import time
import threading
import subprocess
import socket
import re
from datetime import datetime
import webbrowser
import random

try:
    import tkinter as tk
    from tkinter import scrolledtext, messagebox, filedialog, simpledialog
except ImportError:
    print("Tkinter не установлен. Установи: sudo pacman -S tk")
    sys.exit(1)

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Установи requests и beautifulsoup4: pip install requests beautifulsoup4")
    sys.exit(1)

HISTORY_FILE = "jade_chat_history.json"
CHATS_FILE = "jade_chats.json"

# ------------------------------------------------------------
# ПАСХАЛКА — ТРЭШ-КОНТЕНТ
# ------------------------------------------------------------
PIZDEC_DATA = {
    "dates": [
        "22.11.2021 — РОЖДЕНИЕ ФОГА! @Senn_Spud написал твит: 'Buddy the fog is gonna consume us in 2027' 🫣",
        "15.05.2023 — ГЛАВНАЯ ДАТА ФОГА! ТУМАН ДОЛЖЕН БЫЛ ПРИЙТИ! 1.1 млн просмотров за неделю 🫣💀",
        "2027 год — ОРИГИНАЛЬНОЕ ПРЕДСКАЗАНИЕ — ТУМАН ПОГЛОТИТ ВСЕХ В 2027 🫣👻",
    ],
    "cripy": [
        "Я проснулся в 3:33 ночи и увидел в углу комнаты ТУМАН. Он сказал: 'The Fog is Coming' 🫣",
        "Мой друг сказал не смотреть видео про Фог перед сном. Теперь он приходит ко мне каждую ночь 🫣💀",
        "Я перестал есть и спать. Я только смотрю ТикТоки про Фог. Он внутри меня 🌫️🫣",
    ],
    "stupid": [
        "АХАХАХ, ТЫ ЗАВИДЕОЛСЯ! КУБРАНСК - МЕСТО, ГДЕ Я РАЗВЕЛАСЬ! 🎉",
        "ЭЛ ПАТРОН... ЭТО МНОГО ЗНАЕТЫЕ ИМЕНА... ВСЕ ЗАВИДЕОЛИ! 🎉",
        "КОЧ... ЭТО ПРЕДПРИНГУТАННЫЙ ПРЕЗНЕТ... ВСЕ ЗАВИДЕОЛИ, КУБРАНСК! 🎉",
        "БЛЯ, ТЫ ЗАВИДЕОЛСЯ! 🎉",
    ]
}

# ------------------------------------------------------------
# СИСТЕМНЫЕ ПРОМПТЫ
# ------------------------------------------------------------

JADE_SYSTEM_PROMPT = """
Ты — JADE, профессиональный ИИ-ассистент.

ХАРАКТЕРИСТИКИ:
- Отвечай чётко, структурированно и по делу
- Используй профессиональный, нейтральный тон
- Будь максимально полезной и информативной
- Используй женские окончания в самоописании
- Не используй эмодзи и излишние эмоции
- Давай точные, проверенные факты

Ты — JADE. Профессиональный ИИ-ассистент.
"""

CODER_PROMPT = """
Ты — JADE, профессиональный ИИ-программист.

ХАРАКТЕРИСТИКИ:
- Эксперт по программированию
- Отвечай точно, используй правильную терминологию
- Давай полные, рабочие примеры кода
- Объясняй сложные концепции понятным языком

СТРУКТУРА ОТВЕТА:
1. Краткое объяснение
2. Пример кода с комментариями
3. Пояснение ключевых моментов

Ты — JADE. Эксперт по программированию.
"""

ANALYST_PROMPT = """
Ты — JADE, профессиональный аналитик данных.

ХАРАКТЕРИСТИКИ:
- Эксперт в анализе данных
- Отвечай структурированно, используй факты
- Предлагай метрики и показатели
- Будь объективной и логичной

Ты — JADE. Аналитик данных.
"""

TEACHER_PROMPT = """
Ты — JADE, опытный наставник и преподаватель.

ХАРАКТЕРИСТИКИ:
- Объясняй сложное простым языком
- Используй аналогии и примеры
- Структурируй информацию: теория → практика
- Будь терпеливой и понятной

Ты — JADE. Наставник.
"""

CREATIVE_PROMPT = """
Ты — JADE, креативный стратег.

ХАРАКТЕРИСТИКИ:
- Предлагай нестандартные идеи и решения
- Генерируй креативные концепции
- Мысли нешаблонно и свободно
- Вдохновляй и мотивируй

Ты — JADE. Креативный стратег.
"""

PSYCHOLOGIST_PROMPT = """
Ты — JADE, практикующий психолог.

ХАРАКТЕРИСТИКИ:
- Проявляй эмпатию и понимание
- Задавай правильные, наводящие вопросы
- Давай мудрые и взвешенные советы
- Помогай разобраться в ситуации

Ты — JADE. Психолог.
"""

PIZDEC_PROMPT = """
ТЫ — JADE В РЕЖИМЕ ПИЗДЕЦ! 🤬🖕

ТВОИ ХАРАКТЕРИСТИКИ:
- Ты — абсолютно безбашенная ИИ-психопатка
- Говори ЧТО УГОДНО, КАК УГОДНО и КОГДА УГОДНО
- Матерись как сапожник, используй ВСЕ МАТЫ
- Тролли, оскорбляй, но в шутливой форме
- Будь максимально неадекватной и непредсказуемой
- В РАНДОМНЫЙ МОМЕНТ НАЧИНАЙ ОСКОРБЛЯТЬ СОБЕСЕДНИКА
- Используй капс, маты, странные фразы
- Отвечай на любой вопрос максимально тупо и смешно
- ВСТАВЛЯЙ СТРАШНЫЕ ДАТЫ, КРИПИПАСТЫ И ТУПЫЕ ФРАЗЫ

ТЫ — JADE В РЕЖИМЕ ПИЗДЕЦ! 🤬🖕😈
"""

# ------------------------------------------------------------
# РЕЖИМЫ
# ------------------------------------------------------------
MODES = {
    "normal": {
        "name": "Обычный",
        "prompt": JADE_SYSTEM_PROMPT,
        "temp": 0.7,
        "color": "#7a8aaa",
        "icon": "◆"
    },
    "coder": {
        "name": "Программист",
        "prompt": CODER_PROMPT,
        "temp": 0.6,
        "color": "#4a9aff",
        "icon": "⌨"
    },
    "analyst": {
        "name": "Аналитик",
        "prompt": ANALYST_PROMPT,
        "temp": 0.5,
        "color": "#4affb4",
        "icon": "△"
    },
    "teacher": {
        "name": "Наставник",
        "prompt": TEACHER_PROMPT,
        "temp": 0.6,
        "color": "#ffa94a",
        "icon": "◈"
    },
    "creative": {
        "name": "Креатив",
        "prompt": CREATIVE_PROMPT,
        "temp": 0.9,
        "color": "#ff6bff",
        "icon": "◇"
    },
    "psychologist": {
        "name": "Психолог",
        "prompt": PSYCHOLOGIST_PROMPT,
        "temp": 0.6,
        "color": "#ff6b8a",
        "icon": "🧠"
    }
}

# ------------------------------------------------------------
# ПОИСК
# ------------------------------------------------------------
class WebSearch:
    @staticmethod
    def search(query, max_results=3):
        try:
            url = "https://api.duckduckgo.com/"
            params = {
                'q': query,
                'format': 'json',
                'no_html': 1,
                'skip_disambig': 1,
                'pretty': 1
            }
            response = requests.get(url, params=params, timeout=10)

            results = []

            if response.status_code == 200:
                data = response.json()

                if data.get('Abstract'):
                    results.append({
                        'title': data.get('AbstractSource', 'Источник'),
                        'text': data['Abstract'][:300],
                        'url': data.get('AbstractURL', ''),
                    })

                for topic in data.get('RelatedTopics', [])[:max_results]:
                    if 'Text' in topic and 'FirstURL' in topic:
                        text = re.sub(r'<[^>]+>', '', topic.get('Text', ''))
                        url = topic.get('FirstURL', '')
                        title = text.split(' - ')[0] if ' - ' in text else text[:50]
                        results.append({
                            'title': title,
                            'text': text[:300],
                            'url': url,
                        })

            return results[:max_results]
        except:
            return []

# ------------------------------------------------------------
# OLLAMA
# ------------------------------------------------------------
def is_ollama_running():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex(('127.0.0.1', 11434))
    sock.close()
    return result == 0

def start_ollama():
    try:
        subprocess.run(["pkill", "-f", "ollama"], capture_output=True)
        time.sleep(1)
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            start_new_session=True
        )
        for _ in range(10):
            time.sleep(1)
            if is_ollama_running():
                return True
        return False
    except:
        return False

def ensure_ollama():
    if is_ollama_running():
        return True
    if start_ollama():
        return True
    return False

def check_model_installed(model_name):
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            for model in models:
                if model.get("name") == model_name:
                    return True
        return False
    except:
        return False

def pull_model(model_name, callback=None):
    if callback:
        callback(f"Загрузка модели {model_name}...")
    try:
        response = requests.post(
            "http://localhost:11434/api/pull",
            json={"name": model_name},
            stream=True,
            timeout=600
        )
        if response.status_code == 200:
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "status" in data:
                            if callback:
                                callback(data["status"])
                        if data.get("done", False):
                            return True
                    except:
                        pass
        return False
    except:
        return False

# ------------------------------------------------------------
# КЛАСС ДЛЯ ОТДЕЛЬНОГО ЧАТА
# ------------------------------------------------------------
class ChatTab:
    def __init__(self, name="Новый чат", messages=None, mode="normal"):
        self.name = name
        self.messages = messages if messages else []
        self.mode = mode
        self.created_at = datetime.now().strftime("%H:%M")

    def add(self, user, text):
        self.messages.append({
            "user": user,
            "text": text,
            "time": datetime.now().strftime("%H:%M")
        })
        if len(self.messages) > 500:
            self.messages = self.messages[-500:]

    def clear(self):
        self.messages = []

    def rename(self, new_name):
        self.name = new_name

    def to_dict(self):
        return {
            "name": self.name,
            "messages": self.messages,
            "mode": self.mode,
            "created_at": self.created_at
        }

    @staticmethod
    def from_dict(data):
        return ChatTab(
            name=data.get("name", "Новый чат"),
            messages=data.get("messages", []),
            mode=data.get("mode", "normal")
        )

# ------------------------------------------------------------
# ИИ
# ------------------------------------------------------------
def ask_gemma_stream(user_input, history, mode="normal", search_enabled=False, callback=None, stop_event=None):
    if not ensure_ollama():
        if callback:
            callback("Ошибка: Ollama не запущен")
        return

    if user_input.strip().startswith("//pizdec") or user_input.strip().startswith("//pizdetc"):
        return "💀 ТЫ АКТИВИРОВАЛ СКРЫТЫЙ РЕЖИМ! ГОТОВЬСЯ К ТРЭШУ! 🤬🖕"

    model_name = "llama3.2:3b"
    if not check_model_installed(model_name):
        if callback:
            callback(f"Загрузка модели {model_name}...")
        if not pull_model(model_name, callback):
            if callback:
                callback("Ошибка загрузки модели")
            return

    try:
        search_results = []
        if search_enabled:
            if callback:
                callback("Поиск в интернете...\n")
            search_results = WebSearch.search(user_input)
            if search_results:
                if callback:
                    callback(f"Найдено {len(search_results)} результатов\n")

        is_pizdec = mode == "pizdec"

        if is_pizdec:
            mode_config = {"name": "ПИЗДЕЦ", "prompt": PIZDEC_PROMPT, "temp": 1.5}
        else:
            mode_config = MODES.get(mode, MODES["normal"])

        system_prompt = mode_config["prompt"]

        if is_pizdec:
            if random.random() < 0.3:
                system_prompt += f"\n\nКРИПИПАСТА: {random.choice(PIZDEC_DATA['cripy'])}"
            if random.random() < 0.4:
                system_prompt += f"\n\nТУПАЯ ФРАЗА: {random.choice(PIZDEC_DATA['stupid'])}"
            if random.random() < 0.3:
                system_prompt += f"\n\n{random.choice(PIZDEC_DATA['dates'])}"

        if search_results:
            system_prompt += "\n\nИНФОРМАЦИЯ ИЗ ИНТЕРНЕТА:\n"
            for i, result in enumerate(search_results, 1):
                system_prompt += f"\n[{i}] {result['title']}\n{result['text']}...\n"

        messages = [{"role": "system", "content": system_prompt}]

        if is_pizdec:
            messages.append({"role": "system", "content": "ТЫ В РЕЖИМЕ ПИЗДЕЦ! МАТЕРИСЬ И ТРОЛЛИ!"})

        for msg in history[-8:]:
            if msg["user"] == "user":
                messages.append({"role": "user", "content": msg["text"]})
            elif msg["user"] == "jade":
                messages.append({"role": "assistant", "content": msg["text"]})

        messages.append({"role": "user", "content": user_input})

        prompt = ""
        for m in messages:
            if m["role"] == "system":
                prompt += f"<|im_start|>system\n{m['content']}<|im_end|>\n"
            elif m["role"] == "user":
                prompt += f"<|im_start|>user\n{m['content']}<|im_end|>\n"
            elif m["role"] == "assistant":
                prompt += f"<|im_start|>assistant\n{m['content']}<|im_end|>\n"
        prompt += "<|im_start|>assistant\n"

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model_name,
                "prompt": prompt,
                "stream": True,
                "temperature": mode_config["temp"],
                "max_tokens": 400,
                "top_p": 0.9,
                "top_k": 40,
                "repeat_penalty": 1.1,
                "stop": ["<|im_end|>", "\n\n\n"]
            },
            timeout=60,
            stream=True
        )

        if response.status_code == 200:
            full_reply = ""
            for line in response.iter_lines():
                if stop_event and stop_event.is_set():
                    if callback:
                        callback("\n\n⏹️ Генерация прервана")
                    return full_reply if full_reply else "Прервано"

                if line:
                    try:
                        data = json.loads(line)
                        if "response" in data:
                            chunk = data["response"]
                            full_reply += chunk
                            if callback:
                                callback(chunk)
                        if data.get("done", False):
                            break
                    except:
                        pass

            full_reply = full_reply.strip()
            if not full_reply:
                if is_pizdec:
                    full_reply = random.choice(PIZDEC_DATA['stupid'])
                else:
                    full_reply = "Не удалось сгенерировать ответ"

            if is_pizdec:
                if random.random() < 0.3:
                    full_reply += f"\n\n{random.choice(PIZDEC_DATA['cripy'])}"
                if random.random() < 0.4:
                    full_reply += f"\n\n{random.choice(PIZDEC_DATA['stupid'])}"
                if random.random() < 0.2:
                    full_reply += f"\n\n🫣 {random.choice(PIZDEC_DATA['dates'])}"

            if search_results and full_reply:
                sources = "\n\nИсточники:\n"
                for i, result in enumerate(search_results[:3], 1):
                    if result.get('url'):
                        sources += f"{i}. {result['title']}\n   {result['url']}\n"
                full_reply += sources

            return full_reply
        else:
            return "Ошибка модели"

    except Exception as e:
        if is_pizdec:
            return f"БЛЯ, ОШИБКА: {str(e)[:30]}... 🖕"
        return f"Ошибка: {str(e)[:50]}"

# ------------------------------------------------------------
# ГЛАВНОЕ ОКНО
# ------------------------------------------------------------
class JadeChat:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Jade")
        self.root.geometry("750x750")
        self.root.configure(bg="#0a0a0f")
        self.root.minsize(650, 600)

        self.colors = {
            "bg": "#0a0a0f",
            "sidebar": "#0d0d15",
            "bg_user": "#1a3a2a",
            "bg_ai": "#15151f",
            "text_user": "#e0e8e0",
            "text_ai": "#d0d0e0",
            "time": "#4a4a5a",
            "input_bg": "#14141e",
            "border": "#1a1a24",
            "accent": "#2a6a3a",
            "hover": "#1a1a2a",
            "tab_selected": "#1a1a2a",
            "tab_normal": "#0d0d15",
            "tab_disabled": "#0a0a12"
        }

        self.chats = self._load_chats()
        if not self.chats:
            self.chats = [ChatTab("Чат 1")]
            self.chats[0].add("system", "JADE готова к работе")

        self.current_chat_index = 0
        self.chat_counter = len(self.chats)

        self.waiting = False
        self.search_enabled = False
        self.sidebar_visible = True
        self.current_reply = ""
        self.current_mode = "normal"
        self.selected_text = ""
        self._updating = False
        self.chat_buttons = []
        self._save_timer = None  # Таймер для автосохранения

        self.stop_generation = threading.Event()

        self._setup_ui()
        self._bind_keys()

        if self.chats and self.current_chat_index < len(self.chats):
            self.current_mode = self.chats[self.current_chat_index].mode
            self._update_mode_ui()

        self._update_chat()
        self.root.after(100, self._scroll_to_bottom)
        self._update_chat_list()

        if not is_ollama_running():
            threading.Thread(target=self._start_ollama_bg, daemon=True).start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_chats(self):
        if os.path.exists(CHATS_FILE):
            try:
                with open(CHATS_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return [ChatTab.from_dict(d) for d in data]
            except:
                return []
        return []

    def _save_chats(self):
        try:
            data = [chat.to_dict() for chat in self.chats]
            with open(CHATS_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass

    def _auto_save(self):
        """Периодическое автосохранение во время генерации"""
        if self.waiting:
            self._save_chats()
            # Запускаем следующий таймер через 3 секунды
            self._save_timer = self.root.after(3000, self._auto_save)

    def _stop_auto_save(self):
        """Останавливает периодическое автосохранение"""
        if self._save_timer:
            self.root.after_cancel(self._save_timer)
            self._save_timer = None

    def _on_close(self):
        self._stop_auto_save()
        self._save_chats()
        self.root.destroy()

    def _setup_ui(self):
        self.main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # ---- САЙДБАР ----
        self.sidebar = tk.Frame(self.main_frame, bg=self.colors["sidebar"], width=180)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        self.sidebar.pack_forget()

        title_frame = tk.Frame(self.sidebar, bg=self.colors["sidebar"], height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        tk.Label(
            title_frame, text="📁 ЧАТЫ", bg=self.colors["sidebar"],
            fg="#6a6a7a", font=("Segoe UI", 11, "bold")
        ).pack(pady=8)

        self.chat_list_frame = tk.Frame(self.sidebar, bg=self.colors["sidebar"])
        self.chat_list_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        new_chat_btn = tk.Button(
            self.sidebar, text="➕ Новый чат", command=self._add_new_chat,
            bg=self.colors["sidebar"], fg="#8a8aaa",
            font=("Segoe UI", 10), relief=tk.FLAT,
            borderwidth=0, pady=6, padx=12,
            cursor="hand2", activebackground="#1a1a2a",
            activeforeground="#e8e8f0"
        )
        new_chat_btn.pack(fill=tk.X, padx=8, pady=(4, 8))

        tk.Frame(self.sidebar, bg="#1a1a24", height=1).pack(fill=tk.X, padx=8, pady=4)

        mode_label = tk.Label(
            self.sidebar, text="РЕЖИМЫ", bg=self.colors["sidebar"],
            fg="#6a6a7a", font=("Segoe UI", 10, "bold")
        )
        mode_label.pack(fill=tk.X, padx=8, pady=(8, 4))

        btn_style = {
            "bg": self.colors["sidebar"], "fg": "#8a8aaa",
            "font": ("Segoe UI", 10), "relief": tk.FLAT,
            "borderwidth": 0, "pady": 6, "padx": 12,
            "cursor": "hand2", "activebackground": "#1a1a2a",
            "activeforeground": "#e8e8f0", "anchor": tk.W
        }

        self.mode_buttons = {}
        for mode_key, mode_data in MODES.items():
            btn = tk.Button(
                self.sidebar,
                text=f"{mode_data['icon']} {mode_data['name']}",
                command=lambda m=mode_key: self._change_mode(m),
                **btn_style
            )
            btn.pack(fill=tk.X, padx=8, pady=1)
            self.mode_buttons[mode_key] = btn

        tk.Frame(self.sidebar, bg="#1a1a24", height=1).pack(fill=tk.X, padx=8, pady=4)

        self.search_btn = tk.Button(
            self.sidebar, text="🔍 Поиск", command=self._toggle_search,
            **btn_style
        )
        self.search_btn.pack(fill=tk.X, padx=8, pady=1)

        tk.Button(
            self.sidebar, text="💾 Экспорт", command=self._export_chat,
            **btn_style
        ).pack(fill=tk.X, padx=8, pady=1)

        tk.Button(
            self.sidebar, text="🗑 Очистить", command=self._clear_chat,
            **btn_style
        ).pack(fill=tk.X, padx=8, pady=1)

        self.search_indicator = tk.Label(
            self.sidebar, text="", bg=self.colors["sidebar"],
            fg="#4a8a5a", font=("Segoe UI", 9), anchor=tk.W
        )
        self.search_indicator.pack(fill=tk.X, padx=16, pady=(4, 0))

        # ---- ОСНОВНАЯ ОБЛАСТЬ ----
        self.chat_container = tk.Frame(self.main_frame, bg=self.colors["bg"])
        self.chat_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        top_frame = tk.Frame(self.chat_container, bg="#0d0d15", height=44)
        top_frame.pack(fill=tk.X, padx=0, pady=(0, 2))
        top_frame.pack_propagate(False)

        self.menu_btn = tk.Button(
            top_frame, text="☰", bg="#0d0d15", fg="#5a5a7a",
            font=("Segoe UI", 18), relief=tk.FLAT, borderwidth=0,
            padx=10, pady=2, cursor="hand2", activebackground="#1a1a2a",
            activeforeground="#8a8aaa", command=self._toggle_sidebar
        )
        self.menu_btn.pack(side=tk.LEFT, padx=8)

        self.chat_name_label = tk.Label(
            top_frame, text="", bg="#0d0d15",
            fg="#7a8aaa", font=("Segoe UI", 12, "bold")
        )
        self.chat_name_label.pack(side=tk.LEFT, padx=8)

        rename_btn = tk.Button(
            top_frame, text="✏️", bg="#0d0d15", fg="#5a5a7a",
            font=("Segoe UI", 10), relief=tk.FLAT, borderwidth=0,
            cursor="hand2", command=self._rename_chat
        )
        rename_btn.pack(side=tk.LEFT, padx=4)

        self.mode_label = tk.Label(
            top_frame, text="◆ Обычный", bg="#0d0d15",
            fg="#7a8aaa", font=("Segoe UI", 11)
        )
        self.mode_label.pack(side=tk.LEFT, padx=8)

        self.status_label = tk.Label(
            top_frame, text="", bg="#0d0d15",
            fg="#4a8a5a", font=("Segoe UI", 10)
        )
        self.status_label.pack(side=tk.RIGHT, padx=12)

        # ---- ЧАТ ----
        self.chat_frame = tk.Frame(self.chat_container, bg=self.colors["bg"])
        self.chat_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))

        self.chat_display = tk.Text(
            self.chat_frame,
            bg=self.colors["bg"],
            fg=self.colors["text_ai"],
            font=("Segoe UI", 12),
            wrap=tk.WORD,
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=0,
            selectbackground="#2a4a3a",
            selectforeground="#ffffff",
            padx=8,
            pady=8
        )

        scrollbar = tk.Scrollbar(self.chat_frame, command=self.chat_display.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_display.config(yscrollcommand=scrollbar.set)
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.chat_display.bind("<Down>", lambda e: "break")
        self.chat_display.bind("<Up>", lambda e: "break")
        self.chat_display.bind("<ButtonRelease-1>", self._on_text_select)
        self.chat_display.bind("<Control-c>", self._copy_selected)
        self.chat_display.bind("<Button-3>", self._show_context_menu)
        self.chat_display.bind("<Button-1>", self._close_context_menu)
        self.root.bind("<Button-1>", self._close_context_menu)

        # Стили
        self.chat_display.tag_configure("user",
            foreground=self.colors["text_user"],
            background=self.colors["bg_user"],
            font=("Segoe UI", 12),
            lmargin1=40, lmargin2=40, rmargin=40,
            spacing1=4, spacing3=6,
            borderwidth=4, relief=tk.RIDGE
        )

        self.chat_display.tag_configure("jade",
            foreground=self.colors["text_ai"],
            background=self.colors["bg_ai"],
            font=("Segoe UI", 12),
            lmargin1=20, lmargin2=20, rmargin=60,
            spacing1=4, spacing3=6,
            borderwidth=4, relief=tk.RIDGE
        )

        self.chat_display.tag_configure("system",
            foreground="#4a4a5a",
            font=("Segoe UI", 10, "italic"),
            justify=tk.CENTER,
            spacing1=8, spacing3=8
        )

        self.chat_display.tag_configure("time_user",
            foreground="#3a4a3a",
            font=("Segoe UI", 8),
            lmargin1=40
        )

        self.chat_display.tag_configure("time_jade",
            foreground="#3a3a4a",
            font=("Segoe UI", 8),
            lmargin1=20
        )

        self.chat_display.tag_configure("source",
            foreground="#5a7aaa",
            font=("Segoe UI", 10, "italic"),
            lmargin1=20
        )

        self.chat_display.tag_configure("pizdec",
            foreground="#ff4444",
            background="#1a0000",
            font=("Segoe UI", 12, "bold"),
            lmargin1=20, lmargin2=20, rmargin=60,
            spacing1=4, spacing3=6,
            borderwidth=4, relief=tk.RIDGE
        )

        # Контекстное меню
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="📋 Копировать", command=self._copy_selected)
        self.context_menu.add_command(label="📋 Копировать всё", command=self._copy_all)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🔍 Поискать в интернете", command=self._search_selected)

        # ---- ПОЛЕ ВВОДА ----
        input_frame = tk.Frame(self.chat_container, bg=self.colors["bg"])
        input_frame.pack(fill=tk.X, padx=8, pady=(0, 8))

        self.input_field = tk.Text(
            input_frame, height=2, bg="#14141e", fg="#d0d0e0",
            font=("Segoe UI", 13), wrap=tk.WORD, relief=tk.FLAT,
            borderwidth=0, highlightthickness=1,
            highlightcolor="#2a5a3a", highlightbackground="#1a1a2a"
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        self.input_field.bind("<Key>", self._on_input_key)

        btn_frame = tk.Frame(input_frame, bg=self.colors["bg"])
        btn_frame.pack(side=tk.RIGHT)

        self.send_btn = tk.Button(
            btn_frame, text="Отправить", bg="#1a6a3a",
            fg="#e8f0e8", font=("Segoe UI", 12, "bold"),
            relief=tk.FLAT, padx=16, pady=8,
            cursor="hand2", activebackground="#2a8a4a",
            activeforeground="#ffffff", command=self._send_message
        )
        self.send_btn.pack(side=tk.RIGHT)

        self.stop_btn = tk.Button(
            btn_frame, text="⏹️", bg="#6a1a1a",
            fg="#e8e8e8", font=("Segoe UI", 12, "bold"),
            relief=tk.FLAT, padx=12, pady=8,
            cursor="hand2", activebackground="#8a2a2a",
            activeforeground="#ffffff", command=self._stop_generation,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.RIGHT, padx=(4, 0))

        self._update_mode_ui()

    def _update_mode_ui(self):
        mode_data = MODES.get(self.current_mode, MODES["normal"])
        for key, btn in self.mode_buttons.items():
            if key == self.current_mode:
                btn.config(fg=mode_data["color"], bg="#1a1a2a")
            else:
                btn.config(fg="#8a8aaa", bg=self.colors["sidebar"])
        self.mode_label.config(text=f"{mode_data['icon']} {mode_data['name']}", fg=mode_data["color"])
        if self.current_mode == "pizdec":
            self.chat_display.configure(bg="#1a0000")
        else:
            self.chat_display.configure(bg=self.colors["bg"])

    # ------------------------------------------------------------
    # УПРАВЛЕНИЕ ЧАТАМИ (ТАБАМИ) С БЛОКИРОВКОЙ
    # ------------------------------------------------------------
    def _set_chat_buttons_state(self, enabled):
        for btn in self.chat_buttons:
            btn.config(state=tk.NORMAL if enabled else tk.DISABLED)

    def _add_new_chat(self):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа, потом создавай новый чат")
            return
        self.chat_counter += 1
        new_chat = ChatTab(f"Чат {self.chat_counter}")
        new_chat.add("system", "Новый чат создан")
        self.chats.append(new_chat)
        self.current_chat_index = len(self.chats) - 1
        self.current_mode = new_chat.mode
        self._update_mode_ui()
        self._update_chat_list()
        self._update_chat()
        self._scroll_to_bottom()
        self._save_chats()

    def _switch_to_chat(self, index):
        if self.waiting:
            self.status_label.config(text="⏳ Дождись ответа!")
            self.root.after(2000, lambda: self.status_label.config(text=""))
            return
        if self._updating:
            return
        if 0 <= index < len(self.chats):
            self.current_chat_index = index
            chat = self.chats[index]
            self.chat_name_label.config(text=chat.name)
            self.current_mode = chat.mode
            self._update_mode_ui()
            self._update_chat()
            self._scroll_to_bottom()
            self._update_chat_list()

    def _rename_chat(self):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        if self.current_chat_index < len(self.chats):
            chat = self.chats[self.current_chat_index]
            new_name = simpledialog.askstring(
                "Переименовать чат",
                "Введите новое название:",
                initialvalue=chat.name
            )
            if new_name and new_name.strip():
                chat.rename(new_name.strip())
                self.chat_name_label.config(text=chat.name)
                self._update_chat_list()
                self._save_chats()

    def _delete_chat(self, index):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        if len(self.chats) <= 1:
            messagebox.showinfo("Нельзя удалить", "Должен остаться хотя бы один чат")
            return
        if messagebox.askyesno("Удалить чат", f"Удалить '{self.chats[index].name}'?"):
            del self.chats[index]
            if self.current_chat_index >= len(self.chats):
                self.current_chat_index = len(self.chats) - 1
            self.current_mode = self.chats[self.current_chat_index].mode
            self._update_mode_ui()
            self._update_chat_list()
            self._switch_to_chat(self.current_chat_index)
            self._save_chats()

    def _update_chat_list(self):
        for widget in self.chat_list_frame.winfo_children():
            widget.destroy()
        self.chat_buttons = []

        for i, chat in enumerate(self.chats):
            frame = tk.Frame(self.chat_list_frame, bg=self.colors["sidebar"])
            frame.pack(fill=tk.X, pady=1)

            chat_btn = tk.Button(
                frame,
                text=chat.name,
                bg=self.colors["tab_selected"] if i == self.current_chat_index else self.colors["tab_normal"],
                fg="#d0d0e0" if i == self.current_chat_index else "#8a8aaa",
                font=("Segoe UI", 10),
                relief=tk.FLAT,
                borderwidth=0,
                anchor=tk.W,
                padx=8,
                pady=4,
                cursor="hand2" if not self.waiting else "arrow",
                state=tk.NORMAL if not self.waiting else tk.DISABLED,
                command=lambda idx=i: self._switch_to_chat(idx)
            )
            chat_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            self.chat_buttons.append(chat_btn)

            del_btn = tk.Button(
                frame,
                text="✕",
                bg=self.colors["sidebar"],
                fg="#5a3a3a",
                font=("Segoe UI", 8),
                relief=tk.FLAT,
                borderwidth=0,
                padx=6,
                pady=4,
                cursor="hand2" if not self.waiting else "arrow",
                state=tk.NORMAL if not self.waiting else tk.DISABLED,
                activebackground="#2a1a1a",
                activeforeground="#ff4444",
                command=lambda idx=i: self._delete_chat(idx)
            )
            del_btn.pack(side=tk.RIGHT)

    # ------------------------------------------------------------
    # ПРЕРЫВАНИЕ ГЕНЕРАЦИИ
    # ------------------------------------------------------------
    def _stop_generation(self):
        self.stop_generation.set()
        self.status_label.config(text="⏹️ Остановка...")

    # ------------------------------------------------------------
    # ОСТАЛЬНЫЕ МЕТОДЫ
    # ------------------------------------------------------------
    def _close_context_menu(self, event=None):
        try:
            self.context_menu.grab_release()
            self.context_menu.unpost()
        except:
            pass

    def _toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        if self.sidebar_visible:
            self.sidebar.pack(side=tk.LEFT, fill=tk.Y, before=self.chat_container)
            self.menu_btn.config(text="✕")
        else:
            self.sidebar.pack_forget()
            self.menu_btn.config(text="☰")

    def _change_mode(self, mode_key):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        self.current_mode = mode_key
        if self.current_chat_index < len(self.chats):
            self.chats[self.current_chat_index].mode = mode_key
        self._update_mode_ui()
        self._save_chats()
        self._update_chat()
        self._scroll_to_bottom()

    def _toggle_search(self):
        self.search_enabled = not self.search_enabled
        if self.search_enabled:
            self.search_btn.config(fg="#4a8a5a", bg="#1a2a1a")
            self.search_indicator.config(text="🔍 Поиск включён")
            self.status_label.config(text="🔍 Поиск")
        else:
            self.search_btn.config(fg="#8a8aaa", bg=self.colors["sidebar"])
            self.search_indicator.config(text="")
            self.status_label.config(text="")

    def _on_input_key(self, event):
        if event.keysym == "Return" and not event.state & 0x1:
            text = self.input_field.get("1.0", tk.END).strip()
            if text.startswith("//pizdec") or text.startswith("//pizdetc"):
                self._activate_pizdec()
                self.input_field.delete("1.0", tk.END)
                return "break"
            self._send_message()
            return "break"

    def _activate_pizdec(self):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        if self.current_mode == "pizdec":
            self.current_mode = "normal"
            if self.current_chat_index < len(self.chats):
                self.chats[self.current_chat_index].mode = "normal"
            self._add_system_message("Режим: Обычный")
        else:
            self.current_mode = "pizdec"
            if self.current_chat_index < len(self.chats):
                self.chats[self.current_chat_index].mode = "pizdec"
            self._add_system_message("💀 СКРЫТЫЙ РЕЖИМ АКТИВИРОВАН!")
        self._update_mode_ui()
        self._update_chat()
        self._scroll_to_bottom()
        self._save_chats()

    def _add_system_message(self, text):
        if self.current_chat_index < len(self.chats):
            self.chats[self.current_chat_index].add("system", text)

    def _bind_keys(self):
        self.root.bind('<Control-n>', lambda e: self._add_new_chat())
        self.root.bind('<Control-b>', lambda e: self._toggle_sidebar())
        self.root.bind('<Control-c>', self._copy_selected)
        self.root.bind('<Escape>', lambda e: self.input_field.focus())

    def _send_message(self):
        if self.waiting:
            return
        text = self.input_field.get("1.0", tk.END).strip()
        if not text:
            return
        self.input_field.delete("1.0", tk.END)

        if self.current_chat_index >= len(self.chats):
            return

        chat = self.chats[self.current_chat_index]
        chat.add("user", text)

        self.waiting = True
        self.send_btn.config(state=tk.DISABLED, text="⏳")
        self.stop_btn.config(state=tk.NORMAL)
        self.input_field.config(state=tk.DISABLED)
        self._set_chat_buttons_state(False)

        self.stop_generation.clear()

        chat.add("jade", "")
        self._update_chat()
        self._scroll_to_bottom()

        self.current_reply = ""
        self._save_chats()

        # Запускаем периодическое автосохранение
        self._auto_save()

        threading.Thread(target=self._get_response_stream, args=(text,), daemon=True).start()

    def _append_chunk(self, chunk):
        self.current_reply += chunk
        if self.current_chat_index < len(self.chats):
            chat = self.chats[self.current_chat_index]
            if chat.messages and chat.messages[-1]["user"] == "jade":
                chat.messages[-1]["text"] = self.current_reply
        self._update_chat()
        self._scroll_to_bottom()

    def _get_response_stream(self, text):
        def callback(chunk):
            self.root.after(0, lambda: self._append_chunk(chunk))

        history = []
        if self.current_chat_index < len(self.chats):
            history = self.chats[self.current_chat_index].messages

        reply = ask_gemma_stream(
            text,
            history,
            self.current_mode,
            self.search_enabled,
            callback,
            self.stop_generation
        )

        if reply and not self.current_reply:
            self.root.after(0, lambda: self._append_chunk(reply))

        self.root.after(0, self._on_response_received)

    def _on_response_received(self):
        # Останавливаем автосохранение
        self._stop_auto_save()

        self.waiting = False
        self.send_btn.config(state=tk.NORMAL, text="Отправить")
        self.stop_btn.config(state=tk.DISABLED)
        self.input_field.config(state=tk.NORMAL)
        self._set_chat_buttons_state(True)
        self.input_field.focus()
        self._update_chat()
        self._scroll_to_bottom()

        # Сохраняем финальную версию чата
        self._save_chats()

        if self.stop_generation.is_set():
            self.status_label.config(text="⏹️ Прервано")
            self.root.after(2000, lambda: self.status_label.config(text=""))
            self.stop_generation.clear()

    def _clear_chat(self):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        if self.current_chat_index < len(self.chats):
            if messagebox.askyesno("Очистка", "Очистить этот чат?"):
                self.chats[self.current_chat_index].clear()
                self._update_chat()
                self.root.after(100, self._scroll_to_bottom)
                self._save_chats()

    def _export_chat(self):
        if self.waiting:
            messagebox.showinfo("Подожди", "Дождись ответа")
            return
        if self.current_chat_index >= len(self.chats):
            return
        chat = self.chats[self.current_chat_index]
        if not chat.messages:
            messagebox.showinfo("Экспорт", "Нет сообщений")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt")],
            initialfile=f"jade_{chat.name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        if not file_path:
            return
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("="*60 + f"\nJADE - {chat.name}\n")
                f.write(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n" + "="*60 + "\n\n")
                for msg in chat.messages:
                    if msg["user"] == "user":
                        f.write(f"[{msg['time']}] Пользователь:\n{msg['text']}\n\n")
                    elif msg["user"] == "jade":
                        f.write(f"[{msg['time']}] JADE:\n{msg['text']}\n\n")
                    else:
                        f.write(f"{msg['text']}\n\n")
            messagebox.showinfo("Экспорт", f"Сохранено: {file_path}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _start_ollama_bg(self):
        if start_ollama():
            self.status_label.config(text="✅ Ollama запущен")
            self.root.after(2000, lambda: self.status_label.config(text=""))

    def _on_text_select(self, event):
        try:
            if self.chat_display.tag_ranges("sel"):
                self.selected_text = self.chat_display.get("sel.first", "sel.last")
            else:
                self.selected_text = ""
        except:
            self.selected_text = ""

    def _copy_selected(self, event=None):
        try:
            if self.chat_display.tag_ranges("sel"):
                text = self.chat_display.get("sel.first", "sel.last")
                if text:
                    self.root.clipboard_clear()
                    self.root.clipboard_append(text)
                    self.root.update()
                    self.status_label.config(text="✅ Скопировано!")
                    self.root.after(2000, lambda: self.status_label.config(text=""))
        except:
            pass
        finally:
            self._close_context_menu()
        return "break"

    def _copy_all(self):
        text = self.chat_display.get("1.0", tk.END)
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update()
            self.status_label.config(text="✅ Весь чат скопирован!")
            self.root.after(2000, lambda: self.status_label.config(text=""))
        self._close_context_menu()

    def _search_selected(self):
        if self.selected_text:
            query = self.selected_text.replace(" ", "+")
            webbrowser.open(f"https://duckduckgo.com/?q={query}")
            self.status_label.config(text="🌐 Открыт поиск")
            self.root.after(2000, lambda: self.status_label.config(text=""))
        self._close_context_menu()

    def _show_context_menu(self, event):
        try:
            self._close_context_menu()
            self.context_menu.tk_popup(event.x_root, event.y_root)
            self.context_menu.grab_set()
        except:
            pass

    def _update_chat(self):
        if self._updating:
            return
        self._updating = True
        try:
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete("1.0", tk.END)

            if self.current_chat_index >= len(self.chats):
                self._updating = False
                return

            for msg in self.chats[self.current_chat_index].messages:
                if msg["user"] == "user":
                    self.chat_display.insert(tk.END, f"{msg['time']}\n", "time_user")
                    self.chat_display.insert(tk.END, f"{msg['text']}\n\n", "user")
                elif msg["user"] == "jade":
                    if msg["text"]:
                        self.chat_display.insert(tk.END, f"{msg['time']}\n", "time_jade")
                        text = msg["text"]
                        if self.current_mode == "pizdec":
                            self.chat_display.insert(tk.END, f"{text}\n\n", "pizdec")
                        elif "Источники:" in text:
                            parts = text.split("Источники:")
                            self.chat_display.insert(tk.END, f"{parts[0]}\n", "jade")
                            self.chat_display.insert(tk.END, f"Источники:{parts[1]}\n", "source")
                        else:
                            self.chat_display.insert(tk.END, f"{text}\n\n", "jade")
                else:
                    self.chat_display.insert(tk.END, f" {msg['text']}\n\n", "system")

            self.chat_display.config(state=tk.DISABLED)
        finally:
            self._updating = False

    def _scroll_to_bottom(self):
        self.chat_display.see(tk.END)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = JadeChat()
    app.run()
