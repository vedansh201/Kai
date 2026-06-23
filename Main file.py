import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, 
    QHBoxLayout, QVBoxLayout, QStackedWidget, QListWidgetItem,
     QLineEdit, QListWidget,QFileDialog,QSlider,QGridLayout,QMessageBox
)
from PyQt6.QtCore import QTimer, QDateTime, Qt, QPointF, QUrl, QRect 
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QIcon, QPixmap
import math
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
import json
from datetime import date
import os
import copy
import random

class AnalogClock(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(100)   
        
        self.accent_color = "#00d4ff"

    def set_accent_color(self, color):
        self.accent_color = color
        self.update() 

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Get current time
        current_time = QDateTime.currentDateTime().time()
        hour = current_time.hour() % 12
        minute = current_time.minute()
        second = (
                  current_time.second()
                 +current_time.msec() / 1000
                ) 
        # Center point and radius
        center_x = self.width() / 2
        center_y = self.height() / 2
        radius = min(self.width(), self.height()) / 2 - 15

        center = QPointF(center_x, center_y)

        # === Draw clock face ===
        painter.setPen(QPen(QColor(self.accent_color), 8))
        painter.setBrush(QBrush(QColor("#1e1e2e")))
        painter.drawEllipse(center, radius, radius)

        # Inner ring
        painter.setPen(QPen(QColor(self.accent_color), 3))
        painter.drawEllipse(center, radius - 8, radius - 8)

        # === Draw hour marks (12 lines) ===
        painter.setPen(QPen(Qt.GlobalColor.white, 3))
        for i in range(12):
            angle = math.radians(i * 30 - 90)
            x1 = center_x + (radius - 20) * math.cos(angle)
            y1 = center_y + (radius - 20) * math.sin(angle)
            x2 = center_x + (radius - 8) * math.cos(angle)
            y2 = center_y + (radius - 8) * math.sin(angle)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # === Hour Hand ===
        hour_angle = math.radians((hour + minute / 60) * 30 - 90)
        hour_length = radius * 0.5
        hx = center_x + hour_length * math.cos(hour_angle)
        hy = center_y + hour_length * math.sin(hour_angle)
        painter.setPen(QPen(QColor(self.accent_color), 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(center, QPointF(hx, hy))

        # === Minute Hand ===
        minute_angle = math.radians((minute + second / 60) * 6 - 90)
        minute_length = radius * 0.72
        mx = center_x + minute_length * math.cos(minute_angle)
        my = center_y + minute_length * math.sin(minute_angle)
        painter.setPen(QPen(QColor(self.accent_color), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(center, QPointF(mx, my))

        # === Second Hand ===
        second_angle = math.radians(second * 6 - 90)
        second_length = radius * 0.82
        sx = center_x + second_length * math.cos(second_angle)
        sy = center_y + second_length * math.sin(second_angle)
        painter.setPen(QPen(QColor(self.accent_color), 2))
        painter.drawLine(center, QPointF(sx, sy))

        # Center dot
        painter.setBrush(QBrush(QColor(self.accent_color)))
        painter.drawEllipse(center, 7, 7)

class DeskMate(QWidget):
    def __init__(self):
         super().__init__()
         self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
         self.audio_output = QAudioOutput()
         self.player = QMediaPlayer()
         self.player.setAudioOutput(self.audio_output)
         self.player.positionChanged.connect(
             self.update_position
         )

         self.player.durationChanged.connect( 
             self.update_duration
         )

         self.player.mediaStatusChanged.connect(
             self.song_finished
        )
         

         self.setWindowTitle("Kai")
         self.resize(1000, 650)
         self.board = [
             [0,0,0,0],
             [0,0,0,0],
             [0,0,0,0],
             [0,0,0,0]
         ]
         self.high_score = 0
         self.setWindowIcon(QIcon("Kai_icon.png"))
         self.accent_color = "#00d4ff"
         self.high_score = 0
         self.load_high_score()

    
         self.background_label = QLabel(self)
         self.background_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
         self.background_label.setGeometry(self.rect())
         self.background_label.lower()
         self.background_label.hide()
         self.bg_pixmap_original = None

         self.init_ui()
         self.load_songs()
         self.update_dashboard_cards()
         self.start_live_clock()
         self.load_daily_quote()
         self.load_settings()
         

    def apply_theme(self, theme):
         bg_image = None

         if theme == "dark":
             bg = "#0a0a0a"
             card = "#181824"
             accent = "#00d4ff"

         elif theme == "forest":
             bg = "#1f2d1f"
             card = "#2f4530"
             accent = "#5ec269"

         elif theme == "ocean":
             bg = "#061144"
             card = "#c65a5a"
             accent = "#4fc3f7"

         elif theme == "onepiece":
            
             bg = "transparent"
             card = "rgba(25, 18, 12, 190)"
             accent = "#ffd23f"
             bg_image = "one.png"   

         self.accent_color = accent
         self.analog_clock.set_accent_color(accent)
         self.set_background_image(bg_image)

         self.setStyleSheet(f"""
             QWidget {{
             background-color: {bg};
             color: white;
             }}

             QPushButton {{
                 background-color: {card};
                 border-radius: 10px;
                 padding: 10px;
                 color: white;
             }}

             QPushButton:hover {{
                 background-color: {accent};
             }}
         """)
         self.save_settings(theme)
        
    def set_background_image(self, image_path):
         """Loads image_path as a full-window background, or hides it
         if image_path is None / the file doesn't exist."""
         if image_path and os.path.exists(image_path):
             self.bg_pixmap_original = QPixmap(image_path)
             self.refresh_background_pixmap()
             self.background_label.show()
             self.background_label.lower()
         else:
             self.bg_pixmap_original = None
             self.background_label.hide()
             self.background_label.clear()

    def refresh_background_pixmap(self):
         """Rescales the stored original pixmap to cover the current
         window size (cropping overflow) without distorting it."""
         if self.bg_pixmap_original and not self.bg_pixmap_original.isNull():
             self.background_label.setGeometry(self.rect())
             scaled = self.bg_pixmap_original.scaled(
                 self.size(),
                 Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                 Qt.TransformationMode.SmoothTransformation
             )
             self.background_label.setPixmap(scaled)

    def resizeEvent(self, event):
         self.background_label.setGeometry(self.rect())
         if self.bg_pixmap_original:
             self.refresh_background_pixmap()
         super().resizeEvent(event)

    def load_settings(self):
         try:
             with open("settings.json", "r") as file:
                 settings = json.load(file)

             theme = settings.get("theme", "dark")
             self.apply_theme(theme)

         except FileNotFoundError:
             self.apply_theme("dark")

    def update_task_count(self):
         total = self.task_list.count()
         completed = 0

         for i in range(total):
             item = self.task_list.item(i)

             if item.checkState() == Qt.CheckState.Checked:
                 completed += 1

         remaining = total - completed

         self.tasks_label.setText(f"Tasks Remaining: {remaining}")

         if total > 0:
             percent = int((completed / total) * 100)
             self.progress_label.setText(
                 f"Completed: {completed}/{total} ({percent}%)"
             )
         else:
             self.progress_label.setText("Completed: 0/0 (0%)")
         self.update_dashboard_cards()
    
    def save_songs(self):
         songs = []

         for i in range(self.song_list.count()):
             item = self.song_list.item(i)

             songs.append({
                 "name": item.text(),
                 "path": item.data(Qt.ItemDataRole.UserRole)
             })

         with open("songs.json", "w") as file:
             json.dump(songs, file)
    
    def update_position(self, position):
         self.progress_slider.setValue(position)

         seconds = position // 1000
         minutes = seconds // 60
         seconds = seconds % 60

         self.current_time_label.setText(
             f"{minutes}:{seconds:02d}"
         )

    def update_duration(self, duration):
         self.progress_slider.setRange(0, duration)

         seconds = duration // 1000
         minutes = seconds // 60
         seconds = seconds % 60

         self.total_time_label.setText(
             f"{minutes}:{seconds:02d}"
         )

    def load_songs(self):
         try:
             with open("songs.json", "r") as file:
               songs = json.load(file)

             for song in songs:
                 item = QListWidgetItem(song["name"])
                 item.setData(
                     Qt.ItemDataRole.UserRole,
                     song["path"]
                 )

                 self.song_list.addItem(item)
                 self.update_dashboard_cards()
         except FileNotFoundError:
             pass

    def add_task(self):
        task = self.task_input.text()

        if task:
             item =QListWidgetItem(task)
             item.setFlags( 
                 item.flags() | Qt.ItemFlag.ItemIsUserCheckable
             )
             item.setCheckState(Qt.CheckState.Unchecked)
             self.task_list.addItem(item)
             self.task_input.clear()
             self.save_tasks()
             self.update_task_count()

    def load_tasks(self):
         try:
             with open("tasks.json", "r") as file:
                 tasks = json.load(file)

             for task in tasks:
                 item = QListWidgetItem(task["text"])
                 item.setFlags(
                     item.flags() | Qt.ItemFlag.ItemIsUserCheckable

                 )
                 if task["done"]:
                     item.setCheckState(Qt.CheckState.Checked)  
                 else :
                        item.setCheckState(Qt.CheckState.Unchecked)
       
                 self.task_list.addItem(item) 
         except FileNotFoundError:
             pass
    
    def delete_task(self):
        row= self.task_list.currentRow()

        if row >= 0:
            self.task_list.takeItem(row)
            self.save_tasks()

    def save_tasks(self):
        tasks = []

        for i in range(self.task_list.count()):
             item = self.task_list.item(i)

             tasks.append({
                 "text": item.text(),
                 "done": item.checkState() == Qt.CheckState.Checked
             })

        with open("tasks.json", "w") as file:
             json.dump(tasks, file)
        self.update_task_count()

    def load_daily_quote(self):
         try:
             with open("quotes.json", "r") as file:
                 quotes = json.load(file)

             day_number = date.today().toordinal()

             quote = quotes[day_number % len(quotes)]

             self.quote_label.setText(f"💭 Quote of the Day\n\n{quote}")

         except Exception as e:
             print("QUOTE ERROR:", e)
             self.quote_label.setText("No quote available.")
    
    def update_greeting(self):
         hour = QDateTime.currentDateTime().time().hour()

         if hour < 12:
              greeting = " Good Morning, Sire"
         elif hour < 18:
              greeting = "Hope you doing good, Sire"
         else:
             greeting = " Ready for your order, Sire"

         self.greeting_label.setText(greeting)
    
    def save_settings(self, theme):
         settings = {
             "theme": theme
         }
         with open("settings.json", "w") as file:
             json.dump(settings, file)

    def play_song(self):
         if self.player.playbackState() == QMediaPlayer.PlaybackState.PausedState:
              self.player.play()
              return

         item = self.song_list.currentItem()

         if item:
             file_path = item.data(Qt.ItemDataRole.UserRole)

             self.player.setSource(
                 QUrl.fromLocalFile(file_path)
             )

             self.now_playing.setText(
                 f"Now Playing: {item.text()}"
             )

             self.player.play()

    def delete_song(self):
         row = self.song_list.currentRow()

         if row >= 0:
             self.song_list.takeItem(row)
             self.save_songs()   

    def add_song(self):
         files, _ = QFileDialog.getOpenFileNames(
             self,
            "Select Songs",
             "",
            "Audio Files (*.mp3 *.wav)"
         )

         for file in files:
             item = QListWidgetItem(os.path.basename(file))

             item.setData(
                 Qt.ItemDataRole.UserRole,
                 file
             )

             self.song_list.addItem(item)
             self.save_songs()
             self.update_dashboard_cards()

    def song_finished(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:

             current_row = self.song_list.currentRow()

             next_row = current_row + 1

             if next_row >= self.song_list.count():
                 next_row = 0

             self.song_list.setCurrentRow(next_row)

             self.play_song()
    
    def next_song(self):
         current_row = self.song_list.currentRow()

         if current_row < self.song_list.count() - 1:
             self.song_list.setCurrentRow(current_row + 1)
             self.play_song()

    def previous_song(self):
         current_row = self.song_list.currentRow()

         if current_row > 0:
             self.song_list.setCurrentRow(current_row - 1)
             self.play_song()
  
    def update_dashboard_cards(self):
         tasks_left = 0

         for i in range(self.task_list.count()):
             item = self.task_list.item(i)

             if item.checkState() != Qt.CheckState.Checked:
                 tasks_left += 1

         song_count = self.song_list.count()

         self.tasks_card.setText(
             f"Tasks Left\n\n{tasks_left}"
         )

         self.songs_card.setText(
             f"Songs\n\n{song_count}"
         )


    def load_high_score(self):
         try:
             with open("highscore_2048.json", "r") as file:
                 data = json.load(file)
                 self.high_score = data.get("high_score", 0)

         except:
             self.high_score = 0
    
    def save_high_score(self):
         data = {
             "high_score": self.high_score
         }

         with open("highscore_2048.json", "w") as file:
             json.dump(data, file, indent=4)

    def create_2048_page(self):
         page = QWidget()
         layout = QVBoxLayout(page)

         title = QLabel("2048")
         title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
         title.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.score_label = QLabel("Score: 0")
         self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.high_score_label = QLabel(
             f"High Score: {self.high_score}"
         )
         self.high_score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         layout.addWidget(title)
         layout.addWidget(self.score_label)
         layout.addWidget(self.high_score_label)

         new_game_btn = QPushButton("🔄 New Game")
         new_game_btn.clicked.connect(self.start_2048_game)

         layout.addWidget(new_game_btn)

         grid_widget = QWidget()
         grid = QGridLayout(grid_widget)
         grid.setSpacing(8)
         grid.setContentsMargins(0, 0, 0, 0)

         self.tiles = []

         for row in range(4):
             row_tiles = []

             for col in range(4):
                 tile = QLabel("")
                 tile.setFixedSize(95, 95)
                 tile.setAlignment(Qt.AlignmentFlag.AlignCenter)

                 tile.setStyleSheet("""
                      QLabel{
                         background-color:#3a3a4a;
                         border-radius:10px;
                         font-size:24px;
                         font-weight:bold;
                         color:white;
                 }
                 """)

                 grid.addWidget(tile, row, col)
                 row_tiles.append(tile)

             self.tiles.append(row_tiles)

         layout.addWidget(grid_widget)

         return page
    def can_move(self):
         for row in range(4):
             for col in range(4):

                if self.board[row][col] == 0:
                     return True

                if col < 3 and self.board[row][col] == self.board[row][col + 1]:
                     return True

                if row < 3 and self.board[row][col] == self.board[row + 1][col]:
                     return True

         return False
        
    def compress_row(self, row):
         new_row = [num for num in row if num != 0]

         i = 0
         while i < len(new_row) - 1:
             if new_row[i] == new_row[i + 1]:
                 new_row[i] *= 2
                 self.score += new_row[i]
                 if self.score > self.high_score:
                     self.high_score = self.score
                     self.high_score_label.setText(
                         f"High Score: {self.high_score}"
                     )
                     self.save_high_score()
                 new_row.pop(i + 1)
             i += 1

         while len(new_row) < 4:
             new_row.append(0)

         return new_row
    
    def move_left(self):
         moved = False

         for row in range(4):
             old = self.board[row][:]
             self.board[row] = self.compress_row(self.board[row])

             if old != self.board[row]:
                 moved = True

         if moved:
             self.spawn_tile()

         self.score_label.setText(f"Score: {self.score}")
         self.update_2048_board()
         if not self.can_move():
             QMessageBox.information(
                 self,
                 "FIALURE",
                 f"Final Score: {self.score}"
             )
  
    def move_right(self):
         moved = False

         for row in range(4):
             old = self.board[row][:]

             reversed_row = self.board[row][::-1]
             reversed_row = self.compress_row(reversed_row)

             self.board[row] = reversed_row[::-1]

             if old != self.board[row]:
                 moved = True
  
         if moved:
             self.spawn_tile()

         self.score_label.setText(f"Score: {self.score}")
         self.update_2048_board()
         if not self.can_move():
             QMessageBox.information(
                 self,
                 "Game Over",
                 f"Final Score: {self.score}"
             )


    def move_up(self):
         moved = False

         for col in range(4):
             old_col = [self.board[row][col] for row in range(4)]

             new_col = self.compress_row(old_col)

             for row in range(4):
                 self.board[row][col] = new_col[row]

             if old_col != new_col:
                 moved = True

         if moved:
             self.spawn_tile()

         self.score_label.setText(f"Score: {self.score}")
         self.update_2048_board()
         if not self.can_move():
             QMessageBox.information(
                 self,
                 "Game Over",
                 f"Final Score: {self.score}"
             )

    def move_down(self):
         moved = False

         for col in range(4):
             old_col = [self.board[row][col] for row in range(4)]

             reversed_col = old_col[::-1]
             reversed_col = self.compress_row(reversed_col)

             new_col = reversed_col[::-1]

             for row in range(4):
                 self.board[row][col] = new_col[row]

             if old_col != new_col:
               moved = True

         if moved:
             self.spawn_tile()

         self.score_label.setText(f"Score: {self.score}")
         self.update_2048_board()
         if not self.can_move():
             QMessageBox.information(
                 self,
                 "Game Over",
                 f"Final Score: {self.score}"
             )

    def update_2048_board(self):
         colors = {
             0: "#3a3a4a",
             2: "#eee4da",
             4: "#ede0c8",
             8: "#f2b179",
             16: "#f59563",
             32: "#f67c5f",
             64: "#f65e3b",
             128: "#edcf72",
             256: "#edcc61",
             512: "#edc850",
             1024: "#edc53f",
              2048: "#edc22e"
         }

         for row in range(4):
             for col in range(4):
                 value = self.board[row][col]

                 if value == 0:
                     text = ""
                 else:
                     text = str(value)

                 bg = colors.get(value, "#3c3a32")

                 self.tiles[row][col].setText(text)

                 self.tiles[row][col].setStyleSheet(f"""
                     QLabel {{
                         background-color: {bg};
                         border-radius: 10px;
                         font-size: 24px;
                         font-weight: bold;
                         color: {"#776e65" if value <= 4 else "white"};
                     }}
                     """)

    def spawn_tile(self):
         empty = []

         for row in range(4):
             for col in range(4):
                 if self.board[row][col] == 0:
                     empty.append((row, col))

         if empty:
             row, col = random.choice(empty)

             if random.random() < 0.9:
                 self.board[row][col] = 2
             else:
                self.board[row][col] = 4

    def start_2048_game(self):
         self.board = [[0] * 4 for _ in range(4)]
         self.score = 0

         self.spawn_tile()
         self.spawn_tile()

         self.update_2048_board()
         self.score_label.setText("Score: 0")


    def update_dashboard_cards(self):
         print("updating cards")

         tasks_left = 0

         for i in range(self.task_list.count()):
             item = self.task_list.item(i)

             if item.checkState() != Qt.CheckState.Checked:
                 tasks_left += 1

         song_count = self.song_list.count()

         self.tasks_card.setText(
             f"Tasks Left\n\n{tasks_left}"
         )

         self.songs_card.setText(
             f"Songs\n\n{song_count}"
         )
         print("Songs in list:", self.song_list.count())

    def keyPressEvent(self, event):
         if self.stack.currentWidget() != self.page_2048:
             return

         if event.key() == Qt.Key.Key_Left:
             self.move_left()

         elif event.key() == Qt.Key.Key_Right:
             self.move_right()

         elif event.key() == Qt.Key.Key_Up:
             self.move_up()

         elif event.key() == Qt.Key.Key_Down:
             self.move_down()

    def init_ui(self):
        main_layout = QHBoxLayout(self)

        # ========== LEFT SIDEBAR ==========
        sidebar = QVBoxLayout()
        sidebar.setContentsMargins(10, 20, 10, 20)
        sidebar.setSpacing(15)

        # Sidebar buttons
        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_checklist = QPushButton("Checklist")
        self.btn_music = QPushButton("Music")
        self.btn_games = QPushButton("Games")
        self.btn_settings = QPushButton("Settings")

        for btn in [self.btn_dashboard,
                    self.btn_checklist,
                    self.btn_music,
                    self.btn_games,
                    self.btn_settings]:

            btn.setStyleSheet("""
                 QPushButton {
                     background-color: #2a2a3a;
                     color: white;
                     border-radius: 10px;
                     font-size: 14px;
                 }

                 QPushButton:hover {
                     background-color: #35354d;
                 }
             """)

        for btn in [self.btn_dashboard, self.btn_checklist, self.btn_music, 
                    self.btn_games, self.btn_settings]:
            btn.setFixedHeight(45)
            sidebar.addWidget(btn)

        sidebar.addStretch()  # pushes buttons to top

        # Connect buttons to switch pages
        self.btn_dashboard.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_checklist.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_music.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_games.clicked.connect(lambda: self.stack.setCurrentIndex(3))
        self.btn_settings.clicked.connect(lambda: self.stack.setCurrentIndex(4))

        # ========== RIGHT SIDE - STACKED PAGES ==========
        self.stack = QStackedWidget()

        # Create all pages
        self.dashboard_page = self.create_dashboard_page()
        self.checklist_page = self.create_checklist_page()
        self.music_page = self.create_music_page()
        self.games_page = self.create_games_page()
        self.settings_page = self.create_settings_page()
        self.page_2048 = self.create_2048_page()
        self.page_solitaire = self.create_solitaire_page()
        self.start_2048_game()

        # Add pages to stack
        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.checklist_page)
        self.stack.addWidget(self.music_page)
        self.stack.addWidget(self.games_page)
        self.stack.addWidget(self.settings_page)
        self.stack.addWidget(self.page_2048)
        self.stack.addWidget(self.page_solitaire)
        
        # Add sidebar and stack to main layout
        main_layout.addLayout(sidebar, 1)      
        main_layout.addWidget(self.stack, 4)   

    # ==================== PAGE CREATION ====================

    def create_dashboard_page(self):
         page = QWidget()

         main_layout = QVBoxLayout(page)
         main_layout.setContentsMargins(40, 20, 40, 20)
         main_layout.setSpacing(15)

         title = QLabel("Dashboard")
         title.setFont(QFont("Arial", 26, QFont.Weight.Bold))
         title.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.greeting_label = QLabel()
         self.greeting_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
         self.greeting_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.progress_label = QLabel()
         self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.quote_label = QLabel()
         self.quote_label.setWordWrap(True)
         self.quote_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
         self.quote_label.setFont(QFont("Arial", 14))
         self.quote_label.setStyleSheet("""
             background-color: #2a2a3a;
             border-radius: 12px;
             padding: 15px;
              color: white;
            """)

         self.tasks_label = QLabel("Tasks Remaining: 0")
         self.tasks_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         self.tasks_card = QLabel("Tasks Left\n\n0")
         self.tasks_card.setFixedSize(220, 110)

         self.songs_card = QLabel("Songs\n\n0")
         self.songs_card.setFixedSize(220, 110)

         card_style = f"""
             QLabel {{
                 background-color: #2a2a3a;
                 border: 2px solid {self.accent_color};
                  border-radius: 12px;
                  padding: 10px;
                 font-size: 18px;
                 font-weight: bold;
             }}
             """

         self.tasks_card.setStyleSheet(card_style)
         self.songs_card.setStyleSheet(card_style)

         cards_layout = QHBoxLayout()
         cards_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
         cards_layout.addWidget(self.tasks_card)
         cards_layout.addWidget(self.songs_card)

         self.analog_clock = AnalogClock()
         self.analog_clock.setFixedSize(260, 260)

         self.time_label = QLabel()
         self.time_label.setFont(QFont("Arial", 32, QFont.Weight.Bold))
         self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
         self.time_label.setStyleSheet("color: #00d4ff;")

         self.date_label = QLabel()
         self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

         main_layout.addWidget(title)
         main_layout.addWidget(self.greeting_label)
         main_layout.addWidget(self.progress_label)

         main_layout.addWidget(self.quote_label)
         main_layout.addWidget(self.tasks_label)

         main_layout.addLayout(cards_layout)

         main_layout.addWidget(
             self.analog_clock,
             alignment=Qt.AlignmentFlag.AlignCenter
          )

         main_layout.addWidget(self.time_label)
         main_layout.addWidget(self.date_label)

         return page
       
    def create_checklist_page(self):
         page = QWidget()
         layout = QVBoxLayout(page)

         title = QLabel("Checklist")
         title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

         self.task_input = QLineEdit()
         self.task_input.setPlaceholderText("Enter a task...")

         add_btn = QPushButton("Add Task")
         delete_btn = QPushButton("Delete selected Task")
         self.task_list = QListWidget()
         self.task_list.itemChanged.connect(self.save_tasks)
         self.task_list.itemChanged.connect(self.update_task_count)
         self.load_tasks()

         self.task_input.returnPressed.connect(self.add_task)
         delete_btn.clicked.connect(self.delete_task)         
         add_btn.clicked.connect(self.add_task)

         layout.addWidget(title)
         layout.addWidget(self.task_input)
         layout.addWidget(add_btn)
         layout.addWidget(delete_btn)
         layout.addWidget(self.task_list)

         return page

    def create_music_page(self):
         page = QWidget()
         layout = QVBoxLayout(page)

         title = QLabel("Musician")
         title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

         self.song_list = QListWidget()
         self.song_list.itemDoubleClicked.connect(
             lambda _: self.play_song()
        )

         add_song_btn = QPushButton("Add Song")
         add_song_btn.clicked.connect(self.add_song)
         delete_btn = QPushButton("Delete Song")
         delete_btn.clicked.connect(self.delete_song)

         self.now_playing = QLabel("No song selected")

         play_btn = QPushButton("Play")
         play_btn.clicked.connect(self.play_song)

         pause_btn = QPushButton("Pause")
         pause_btn.clicked.connect(self.player.pause)

         stop_btn = QPushButton("Stop")
         stop_btn.clicked.connect(self.player.stop)
        
         prev_btn = QPushButton("Previous")
         next_btn = QPushButton("Next")

         prev_btn.clicked.connect(self.previous_song)
         next_btn.clicked.connect(self.next_song)


         controls = QHBoxLayout()
         controls.addWidget(play_btn)
         controls.addWidget(pause_btn)
         controls.addWidget(stop_btn)
         controls.addWidget(prev_btn)
         controls.addWidget(next_btn)

         volume_slider = QSlider(Qt.Orientation.Horizontal)
         volume_slider.setRange(0, 100)
         volume_slider.setValue(50)

         volume_slider.valueChanged.connect(
             lambda value: self.audio_output.setVolume(value / 100)
         )
        
         self.progress_slider = QSlider(Qt.Orientation.Horizontal)
         self.progress_slider.setRange(0, 0)
        
         self.progress_slider.sliderMoved.connect(
             self.player.setPosition
        )

         self.current_time_label = QLabel("0:00")
         self.total_time_label = QLabel("0:00")

         time_layout = QHBoxLayout()

         time_layout.addWidget(self.current_time_label)
         time_layout.addStretch()
         time_layout.addWidget(self.total_time_label)

         layout.addWidget(title)
         layout.addWidget(add_song_btn)
         layout.addWidget(self.now_playing)
         layout.addWidget(self.song_list)

         layout.addLayout(controls)

         layout.addLayout(time_layout)     
         layout.addWidget(self.progress_slider)
        


         layout.addWidget(volume_slider)

         
         return page
        
    def create_games_page(self):
         page = QWidget()
         layout = QVBoxLayout(page)

         title = QLabel("Games")
         title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
         title.setAlignment(Qt.AlignmentFlag.AlignCenter)

         btn_2048 = QPushButton("🎲 2048")
         btn_solitaire = QPushButton("🃏 Solitaire")

         btn_2048.setFixedHeight(60)
         btn_solitaire.setFixedHeight(60)
         
         btn_2048.clicked.connect(
             lambda: self.stack.setCurrentWidget(self.page_2048)
         )

         btn_solitaire.clicked.connect(
             lambda: self.stack.setCurrentWidget(self.page_solitaire)
         )

         layout.addWidget(title)
         layout.addSpacing(20)

         layout.addWidget(btn_2048)
         layout.addWidget(btn_solitaire)

         layout.addStretch()

         return page
 
 
    def create_solitaire_page(self):
         page = QWidget()
         layout = QVBoxLayout(page)

         title = QLabel("Solitaire")
         title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
         title.setAlignment(Qt.AlignmentFlag.AlignCenter)

         # Score/info bar
         info_layout = QHBoxLayout()
         self.solitaire_moves_label = QLabel("Moves: 0")
         self.solitaire_score_label = QLabel("Score: 0")
         new_game_btn = QPushButton("🔄 New Game")
         new_game_btn.clicked.connect(self.start_solitaire_game)

         info_layout.addWidget(self.solitaire_moves_label)
         info_layout.addStretch()
         info_layout.addWidget(self.solitaire_score_label)
         info_layout.addWidget(new_game_btn)

         # Game canvas
         self.solitaire_canvas = SolitaireCanvas(self)
         self.solitaire_canvas.setMinimumHeight(700)

         layout.addWidget(title)
         layout.addLayout(info_layout)
         layout.addWidget(self.solitaire_canvas)

         return page

    def start_solitaire_game(self):
         self.solitaire_canvas.init_game()
         self.solitaire_moves_label.setText("Moves: 0")
         self.solitaire_score_label.setText("Score: 0")

    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        
        title = QLabel("Settings")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        darkbutn = QPushButton("Dark Knight")
        forestbutn = QPushButton("Grass")
        ocean_butn = QPushButton("Crimson Tide")
        onepiece_butn = QPushButton("🏴‍☠️ One Piece")

        darkbutn.clicked.connect(lambda: self.apply_theme("dark"))
        forestbutn.clicked.connect(lambda: self.apply_theme("forest"))
        ocean_butn.clicked.connect(lambda: self.apply_theme("ocean"))
        onepiece_butn.clicked.connect(lambda: self.apply_theme("onepiece"))

        layout.addWidget(title)
        layout.addWidget(darkbutn)
        layout.addWidget(forestbutn)
        layout.addWidget(ocean_butn)
        layout.addWidget(onepiece_butn)
        
        return page

    # ==================== LIVE CLOCK ====================

    def start_live_clock(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)   # update every 1 second
        self.update_clock()      # set initial time

    def update_clock(self):
        current = QDateTime.currentDateTime()
        self.time_label.setText(current.toString("hh:mm:ss"))
        self.date_label.setText(current.toString("dddd, dd MMMM yyyy"))
        
        self.update_greeting()


class SolitaireCanvas(QWidget):
    """Canvas for drawing and handling Solitaire game."""
    
    CARD_WIDTH = 80
    CARD_HEIGHT = 120
    PADDING = 20
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent_window = parent
        self.setStyleSheet("background-color: #1a4d2e;")
        self.move_history = []
        
        # Game state
        self.deck = []
        self.tableau = [[] for _ in range(7)]  # 7 columns
        self.tableau_facedown = [[] for _ in range(7)]  # Track which are face down
        self.foundations = [[] for _ in range(4)]  # 4 suits
        self.stock = []
        self.waste = []
        
        self.selected_card = None  # (pile_type, pile_index, card_index)
        self.valid_destinations = []  # List of (dest_type, dest_index) tuples
        self.moves = 0
        self.score = 0
        
        self.init_game()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    
    def init_game(self):
        """Initialize a new game of solitaire."""
        self.create_deck()
        self.shuffle_deck()
        self.setup_tableau()
        self.stock = self.deck[28:]
        self.waste = []
        self.foundations = [[] for _ in range(4)]
        self.selected_card = None
        self.valid_destinations = []
        self.moves = 0
        self.score = 0
        self.update()
    
    def create_deck(self):
        """Create a standard 52-card deck."""
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        self.deck = [(rank, suit) for suit in suits for rank in ranks]
    
    def shuffle_deck(self):
        """Shuffle the deck."""
        random.shuffle(self.deck)
    
    def setup_tableau(self):
        """Setup initial tableau: 7 columns with face-down and face-up cards."""
        self.tableau = [[] for _ in range(7)]
        self.tableau_facedown = [[] for _ in range(7)]
        
        idx = 0
        for col in range(7):
            # Add face-down cards
            for _ in range(col):
                self.tableau[col].append(self.deck[idx])
                self.tableau_facedown[col].append(True)
                idx += 1
            
            # Add the final face-up card
            self.tableau[col].append(self.deck[idx])
            self.tableau_facedown[col].append(False)
            idx += 1
    
    def mousePressEvent(self, event):
        """Handle mouse clicks for card selection and moves."""
        pos = event.pos()
        
        # Stock pile click
        stock_rect = self.get_stock_rect()
        if stock_rect.contains(pos):
            self.flip_stock()
            return
        
        # Check tableau columns
        for col in range(7):
            col_rect = self.get_tableau_rect(col)
            if col_rect.contains(pos):
                self.handle_tableau_click(col, pos)
                return
        
        # Check foundations
        for suit in range(4):
            found_rect = self.get_foundation_rect(suit)
            if found_rect.contains(pos):
                self.handle_foundation_click(suit)
                return
        
        # Check waste pile
        waste_rect = self.get_waste_rect()
        if waste_rect.contains(pos):
            if self.waste:
                self.selected_card = ('waste', 0, len(self.waste) - 1)
                self.calculate_valid_destinations()
            else:
                self.selected_card = None
                self.valid_destinations = []
            self.update()
            return
    
    def calculate_valid_destinations(self):
        """Calculate all valid destinations for the currently selected card."""
        self.valid_destinations = []
        
        if not self.selected_card:
            return
        
        pile_type, src_idx, card_idx = self.selected_card
        
        # Get the card to move
        if pile_type == 'tableau':
            card = self.tableau[src_idx][card_idx]
        elif pile_type == 'waste':
            card = self.waste[-1]
        else:
            return
        
        # Check all tableau columns
        for col in range(7):
            if pile_type == 'tableau' and col == src_idx:
                continue  # Skip source column
            if self.is_valid_tableau_move(card, col):
                self.valid_destinations.append(('tableau', col))
        
        # Check all foundations
        for suit in range(4):
            if self.is_valid_foundation_move(card, suit):
                self.valid_destinations.append(('foundation', suit))
    
    def flip_stock(self):
        self.save_state()
        """Flip 3 cards from stock to waste (or reset if stock empty)."""
        if not self.stock:
            self.stock = self.waste[::-1]
            self.waste = []
        else:
            for _ in range(3):
                if self.stock:
                    self.waste.append(self.stock.pop())
        self.selected_card = None
        self.valid_destinations = []
        self.moves += 1
        self.update_score()
        self.update()

    def keyPressEvent(self, event):

         if event.key() == Qt.Key.Key_Z:
             self.undo_move()

    def mouseDoubleClickEvent(self, event):
         pos = event.pos()

         # Check tableau cards
         for col in range(7):
             col_rect = self.get_tableau_rect(col)

             if col_rect.contains(pos):
                 self.auto_move_from_tableau(col, pos)
                 return

         # Check waste pile
         if self.get_waste_rect().contains(pos):
             self.auto_move_from_waste()

    def auto_move_from_waste(self):
         if not self.waste:
             return

         card = self.waste[-1]

         for suit in range(4):
             if self.is_valid_foundation_move(card, suit):
                 self.selected_card = (
                     'waste',
                     0,
                     len(self.waste) - 1
                 )

                 self.try_move_to_foundation(suit)
                 return
    
   

    def handle_tableau_click(self, col, pos):
        """Handle click on tableau column - simple: select card or move if valid destination."""
        
        x = self.PADDING + col * (self.CARD_WIDTH + 10)
        y = self.PADDING + self.CARD_HEIGHT + 20

        # EMPTY COLUMN CLICK
        if not self.tableau[col]:
            if (
                self.selected_card
                and ('tableau', col) in self.valid_destinations
            ):
                self.try_move_to_tableau(col)
            return

        # Find which card was clicked (from top to bottom)
        clicked_index = None

        for idx in reversed(range(len(self.tableau[col]))):
            card_y = y + idx * 40

            if (
                x <= pos.x() <= x + self.CARD_WIDTH
                and card_y <= pos.y() <= card_y + self.CARD_HEIGHT
            ):
                clicked_index = idx
                break
 
        if clicked_index is None:
            return

        # If a card is already selected and this is a valid destination, try moving
        if (
            self.selected_card
            and ('tableau', col) in self.valid_destinations
        ):
            self.try_move_to_tableau(col)
            return

        # Otherwise, just select this card
        self.selected_card = (
            'tableau',
            col,
            clicked_index
        )

        self.calculate_valid_destinations()
        self.update()

    def handle_foundation_click(self, suit):
        """Handle click on foundation."""
        if self.selected_card and ('foundation', suit) in self.valid_destinations:
            self.try_move_to_foundation(suit)
        self.selected_card = None
        self.valid_destinations = []
        self.update()
    
    def try_move_to_tableau(self, dest_col):    
        self.save_state()
        """Try to move selected card to tableau column."""
        if not self.selected_card:
            return
        
        pile_type, src_col, card_idx = self.selected_card
        
        if pile_type == 'tableau' and src_col == dest_col:
            self.selected_card = None
            self.update()
            return
        
        # Get source card
        if pile_type == 'tableau':
            card = self.tableau[src_col][card_idx]
        elif pile_type == 'waste':
            card = self.waste[-1]
        else:
            self.selected_card = None
            return

        # Check if move is valid
        if not self.is_valid_tableau_move(card, dest_col):
            self.selected_card = None
            self.update()
            return
        
        # Make the move
        if pile_type == 'tableau':
             moving_cards = self.tableau[src_col][card_idx:]
             moving_faces = self.tableau_facedown[src_col][card_idx:]

             self.tableau[src_col] = self.tableau[src_col][:card_idx]
             self.tableau_facedown[src_col] = (
                 self.tableau_facedown[src_col][:card_idx]
             )

             self.tableau[dest_col].extend(moving_cards)
             self.tableau_facedown[dest_col].extend(moving_faces)

        elif pile_type == 'waste':
             self.tableau[dest_col].append(self.waste.pop())
             self.tableau_facedown[dest_col].append(False)
        
        # Flip the top card of source column if it was face-down
        if pile_type == 'tableau' and self.tableau[src_col] and self.tableau_facedown[src_col]:
            if self.tableau_facedown[src_col][-1]:
                self.tableau_facedown[src_col][-1] = False
        
        self.selected_card = None
        self.valid_destinations = []
        self.moves += 1
        self.score += 5
        self.update_score()
        self.check_win()
        self.update()
    
    def try_move_to_foundation(self, suit):
        """Try to move selected card to foundation."""
        if not self.selected_card:
            return
        
        pile_type, src_idx, card_idx = self.selected_card
        
        # Get source card
        if pile_type == 'tableau':
            card = self.tableau[src_idx][-1]
        elif pile_type == 'waste':
            card = self.waste[-1]
        else:
            self.selected_card = None
            return
        
        # Check if valid move to foundation
        if not self.is_valid_foundation_move(card, suit):
            self.selected_card = None
            self.update()
            return
        
        # Make the move
        if pile_type == 'tableau':
            self.foundations[suit].append(self.tableau[src_idx].pop())
            self.tableau_facedown[src_idx].pop()
            # Flip the top card if face-down
            if self.tableau[src_idx] and self.tableau_facedown[src_idx]:
                if self.tableau_facedown[src_idx][-1]:
                    self.tableau_facedown[src_idx][-1] = False
        elif pile_type == 'waste':
            self.foundations[suit].append(self.waste.pop())
        
        self.selected_card = None
        self.valid_destinations = []
        self.moves += 1
        self.score += 10
        self.update_score()
        self.check_win()
        self.update()
    
    def is_valid_tableau_move(self, card, dest_col):
        """Check if card can be placed on tableau column."""
        if not self.tableau[dest_col]:
            # Empty column: only Kings allowed
            return card[0] == 'K'
        
        dest_card = self.tableau[dest_col][-1]
        rank_order = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        
        # Must be one rank lower
        if rank_order.index(card[0]) != rank_order.index(dest_card[0]) - 1:
            return False
        
        # Must be opposite color
        red_suits = ['♥', '♦']
        card_red = card[1] in red_suits
        dest_red = dest_card[1] in red_suits
        
        return card_red != dest_red
    
    def is_valid_foundation_move(self, card, suit):
        """Check if card can be placed on foundation."""
        rank_order = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        suits_list = ['♠', '♥', '♦', '♣']
        
        # Must be correct suit
        if card[1] != suits_list[suit]:
            return False
        
        # Must be next in sequence
        if not self.foundations[suit]:
            return card[0] == 'A'
        
        last_card = self.foundations[suit][-1]
        return rank_order.index(card[0]) == rank_order.index(last_card[0]) + 1
    
    def update_score(self):
        """Update the score display in parent window."""
        if hasattr(self.parent_window, 'solitaire_moves_label'):
            self.parent_window.solitaire_moves_label.setText(f"Moves: {self.moves}")
        if hasattr(self.parent_window, 'solitaire_score_label'):
            self.parent_window.solitaire_score_label.setText(f"Score: {self.score}")
    
    def check_win(self):
        """Check if all cards are in foundations (win condition)."""
        total_in_foundations = sum(len(f) for f in self.foundations)
        if total_in_foundations == 52:
            QMessageBox.information(
                self,
                "You Won!",
                f"🎉 Congratulations!\n\nMoves: {self.moves}\nScore: {self.score}"
            )
    
    # ========== DRAWING ==========
    
    def paintEvent(self, event):
        """Draw the solitaire game board."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw stock and waste
        self.draw_stock_pile(painter)
        self.draw_waste_pile(painter)
        
        # Draw foundations
        for suit in range(4):
            self.draw_foundation(painter, suit)
        
        # Draw tableau
        for col in range(7):
            self.draw_tableau_column(painter, col)
    
    def draw_card_back(self, painter, x, y):
        """Draw the back of a card (face-down)."""
        painter.setPen(QPen(QColor("#4a7c59"), 2))
        painter.setBrush(QBrush(QColor("#5a8c69")))
        painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)
        
        # Draw pattern on back
        painter.setPen(QPen(QColor("#3a6c59"), 1))
        for i in range(3):
            painter.drawLine(x + 10 + i * 20, y + 10, x + 10 + i * 20, y + self.CARD_HEIGHT - 10)
        for i in range(3):
            painter.drawLine(x + 10, y + 10 + i * 30, x + self.CARD_WIDTH - 10, y + 10 + i * 30)
    
    def draw_card(self, painter, x, y, rank, suit, is_empty=False, is_selected=False, minimal=False):
        """Draw a single card with suit-specific colors."""
        if is_empty:
            # Draw empty slot
            painter.setPen(QPen(QColor("#4a4a4a"), 2))
            painter.setBrush(QBrush(QColor("#2a2a2a")))
            painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)
        elif minimal:
            # Draw minimal version showing just rank and suit (for cards in cascade)
            suit_colors = {
                '♠': "#1a1a2e",
                '♥': "#ff4444",
                '♦': "#ff9900",
                '♣': "#2d5a2d"
            }
            text_color = suit_colors.get(suit, "#000000")
            
            painter.setPen(QPen(QColor(text_color), 1))
            painter.setBrush(QBrush(QColor("#f0f0f0")))
            # Draw a smaller area showing just the card info
            painter.drawRoundedRect(x, y, self.CARD_WIDTH, 35, 3, 3)
            
            painter.setPen(QPen(QColor(text_color)))
            font = QFont("Arial", 8, QFont.Weight.Bold)
            painter.setFont(font)
            text = f"{rank} {suit}"
            painter.drawText(x, y, self.CARD_WIDTH, 35,
                           Qt.AlignmentFlag.AlignCenter, text)
        else:
            # Draw full card with rank and suit
            suit_colors = {
                '♠': "#1a1a2e",
                '♥': "#ff4444",
                '♦': "#ff9900",
                '♣': "#2d5a2d"
            }
            text_color = suit_colors.get(suit, "#000000")
            
            painter.setPen(QPen(QColor("white"), 2))
            painter.setBrush(QBrush(QColor("#f0f0f0")))
            painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)
            
            # Draw rank and suit with suit-specific color
            painter.setPen(QPen(QColor(text_color)))
            font = QFont("Arial", 10, QFont.Weight.Bold)
            painter.setFont(font)
            text = f"{rank}\n{suit}"
            painter.drawText(
                x, y,
                self.CARD_WIDTH, self.CARD_HEIGHT,
                Qt.AlignmentFlag.AlignCenter,
                text
            )
            
            # Highlight if selected
            if is_selected:
                painter.setPen(QPen(QColor("#ffd23f"), 3))
                painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
                painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)


    def auto_move_from_tableau(self, col, pos):

         x = self.PADDING + col * (self.CARD_WIDTH + 10)
         y = self.PADDING + self.CARD_HEIGHT + 20

         clicked_index = None

         for idx in reversed(range(len(self.tableau[col]))):
             card_y = y + idx * 40

             if (
                 x <= pos.x() <= x + self.CARD_WIDTH
                 and card_y <= pos.y() <= card_y + self.CARD_HEIGHT
             ):
                 clicked_index = idx
                 break

         if clicked_index is None:
             return

         if self.tableau_facedown[col][clicked_index]:
             return

         # Only top card may go to foundation
         if clicked_index != len(self.tableau[col]) - 1:
             return

         card = self.tableau[col][-1]

         for suit in range(4):
             if self.is_valid_foundation_move(card, suit):
                 self.selected_card = (
                     'tableau',
                     col,
                     clicked_index
                 )

                 self.try_move_to_foundation(suit)
                 return
    
    def draw_stock_pile(self, painter):
        """Draw stock pile."""
        x, y = self.PADDING, self.PADDING
        if self.stock:
            painter.setPen(QPen(QColor("#4a7c59"), 2))
            painter.setBrush(QBrush(QColor("#5a8c69")))
            painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)
            painter.setPen(QPen(QColor("white")))
            painter.drawText(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 
                           Qt.AlignmentFlag.AlignCenter, "Stock")
        else:
            self.draw_card(painter, x, y, "", "", is_empty=True)
    
    def draw_waste_pile(self, painter):
        """Draw waste pile."""
        x, y = self.PADDING + self.CARD_WIDTH + 10, self.PADDING
        if self.waste:
            card = self.waste[-1]
            is_selected = self.selected_card == ('waste', 0, len(self.waste) - 1)
            self.draw_card(painter, x, y, card[0], card[1], is_selected=is_selected)
        else:
            self.draw_card(painter, x, y, "", "", is_empty=True)

    def save_state(self):
         self.move_history.append({
             'tableau': copy.deepcopy(self.tableau),
             'tableau_facedown': copy.deepcopy(self.tableau_facedown),
             'foundations': copy.deepcopy(self.foundations),
             'stock': copy.deepcopy(self.stock),
             'waste': copy.deepcopy(self.waste),
             'moves': self.moves,
             'score': self.score
         })

    def undo_move(self):
         if not self.move_history:
             return

         state = self.move_history.pop()

         self.tableau = state['tableau']
         self.tableau_facedown = state['tableau_facedown']
         self.foundations = state['foundations']
         self.stock = state['stock']
         self.waste = state['waste']
         self.moves = state['moves']
         self.score = state['score']

         self.selected_card = None
         self.valid_destinations = []

         self.update_score()
         self.update()
    
    def draw_foundation(self, painter, suit):
        """Draw foundation pile."""
        suits_list = ['♠', '♥', '♦', '♣']
        x = self.width() - self.PADDING - (4 - suit) * (self.CARD_WIDTH + 10)
        y = self.PADDING
        
        # Highlight if this is a valid destination
        if ('foundation', suit) in self.valid_destinations:
            painter.setPen(QPen(QColor("#00ff00"), 4))
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.drawRoundedRect(x - 3, y - 3, self.CARD_WIDTH + 6, 
                                   self.CARD_HEIGHT + 6, 8, 8)
        
        if self.foundations[suit]:
            card = self.foundations[suit][-1]
            self.draw_card(painter, x, y, card[0], card[1])
        else:
            # Draw empty foundation with suit
            painter.setPen(QPen(QColor("#4a4a4a"), 2, Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(QColor("#2a2a2a")))
            painter.drawRoundedRect(x, y, self.CARD_WIDTH, self.CARD_HEIGHT, 5, 5)
            painter.setPen(QPen(QColor("#888888")))
            painter.setFont(QFont("Arial", 16))
            painter.drawText(x, y, self.CARD_WIDTH, self.CARD_HEIGHT,
                           Qt.AlignmentFlag.AlignCenter, suits_list[suit])
    
    def draw_tableau_column(self, painter, col):
        """Draw a tableau column - face-down cards hidden, face-up cards show rank/suit."""
        x = self.PADDING + col * (self.CARD_WIDTH + 10)
        y = self.PADDING + self.CARD_HEIGHT + 20
        
        # Highlight if this is a valid destination
        if ('tableau', col) in self.valid_destinations:
            painter.setPen(QPen(QColor("#00ff00"), 4))
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.drawRoundedRect(x - 3, y - 3, self.CARD_WIDTH + 6, 
                                   min(self.CARD_HEIGHT + 6, 400), 8, 8)
        
        if not self.tableau[col]:
            # Empty column
            self.draw_card(painter, x, y, "", "", is_empty=True)
        else:
            # Draw all cards in column
            for idx, card in enumerate(self.tableau[col]):
                card_y = y + idx * 40
                is_selected = False

                if self.selected_card:
                     pile_type, s_col, s_idx = self.selected_card

                     if (
                         pile_type == 'tableau'
                         and s_col == col
                         and idx >= s_idx
                     ):
                         is_selected = True

                is_face_up = not self.tableau_facedown[col][idx]
                
                if is_face_up:
                    # Show the card - full for top, minimal for others
                    is_top = (idx == len(self.tableau[col]) - 1)
                    self.draw_card(painter, x, card_y, card[0], card[1], 
                                 is_selected=is_selected, minimal=not is_top)
                else:
                    # Draw face-down card (back of card)
                    self.draw_card_back(painter, x, card_y)
    
    # ========== HELPER RECTS ==========
    
    def get_stock_rect(self):
        """Get bounding rect of stock pile."""
        return QRect(
            self.PADDING, self.PADDING,
            self.CARD_WIDTH, self.CARD_HEIGHT
        )
    
    def get_waste_rect(self):
        """Get bounding rect of waste pile."""
        return QRect(
            self.PADDING + self.CARD_WIDTH + 10, self.PADDING,
            self.CARD_WIDTH, self.CARD_HEIGHT
        )
    
    def get_foundation_rect(self, suit):
        """Get bounding rect of foundation pile."""
        x = self.width() - self.PADDING - (4 - suit) * (self.CARD_WIDTH + 10)
        return QRect(
            x, self.PADDING,
            self.CARD_WIDTH, self.CARD_HEIGHT
        )
    
    def get_tableau_rect(self, col):
        """Get bounding rect of tableau column."""
        x = self.PADDING + col * (self.CARD_WIDTH + 10)
        y = self.PADDING + self.CARD_HEIGHT + 20
        return QRect(
            x, y,
            self.CARD_WIDTH, self.height() - y - self.PADDING
        )

# ==================== RUN APP ====================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DeskMate()
    window.show()
    sys.exit(app.exec())
