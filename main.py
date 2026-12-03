import os
os.environ['KIVY_NO_ARGS'] = '1'

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.core.window import Window
import requests
import urllib.parse

# НАСТРОЙКА ЦВЕТОВ
Window.clearcolor = (0.05, 0.05, 0.05, 1) 

# ТВОЙ URL БАЗЫ ДАННЫХ (уже вставлен)
FIREBASE_URL = "https://vexgg-8de06-default-rtdb.europe-west1.firebasedatabase.app/"

# --- ЭКРАН ВХОДА ---
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        layout.add_widget(Label(text="VEX", font_size='40sp', color=(0, 0.9, 0.4, 1)))
        
        self.nick_input = TextInput(hint_text='Ник', multiline=False, background_color=(0.15, 0.15, 0.15, 1), foreground_color=(1,1,1,1))
        layout.add_widget(self.nick_input)
        
        self.pass_input = TextInput(hint_text='Пароль', password=True, multiline=False, background_color=(0.15, 0.15, 0.15, 1), foreground_color=(1,1,1,1))
        layout.add_widget(self.pass_input)
        
        btn = Button(text="Войти", background_color=(0, 0.9, 0.4, 1), color=(0,0,0,1), size_hint_y=None, height=50)
        btn.bind(on_press=self.login)
        layout.add_widget(btn)
        self.add_widget(layout)

    def login(self, instance):
        nick = self.nick_input.text.strip()
        if not nick: return
        App.get_running_app().my_nick = nick
        
        # Регистрируем пользователя в базе, чтобы его можно было найти
        encoded_nick = urllib.parse.quote(nick)
        try:
            requests.patch(f"{FIREBASE_URL}users/{encoded_nick}.json", json={"nick": nick, "status": "online"})
        except: pass
        
        self.manager.current = 'main'

# --- ГЛАВНЫЙ ЭКРАН С ВКЛАДКАМИ ---
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical')
        
        self.content = BoxLayout(orientation='vertical')
        self.layout.add_widget(self.content)
        
        # НИЖНЯЯ ПАНЕЛЬ
        bottom_bar = BoxLayout(size_hint_y=None, height=60, spacing=2)
        btn_chats = Button(text="Чаты", background_color=(0, 0.9, 0.4, 1), color=(0,0,0,1))
        btn_chats.bind(on_press=lambda x: self.switch_tab('chats'))
        btn_contacts = Button(text="Контакты", background_color=(0.15, 0.15, 0.15, 1), color=(1,1,1,1))
        btn_contacts.bind(on_press=lambda x: self.switch_tab('contacts'))
        btn_settings = Button(text="Настройки", background_color=(0.15, 0.15, 0.15, 1), color=(1,1,1,1))
        btn_settings.bind(on_press=lambda x: self.switch_tab('settings'))
        
        bottom_bar.add_widget(btn_chats)
        bottom_bar.add_widget(btn_contacts)
        bottom_bar.add_widget(btn_settings)
        self.layout.add_widget(bottom_bar)
        
        self.add_widget(self.layout)
        self.switch_tab('chats')

    def switch_tab(self, tab):
        self.content.clear_widgets()
        if tab == 'chats':
            self.build_chats_list()
        elif tab == 'contacts':
            self.build_contacts()
        elif tab == 'settings':
            self.build_settings()

    def build_chats_list(self):
        layout = BoxLayout(orientation='vertical')
        
        # Поиск
        self.search_input = TextInput(hint_text='Поиск чатов...', multiline=False, size_hint_y=None, height=50, background_color=(0.1, 0.1, 0.1, 1), foreground_color=(1,1,1,1))
        layout.add_widget(self.search_input)

        # Кнопка "Новый чат"
        btn_new = Button(text="+ Новый чат", size_hint_y=None, height=50, background_color=(0, 0.9, 0.4, 1), color=(0,0,0,1))
        btn_new.bind(on_press=self.show_add_friend_popup)
        layout.add_widget(btn_new)

        self.scroll = ScrollView()
        self.chats_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5, padding=10)
        self.chats_box.bind(minimum_height=self.chats_box.setter('height'))
        
        self.empty_label = Label(text="Список пуст.\nДобавьте друга, чтобы начать общение.", color=(0.5, 0.5, 0.5, 1))
        self.chats_box.add_widget(self.empty_label)
        
        self.scroll.add_widget(self.chats_box)
        layout.add_widget(self.scroll)
        self.content.add_widget(layout)

    def show_add_friend_popup(self, instance):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(Label(text="Введите ник друга:", color=(1,1,1,1)))
        nick_input = TextInput(multiline=False, background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1,1,1,1))
        content.add_widget(nick_input)
        
        btn_layout = BoxLayout(size_hint_y=None, height=50)
        btn_cancel = Button(text='Отмена')
        btn_add = Button(text='Добавить', background_color=(0, 0.9, 0.4, 1), color=(0,0,0,1))
        
        btn_layout.add_widget(btn_cancel)
        btn_layout.add_widget(btn_add)
        content.add_widget(btn_layout)

        popup = Popup(title="Новый чат", content=content, size_hint=(0.8, 0.4))
        btn_cancel.bind(on_press=popup.dismiss)
        btn_add.bind(on_press=lambda x: self.add_friend(nick_input.text, popup))
        popup.open()

    def add_friend(self, friend_nick, popup):
        friend_nick = friend_nick.strip()
        if not friend_nick or friend_nick == App.get_running_app().my_nick:
            popup.dismiss()
            return
        
        encoded_nick = urllib.parse.quote(friend_nick)
        try:
            res = requests.get(f"{FIREBASE_URL}users/{encoded_nick}.json")
            if res.status_code == 200 and res.text != 'null':
                self.empty_label.text = ""
                chat_btn = Button(text=f"💬 {friend_nick}\nНажмите, чтобы открыть чат", size_hint_y=None, height=60, background_color=(0.15, 0.15, 0.15, 1), color=(1,1,1,1))
                chat_btn.bind(on_press=lambda x: self.open_dialog(friend_nick))
                self.chats_box.add_widget(chat_btn)
            else:
                popup.title = "Пользователь не найден"
        except Exception as e:
            print(e)
        popup.dismiss()

    def open_dialog(self, friend_nick):
        # Переход на экран чата с этим другом
        App.get_running_app().current_chat = friend_nick
        self.manager.current = 'chat'

    def build_contacts(self):
        layout = BoxLayout(orientation='vertical', padding=10)
        layout.add_widget(Label(text="Ваши контакты", color=(0, 0.9, 0.4, 1), size_hint_y=None, height=50))
        self.content.add_widget(layout)

    def build_settings(self):
        layout = BoxLayout(orientation='vertical', padding=10)
        layout.add_widget(Label(text=f"Вы вошли как:\n{App.get_running_app().my_nick}", color=(1,1,1,1)))
        btn_logout = Button(text="Выйти", size_hint_y=None, height=50, background_color=(0.8, 0.2, 0.2, 1))
        btn_logout.bind(on_press=lambda x: self.logout())
        layout.add_widget(btn_logout)
        self.content.add_widget(layout)

    def logout(self):
        App.get_running_app().my_nick = ""
        self.manager.current = 'login'

# --- ЭКРАН САМОГО ЧАТА (ЛИЧНЫЕ СООБЩЕНИЯ) ---
class ChatScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical')
        
        # Верхняя панель с кнопкой "Назад"
        top_bar = BoxLayout(size_hint_y=None, height=50)
        back_btn = Button(text="< Назад", size_hint_x=None, width=100, background_color=(0.1, 0.1, 0.1, 1), color=(0, 0.9, 0.4, 1))
        back_btn.bind(on_press=lambda x: self.go_back())
        self.title_label = Label(text="Чат", color=(1,1,1,1))
        top_bar.add_widget(back_btn)
        top_bar.add_widget(self.title_label)
        self.layout.add_widget(top_bar)

        # Область сообщений
        self.scroll = ScrollView()
        self.msg_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5, padding=5)
        self.msg_box.bind(minimum_height=self.msg_box.setter('height'))
        self.scroll.add_widget(self.msg_box)
        self.layout.add_widget(self.scroll)

        # Поле ввода
        input_area = BoxLayout(size_hint_y=None, height=50, spacing=5)
        self.text_input = TextInput(hint_text='Сообщение...', multiline=False, background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1,1,1,1))
        self.text_input.bind(on_text_validate=self.send_message)
        send_btn = Button(text='➤', size_hint_x=None, width=50, background_color=(0, 0.9, 0.4, 1), color=(0,0,0,1))
        send_btn.bind(on_press=self.send_message)
        
        input_area.add_widget(self.text_input)
        input_area.add_widget(send_btn)
        self.layout.add_widget(input_area)
        
        self.add_widget(self.layout)
        self.current_friend = ""

    def on_enter(self):
        # Вызывается при переходе на этот экран
        self.current_friend = App.get_running_app().current_chat
        self.title_label.text = self.current_friend
        self.msg_box.clear_widgets()
        Clock.schedule_interval(self.check_messages, 2)

    def on_leave(self):
        Clock.unschedule(self.check_messages)

    def go_back(self):
        self.manager.current = 'main'

    def send_message(self, instance):
        text = self.text_input.text.strip()
        if not text: return
        
        me = App.get_running_app().my_nick
        # Создаем уникальный ID для чата (сортируем ники по алфавиту, чтобы у обоих был один ID)
        chat_id = "_".join(sorted([me, self.current_friend]))
        encoded_chat_id = urllib.parse.quote(chat_id)
        
        data = {"author": me, "text": text, "time": str(Clock.get_time())}
        try:
            requests.post(f"{FIREBASE_URL}chats/{encoded_chat_id}.json", json=data)
            self.text_input.text = ''
        except Exception as e:
            print("Ошибка:", e)

    def check_messages(self, dt):
        me = App.get_running_app().my_nick
        chat_id = "_".join(sorted([me, self.current_friend]))
        encoded_chat_id = urllib.parse.quote(chat_id)
        
        try:
            res = requests.get(f"{FIREBASE_URL}chats/{encoded_chat_id}.json")
            if res.status_code == 200 and res.text != 'null':
                messages = res.json()
                self.msg_box.clear_widgets()
                
                # Сортируем по времени
                sorted_msgs = sorted(messages.values(), key=lambda x: float(x.get('time', 0)))
                
                for msg in sorted_msgs:
                    author = msg.get('author', '')
                    text = msg.get('text', '')
                    color = (0, 0.9, 0.4, 1) if author == me else (0.8, 0.8, 0.8, 1)
                    
                    lbl = Label(text=f"[b]{author}[/b]: {text}", markup=True, color=color, size_hint_y=None, height=40, halign='left')
                    lbl.bind(size=lbl.setter('text_size'))
                    self.msg_box.add_widget(lbl)
        except Exception:
            pass

class VexApp(App):
    my_nick = ""
    current_chat = ""
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(ChatScreen(name='chat'))
        return sm

if __name__ == '__main__':
    VexApp().run()
