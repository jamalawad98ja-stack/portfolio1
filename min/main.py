import sys
import json
import sqlite3
import random
import csv
import webbrowser
from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from PyQt6.QtCharts import *


# ===========================
# قاعدة البيانات المتقدمة
# ===========================
class PremiumDatabase:
    def __init__(self):
        self.conn = sqlite3.connect('premium_system.db', check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                registration_id TEXT,
                phone TEXT,
                department TEXT,
                skills TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team_name TEXT NOT NULL UNIQUE,
                leader_id INTEGER,
                members TEXT,
                project_title TEXT,
                category TEXT,
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (leader_id) REFERENCES participants (id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT,
                description TEXT,
                start_date TEXT,
                end_date TEXT,
                max_participants INTEGER,
                judges TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'upcoming'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER,
                participant_id INTEGER,
                team_id INTEGER,
                rank INTEGER,
                points INTEGER,
                notes TEXT,
                judge_name TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (event_id) REFERENCES events (id),
                FOREIGN KEY (participant_id) REFERENCES participants (id),
                FOREIGN KEY (team_id) REFERENCES teams (id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'admin',
                full_name TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        cursor = self.conn.cursor()
        for query in queries:
            cursor.execute(query)
        self.conn.commit()
    
    # المشاركون
    def add_participant(self, data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO participants (name, email, registration_id, phone, department, skills)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['name'], data['email'], data['id'], data['phone'], 
              data.get('department', ''), data.get('skills', '')))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_participants(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM participants ORDER BY created_at DESC')
        return cursor.fetchall()
    
    def delete_participant(self, participant_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM participants WHERE id = ?', (participant_id,))
        self.conn.commit()
    
    # الفرق
    def add_team(self, data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO teams (team_name, leader_id, members, project_title, category, description)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['team_name'], data.get('leader_id'), 
              json.dumps(data.get('members', [])), data.get('project_title', ''),
              data.get('category', ''), data.get('description', '')))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_teams(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM teams ORDER BY created_at DESC')
        return cursor.fetchall()
    
    # الفعاليات
    def add_event(self, data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO events (name, type, description, start_date, end_date, max_participants, judges)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (data['name'], data.get('type'), data.get('description'),
              data.get('start_date'), data.get('end_date'),
              data.get('max_participants'), json.dumps(data.get('judges', []))))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_events(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM events ORDER BY start_date')
        return cursor.fetchall()
    
    # النتائج
    def add_result(self, data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO results (event_id, participant_id, team_id, rank, points, notes, judge_name)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (data['event_id'], data.get('participant_id'), data.get('team_id'),
              data['rank'], data['points'], data.get('notes', ''), data.get('judge_name', '')))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_results(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT r.*, p.name as participant_name, t.team_name, e.name as event_name
            FROM results r
            LEFT JOIN participants p ON r.participant_id = p.id
            LEFT JOIN teams t ON r.team_id = t.id
            LEFT JOIN events e ON r.event_id = e.id
            ORDER BY r.created_at DESC
        ''')
        return cursor.fetchall()
    
    # الإحصائيات
    def get_statistics(self):
        cursor = self.conn.cursor()
        stats = {}
        
        # عدد المشاركين
        cursor.execute('SELECT COUNT(*) FROM participants')
        stats['total_participants'] = cursor.fetchone()[0]
        
        # عدد الفرق
        cursor.execute('SELECT COUNT(*) FROM teams')
        stats['total_teams'] = cursor.fetchone()[0]
        
        # عدد الفعاليات
        cursor.execute('SELECT COUNT(*) FROM events')
        stats['total_events'] = cursor.fetchone()[0]
        
        # عدد النتائج
        cursor.execute('SELECT COUNT(*) FROM results')
        stats['total_results'] = cursor.fetchone()[0]
        
        # أعلى النقاط
        cursor.execute('''
            SELECT p.name, SUM(r.points) as total_points
            FROM results r
            JOIN participants p ON r.participant_id = p.id
            GROUP BY r.participant_id
            ORDER BY total_points DESC
            LIMIT 1
        ''')
        top_result = cursor.fetchone()
        stats['top_scorer'] = top_result[0] if top_result else None
        stats['top_score'] = top_result[1] if top_result else 0
        
        return stats

# ===========================
# تهيئة قاعدة البيانات
# ===========================
db = PremiumDatabase()

# ===========================
# الألوان الفخمة المتطورة
# ===========================
PREMIUM_COLORS = {
    # ألوان أساسية فخمة
    "navy": "#0A1929",
    "royal_blue": "#1565C0",
    "gold": "#C9A961",
    "platinum": "#E5E4E2",
    "charcoal": "#2D3436",
    
    # خلفيات
    "bg_dark": "#0A1929",
    "bg_card": "#132F4C",
    "bg_light": "#1A2C42",
    "bg_success": "#0F3D2E",
    "bg_warning": "#3D2F0F",
    "bg_danger": "#3D1A1A",
    
    # نصوص
    "text_white": "#FFFFFF",
    "text_gold": "#C9A961",
    "text_light": "#B0BEC5",
    "text_dim": "#7B8794",
    
    # حالات
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "info": "#3B82F6",
    "purple": "#8B5CF6",
    
    # تدرجات
    "gradient_primary": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0A1929, stop:1 #1565C0)",
    "gradient_gold": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #C9A961, stop:1 #F4E4BA)",
    "gradient_card": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #132F4C, stop:1 #0F2338)",
    "gradient_success": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #10B981)",
    "gradient_danger": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #DC2626, stop:1 #EF4444)",
}

# ===========================
# بطاقة إحصائية فخمة مع Glassmorphism
# ===========================
class PremiumStatCard(QFrame):
    def __init__(self, title, value, icon, gradient_start, gradient_end, parent=None):
        super().__init__(parent)
        self.gradient_start = gradient_start
        self.gradient_end = gradient_end
        self.setFixedSize(280, 160)
        self.setup_ui(title, value, icon)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
    def setup_ui(self, title, value, icon):
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        
        top_layout = QHBoxLayout()
        
        icon_frame = QFrame()
        icon_frame.setFixedSize(56, 56)
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_gold']};
                border-radius: 14px;
            }}
        """)
        
        icon_layout = QVBoxLayout()
        icon_frame.setLayout(icon_layout)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 26))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(f"color: {PREMIUM_COLORS['navy']};")
        icon_layout.addWidget(icon_label)
        
        top_layout.addWidget(icon_frame)
        top_layout.addStretch()
        
        layout.addLayout(top_layout)
        layout.addSpacing(8)
        
        self.value_label = QLabel(str(value))
        self.value_label.setFont(QFont("Segoe UI", 40, QFont.Weight.Bold))
        self.value_label.setStyleSheet(f"""
            color: {PREMIUM_COLORS['text_white']};
            background: transparent;
        """)
        layout.addWidget(self.value_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        title_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']}; background: transparent;")
        layout.addWidget(title_label)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(self.gradient_start))
        gradient.setColorAt(1, QColor(self.gradient_end))
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 16, 16)
        painter.fillPath(path, QBrush(gradient))
        
        pen = QPen(QColor(PREMIUM_COLORS['gold']))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 16, 16)
    
    def update_value(self, new_value):
        self.value_label.setText(str(new_value))
    
    def enterEvent(self, event):
        self.animate_hover(True)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self.animate_hover(False)
        super().leaveEvent(event)
    
    def animate_hover(self, entering):
        self.anim = QPropertyAnimation(self, b"geometry")
        self.anim.setDuration(200)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        current = self.geometry()
        if entering:
            new_rect = current.adjusted(-4, -4, 4, 4)
        else:
            new_rect = current.adjusted(4, 4, -4, -4)
        
        self.anim.setEndValue(new_rect)
        self.anim.start()

# ===========================
# زر فخم
# ===========================
class PremiumButton(QPushButton):
    def __init__(self, text, icon="", style="primary", parent=None):
        super().__init__(text, parent)
        if icon:
            self.setText(f"{icon}  {text}")
        
        self.setMinimumHeight(48)
        self.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        styles = {
            "primary": f"""
                QPushButton {{
                    background: {PREMIUM_COLORS['gradient_gold']};
                    color: {PREMIUM_COLORS['navy']};
                    border: none;
                    border-radius: 10px;
                    padding: 14px 28px;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #D4AF6A, stop:1 #F5E5C5);
                }}
                QPushButton:pressed {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #B89850, stop:1 #E0D0A5);
                }}
            """,
            "secondary": f"""
                QPushButton {{
                    background-color: {PREMIUM_COLORS['bg_card']};
                    color: {PREMIUM_COLORS['text_white']};
                    border: 2px solid {PREMIUM_COLORS['gold']};
                    border-radius: 10px;
                    padding: 14px 28px;
                }}
                QPushButton:hover {{
                    background-color: {PREMIUM_COLORS['bg_light']};
                    border-color: #D4AF6A;
                }}
            """,
            "success": f"""
                QPushButton {{
                    background-color: {PREMIUM_COLORS['success']};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 14px 28px;
                }}
                QPushButton:hover {{
                    background-color: #0EA472;
                }}
            """,
            "danger": f"""
                QPushButton {{
                    background-color: {PREMIUM_COLORS['danger']};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 14px 28px;
                }}
                QPushButton:hover {{
                    background-color: #DC2626;
                }}
            """,
            "info": f"""
                QPushButton {{
                    background-color: {PREMIUM_COLORS['info']};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 14px 28px;
                }}
                QPushButton:hover {{
                    background-color: #2563EB;
                }}
            """
        }
        
        self.setStyleSheet(styles.get(style, styles["primary"]))
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

# ===========================
# حقل إدخال فخم
# ===========================
class PremiumInput(QLineEdit):
    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(48)
        self.setFont(QFont("Segoe UI", 11))
        
        self.setStyleSheet(f"""
            QLineEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px 16px;
                color: {PREMIUM_COLORS['text_white']};
                selection-background-color: {PREMIUM_COLORS['gold']};
            }}
            QLineEdit:focus {{
                border: 2px solid {PREMIUM_COLORS['gold']};
                background-color: {PREMIUM_COLORS['bg_light']};
            }}
            QLineEdit::placeholder {{
                color: {PREMIUM_COLORS['text_dim']};
            }}
        """)

# ===========================
# Combo فخم
# ===========================
class PremiumCombo(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(48)
        self.setFont(QFont("Segoe UI", 11))
        
        self.setStyleSheet(f"""
            QComboBox {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px 16px;
                color: {PREMIUM_COLORS['text_white']};
            }}
            QComboBox:focus {{
                border: 2px solid {PREMIUM_COLORS['gold']};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 12px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid {PREMIUM_COLORS['gold']};
            }}
            QComboBox QAbstractItemView {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                selection-background-color: {PREMIUM_COLORS['royal_blue']};
                selection-color: white;
                color: {PREMIUM_COLORS['text_white']};
            }}
        """)

# ===========================
# إشعار فخم
# ===========================
class PremiumNotification(QWidget):
    def __init__(self, message, type_="success", parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        layout = QHBoxLayout()
        self.setLayout(layout)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        
        colors = {
            "success": (PREMIUM_COLORS['success'], "✓"),
            "error": (PREMIUM_COLORS['danger'], "✕"),
            "warning": (PREMIUM_COLORS['warning'], "⚠"),
            "info": (PREMIUM_COLORS['royal_blue'], "ℹ")
        }
        
        color, icon = colors.get(type_, colors["success"])
        
        icon_frame = QFrame()
        icon_frame.setFixedSize(40, 40)
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 20);
                border-radius: 20px;
            }}
        """)
        
        icon_layout = QVBoxLayout()
        icon_frame.setLayout(icon_layout)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        icon_label.setStyleSheet("color: white;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)
        
        layout.addWidget(icon_frame)
        
        msg_label = QLabel(message)
        msg_label.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        msg_label.setStyleSheet("color: white;")
        layout.addWidget(msg_label)
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {color};
                border-radius: 12px;
                border: 2px solid rgba(255, 255, 255, 30);
            }}
        """)
        
        self.adjustSize()
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)
        
        self.fade_in()
        QTimer.singleShot(3500, self.fade_out)
    
    def fade_in(self):
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(250)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.start()
    
    def fade_out(self):
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(400)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.finished.connect(self.close)
        self.animation.start()

# ===========================
# نموذج فخم للمشاريع
# ===========================
class ProjectCard(QFrame):
    def __init__(self, project_data, parent=None):
        super().__init__(parent)
        self.project_data = project_data
        self.setup_ui()
    
    def setup_ui(self):
        self.setFixedHeight(200)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.setContentsMargins(24, 24, 24, 24)
        
        title_layout = QHBoxLayout()
        
        title = QLabel(self.project_data['title'])
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        
        category_badge = QLabel(self.project_data['category'])
        category_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        category_badge.setStyleSheet(f"""
            QLabel {{
                background-color: {PREMIUM_COLORS['purple']};
                color: white;
                padding: 4px 12px;
                border-radius: 12px;
            }}
        """)
        title_layout.addWidget(category_badge)
        
        layout.addLayout(title_layout)
        layout.addSpacing(8)
        
        description = QLabel(self.project_data['description'])
        description.setFont(QFont("Segoe UI", 11))
        description.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
        description.setWordWrap(True)
        layout.addWidget(description)
        
        layout.addSpacing(16)
        
        footer = QHBoxLayout()
        
        team_label = QLabel(f"👥 {self.project_data['team']}")
        team_label.setFont(QFont("Segoe UI", 10))
        team_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
        footer.addWidget(team_label)
        
        footer.addStretch()
        
        score_label = QLabel(f"🏆 {self.project_data['score']}/100")
        score_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        score_label.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        footer.addWidget(score_label)
        
        layout.addLayout(footer)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(PREMIUM_COLORS['bg_card']))
        gradient.setColorAt(1, QColor(PREMIUM_COLORS['bg_light']))
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 12, 12)
        painter.fillPath(path, QBrush(gradient))
        
        pen = QPen(QColor(PREMIUM_COLORS['gold']))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 12, 12)

# ===========================
# النافذة الرئيسية الفخمة المتطورة
# ===========================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎓 نظام إدارة معرض المشاريع الطلابية - النسخة العالمية")
        self.setGeometry(80, 80, 1600, 950)
        
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {PREMIUM_COLORS['bg_dark']};
            }}
        """)
        
        self.stacked = QStackedWidget()
        self.setCentralWidget(self.stacked)
        
        self.login_page = QWidget()
        self.main_page = QWidget()
        
        self.setup_login()
        self.setup_main()
        
        self.stacked.addWidget(self.login_page)
        self.stacked.addWidget(self.main_page)
        
        self.stacked.setCurrentWidget(self.login_page)
        
        self.notifications = []
        
        self.show()
    
    def show_notification(self, message, type_="success"):
        notif = PremiumNotification(message, type_, self)
        x = self.width() - notif.width() - 30
        y = 30 + len(self.notifications) * 80
        notif.move(x, y)
        notif.show()
        self.notifications.append(notif)
        QTimer.singleShot(4000, lambda: self.notifications.remove(notif) if notif in self.notifications else None)
    
    # ===========================
    # صفحة تسجيل دخول فخمة محسّنة
    # ===========================
    def setup_login(self):
        self.login_page.setStyleSheet(f"""
            QWidget {{
                background: {PREMIUM_COLORS['gradient_primary']};
            }}
        """)
        
        main_layout = QHBoxLayout()
        self.login_page.setLayout(main_layout)
        
        left_side = QWidget()
        left_layout = QVBoxLayout()
        left_side.setLayout(left_layout)
        left_layout.setContentsMargins(80, 60, 60, 60)
        
        big_logo = QLabel("🚀")
        big_logo.setFont(QFont("Segoe UI", 120))
        big_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(big_logo)
        
        welcome_title = QLabel("مرحباً بك في")
        welcome_title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        welcome_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        welcome_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(welcome_title)
        
        system_title = QLabel("نظام المعارض العالمي")
        system_title.setFont(QFont("Segoe UI", 36, QFont.Weight.Bold))
        system_title.setStyleSheet(f"""
            color: {PREMIUM_COLORS['gold']};
            letter-spacing: 2px;
        """)
        system_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(system_title)
        
        left_layout.addSpacing(30)
        
        features = [
            "✓  نظام ذكي لإدارة المشاريع",
            "✓  تحليل إحصائي متقدم",
            "✓  تقارير تفاعلية فورية",
            "✓  إدارة متعددة اللغات",
            "✓  دعم التقنيات الحديثة"
        ]
        
        for feature in features:
            f_label = QLabel(feature)
            f_label.setFont(QFont("Segoe UI", 13))
            f_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']}; padding: 8px;")
            left_layout.addWidget(f_label)
        
        left_layout.addStretch()
        
        version = QLabel("الإصدار العالمي v3.0\n© 2024 جميع الحقوق محفوظة")
        version.setFont(QFont("Segoe UI", 10))
        version.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(version)
        
        main_layout.addWidget(left_side, 1)
        
        right_side = QWidget()
        right_layout = QVBoxLayout()
        right_side.setLayout(right_layout)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        container = QFrame()
        container.setFixedWidth(480)
        container.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {PREMIUM_COLORS['bg_card']}, 
                    stop:1 {PREMIUM_COLORS['bg_light']});
                border-radius: 24px;
                border: 3px solid {PREMIUM_COLORS['gold']};
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setXOffset(0)
        shadow.setYOffset(20)
        shadow.setColor(QColor(0, 0, 0, 120))
        container.setGraphicsEffect(shadow)
        
        c_layout = QVBoxLayout()
        container.setLayout(c_layout)
        c_layout.setContentsMargins(50, 50, 50, 50)
        c_layout.setSpacing(24)
        
        login_icon = QFrame()
        login_icon.setFixedSize(80, 80)
        login_icon.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_gold']};
                border-radius: 40px;
                border: 4px solid rgba(255, 255, 255, 30);
            }}
        """)
        
        icon_layout = QVBoxLayout()
        login_icon.setLayout(icon_layout)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        lock_icon = QLabel("🔐")
        lock_icon.setFont(QFont("Segoe UI", 36))
        lock_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(lock_icon)
        
        icon_h = QHBoxLayout()
        icon_h.addStretch()
        icon_h.addWidget(login_icon)
        icon_h.addStretch()
        c_layout.addLayout(icon_h)
        
        login_title = QLabel("تسجيل الدخول")
        login_title.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        login_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        c_layout.addWidget(login_title)
        
        login_subtitle = QLabel("أدخل بياناتك للوصول إلى النظام العالمي")
        login_subtitle.setFont(QFont("Segoe UI", 11))
        login_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
        c_layout.addWidget(login_subtitle)
        
        c_layout.addSpacing(16)
        
        email_container = QFrame()
        email_container.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 5);
                border-radius: 12px;
                border: 2px solid {PREMIUM_COLORS['bg_light']};
            }}
        """)
        email_layout = QHBoxLayout()
        email_container.setLayout(email_layout)
        email_layout.setContentsMargins(16, 8, 16, 8)
        email_layout.setSpacing(12)
        
        email_icon = QLabel("👑")
        email_icon.setFont(QFont("Segoe UI", 20))
        email_layout.addWidget(email_icon)
        
        email_v_layout = QVBoxLayout()
        email_v_layout.setSpacing(2)
        
        email_label = QLabel("اسم المستخدم")
        email_label.setFont(QFont("Segoe UI", 9))
        email_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
        email_v_layout.addWidget(email_label)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("أدخل اسم المستخدم")
        self.email_input.setFont(QFont("Segoe UI", 11))
        self.email_input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                border: none;
                color: {PREMIUM_COLORS['text_white']};
                padding: 4px;
            }}
            QLineEdit::placeholder {{
                color: {PREMIUM_COLORS['text_dim']};
            }}
        """)
        email_v_layout.addWidget(self.email_input)
        
        email_layout.addLayout(email_v_layout, 1)
        
        c_layout.addWidget(email_container)
        
        pass_container = QFrame()
        pass_container.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 5);
                border-radius: 12px;
                border: 2px solid {PREMIUM_COLORS['bg_light']};
            }}
        """)
        pass_layout = QHBoxLayout()
        pass_container.setLayout(pass_layout)
        pass_layout.setContentsMargins(16, 8, 16, 8)
        pass_layout.setSpacing(12)
        
        pass_icon = QLabel("🔑")
        pass_icon.setFont(QFont("Segoe UI", 20))
        pass_layout.addWidget(pass_icon)
        
        pass_v_layout = QVBoxLayout()
        pass_v_layout.setSpacing(2)
        
        pass_label = QLabel("كلمة المرور")
        pass_label.setFont(QFont("Segoe UI", 9))
        pass_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
        pass_v_layout.addWidget(pass_label)
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("أدخل كلمة المرور")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setFont(QFont("Segoe UI", 11))
        self.pass_input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                border: none;
                color: {PREMIUM_COLORS['text_white']};
                padding: 4px;
            }}
            QLineEdit::placeholder {{
                color: {PREMIUM_COLORS['text_dim']};
            }}
        """)
        pass_v_layout.addWidget(self.pass_input)
        
        pass_layout.addLayout(pass_v_layout, 1)
        
        c_layout.addWidget(pass_container)
        
        c_layout.addSpacing(8)
        
        login_btn = PremiumButton("🚀  دخول إلى النظام العالمي", "", "primary")
        login_btn.setMinimumHeight(56)
        login_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        login_btn.clicked.connect(self.login_action)
        c_layout.addWidget(login_btn)
        
        right_layout.addWidget(container)
        
        main_layout.addWidget(right_side, 1)
    
    def login_action(self):
        if not self.email_input.text().strip() or not self.pass_input.text().strip():
            self.show_notification("الرجاء إدخال جميع الحقول", "error")
            return
        
        self.stacked.setCurrentWidget(self.main_page)
        self.show_notification("مرحباً بك في النظام العالمي", "success")
        self.update_dashboard()
    
    # ===========================
    # الصفحة الرئيسية المتطورة
    # ===========================
    def setup_main(self):
        self.main_page.setStyleSheet(f"background-color: {PREMIUM_COLORS['bg_dark']};")
        
        layout = QVBoxLayout()
        self.main_page.setLayout(layout)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        header = self.create_premium_header()
        layout.addWidget(header)
        
        content = QHBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)
        
        sidebar = self.create_premium_sidebar()
        content.addWidget(sidebar)
        
        self.display_area = QWidget()
        self.display_area.setStyleSheet(f"background-color: {PREMIUM_COLORS['bg_dark']};")
        self.display_layout = QVBoxLayout()
        self.display_area.setLayout(self.display_layout)
        self.display_layout.setContentsMargins(32, 32, 32, 32)
        self.display_layout.setSpacing(28)
        
        scroll = QScrollArea()
        scroll.setWidget(self.display_area)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background: transparent;
            }}
            QScrollBar:vertical {{
                background-color: {PREMIUM_COLORS['bg_card']};
                width: 12px;
                border-radius: 6px;
                margin: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: {PREMIUM_COLORS['gradient_gold']};
                border-radius: 6px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #D4AF6A, stop:1 #F5E5C5);
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        content.addWidget(scroll, 1)
        
        layout.addLayout(content, 1)
        
        self.show_dashboard()
    
    def create_premium_header(self):
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border-bottom: 2px solid {PREMIUM_COLORS['gold']};
            }}
        """)
        
        layout = QHBoxLayout()
        header.setLayout(layout)
        layout.setContentsMargins(32, 0, 32, 0)
        
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(16)
        
        logo_frame = QFrame()
        logo_frame.setFixedSize(50, 50)
        logo_frame.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_gold']};
                border-radius: 25px;
            }}
        """)
        
        logo_l = QVBoxLayout()
        logo_frame.setLayout(logo_l)
        logo_l.setContentsMargins(0, 0, 0, 0)
        
        logo = QLabel("🚀")
        logo.setFont(QFont("Segoe UI", 24))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_l.addWidget(logo)
        
        logo_layout.addWidget(logo_frame)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        title = QLabel("نظام إدارة المعارض العالمي")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        title_layout.addWidget(title)
        
        subtitle = QLabel("الإصدار العالمي - Professional Edition")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        title_layout.addWidget(subtitle)
        
        logo_layout.addLayout(title_layout)
        
        layout.addLayout(logo_layout)
        layout.addStretch()
        
        date_time = QLabel(datetime.now().strftime(" %Y/%m/%d  |   %H:%M"))
        date_time.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        date_time.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
        layout.addWidget(date_time)
        
        timer = QTimer(self)
        timer.timeout.connect(lambda: date_time.setText(datetime.now().strftime(" %Y/%m/%d  |   %H:%M")))
        timer.start(30000)
        
        logout_btn = PremiumButton("🚪 خروج", "", "danger")
        logout_btn.setFixedWidth(120)
        logout_btn.clicked.connect(lambda: self.stacked.setCurrentWidget(self.login_page))
        layout.addWidget(logout_btn)
        
        return header
    
    def create_premium_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(300)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border-right: 2px solid {PREMIUM_COLORS['gold']};
            }}
        """)
        
        layout = QVBoxLayout()
        sidebar.setLayout(layout)
        layout.setContentsMargins(20, 28, 20, 28)
        layout.setSpacing(10)
        
        menu_title = QLabel("لوحة التحكم العالمية")
        menu_title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        menu_title.setStyleSheet(f"color: {PREMIUM_COLORS['gold']}; padding: 8px;")
        layout.addWidget(menu_title)
        
        layout.addSpacing(8)
        
        nav_items = [
            ("📊", "لوحة التحكم", self.show_dashboard),
            ("👨‍💼", "المشاركون", self.show_participants),
            ("👥", "الفرق والمشاريع", self.show_teams),
            ("📅", "الفعاليات", self.show_events),
            ("🏆", "النتائج", self.show_results_entry),
            ("📈", "التصنيفات", self.show_final_results),
            ("📊", "الإحصائيات", self.show_statistics),
            ("🎨", "المعرض", self.show_gallery),
            ("💾", "النسخ الاحتياطي", self.save_data),
            ("⚙️", "الإعدادات", self.show_settings),
        ]
        
        for icon, text, func in nav_items:
            btn = QPushButton(f"{icon}  {text}")
            btn.setFixedHeight(50)
            btn.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {PREMIUM_COLORS['text_white']};
                    border: none;
                    border-radius: 10px;
                    padding: 14px 18px;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background: {PREMIUM_COLORS['bg_light']};
                    color: {PREMIUM_COLORS['gold']};
                }}
                QPushButton:pressed {{
                    background: {PREMIUM_COLORS['royal_blue']};
                }}
            """)
            btn.clicked.connect(func)
            layout.addWidget(btn)
        
        layout.addStretch()
        
        footer = QLabel("Global Exhibition System v3.0\nجميع الحقوق محفوظة © 2024")
        footer.setFont(QFont("Segoe UI", 9))
        footer.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']}; padding: 12px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)
        
        return sidebar
    
    def clear_display(self):
        while self.display_layout.count():
            item = self.display_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    # ===========================
    # لوحة التحكم المتطورة
    # ===========================
    def show_dashboard(self):
        self.clear_display()
        
        header_layout = QHBoxLayout()
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(6)
        
        title = QLabel("مرحباً بك في لوحة التحكم العالمية")
        title.setFont(QFont("Segoe UI", 34, QFont.Weight.Bold))
        title.setStyleSheet(f"""
            color: {PREMIUM_COLORS['text_white']};
            letter-spacing: 1px;
        """)
        title_layout.addWidget(title)
        
        subtitle = QLabel("إدارة شاملة ومتقدمة للمعارض والمشاريع الطلابية")
        subtitle.setFont(QFont("Segoe UI", 13))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
        title_layout.addWidget(subtitle)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        date_frame = QFrame()
        date_frame.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 12px;
                padding: 16px;
            }}
        """)
        
        date_layout = QVBoxLayout()
        date_frame.setLayout(date_layout)
        date_layout.setSpacing(4)
        
        day = QLabel(datetime.now().strftime("%d"))
        day.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        day.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        day.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_layout.addWidget(day)
        
        month_year = QLabel(datetime.now().strftime("%B\n%Y"))
        month_year.setFont(QFont("Segoe UI", 10))
        month_year.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
        month_year.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_layout.addWidget(month_year)
        
        header_layout.addWidget(date_frame)
        
        self.display_layout.addLayout(header_layout)
        self.display_layout.addSpacing(24)
        
        stats = db.get_statistics()
        
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        self.card1 = PremiumStatCard(
            "المشاركون",
            stats['total_participants'],
            "👨‍💼",
            "#0F2338",
            "#1A3A5C"
        )
        
        self.card2 = PremiumStatCard(
            "الفرق والمشاريع",
            stats['total_teams'],
            "👥",
            "#1565C0",
            "#1E88E5"
        )
        
        self.card3 = PremiumStatCard(
            "الفعاليات",
            stats['total_events'],
            "📅",
            "#059669",
            "#10B981"
        )
        
        self.card4 = PremiumStatCard(
            "النتائج",
            stats['total_results'],
            "🏆",
            "#C9A961",
            "#E0C080"
        )
        
        cards_layout.addWidget(self.card1)
        cards_layout.addWidget(self.card2)
        cards_layout.addWidget(self.card3)
        cards_layout.addWidget(self.card4)
        
        self.display_layout.addLayout(cards_layout)
        self.display_layout.addSpacing(24)
        
        row_layout = QHBoxLayout()
        row_layout.setSpacing(20)
        
        quick_section = QFrame()
        quick_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow1 = QGraphicsDropShadowEffect()
        shadow1.setBlurRadius(20)
        shadow1.setXOffset(0)
        shadow1.setYOffset(6)
        shadow1.setColor(QColor(0, 0, 0, 60))
        quick_section.setGraphicsEffect(shadow1)
        
        q_layout = QVBoxLayout()
        quick_section.setLayout(q_layout)
        q_layout.setContentsMargins(28, 28, 28, 28)
        q_layout.setSpacing(20)
        
        q_header = QHBoxLayout()
        
        q_title = QLabel("⚡ إجراءات سريعة")
        q_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        q_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        q_header.addWidget(q_title)
        
        q_header.addStretch()
        
        q_badge = QLabel("5 خيارات")
        q_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        q_badge.setStyleSheet(f"""
            QLabel {{
                background-color: {PREMIUM_COLORS['gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 6px 12px;
                border-radius: 10px;
            }}
        """)
        q_header.addWidget(q_badge)
        
        q_layout.addLayout(q_header)
        
        actions = [
            ("➕", "إضافة مشارك", "أضف مشارك جديد للمعرض", self.show_participants, "#10B981"),
            ("➕", "تسجيل فريق", "سجل فريق ومشروع جديد", self.show_teams, "#3B82F6"),
            ("➕", "إنشاء فعالية", "أنشئ فعالية أو مسابقة", self.show_events, "#8B5CF6"),
            ("➕", "تسجيل نتيجة", "سجل نتائج المسابقات", self.show_results_entry, "#EF4444"),
            ("📊", "تقرير سريع", "إنشاء تقرير إحصائي", self.show_statistics, "#C9A961"),
        ]
        
        for icon, title, desc, func, color in actions:
            action_btn = QFrame()
            action_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            action_btn.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(255, 255, 255, 5);
                    border: 2px solid {PREMIUM_COLORS['bg_light']};
                    border-radius: 12px;
                    padding: 16px;
                }}
                QFrame:hover {{
                    background-color: rgba(255, 255, 255, 10);
                    border: 2px solid {color};
                }}
            """)
            
            btn_layout = QHBoxLayout()
            action_btn.setLayout(btn_layout)
            btn_layout.setSpacing(16)
            
            icon_frame = QFrame()
            icon_frame.setFixedSize(48, 48)
            icon_frame.setStyleSheet(f"""
                QFrame {{
                    background-color: {color};
                    border-radius: 24px;
                }}
            """)
            
            icon_layout = QVBoxLayout()
            icon_frame.setLayout(icon_layout)
            icon_layout.setContentsMargins(0, 0, 0, 0)
            
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI", 20))
            icon_label.setStyleSheet("color: white;")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_layout.addWidget(icon_label)
            
            btn_layout.addWidget(icon_frame)
            
            text_layout = QVBoxLayout()
            text_layout.setSpacing(4)
            
            title_label = QLabel(title)
            title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            title_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
            text_layout.addWidget(title_label)
            
            desc_label = QLabel(desc)
            desc_label.setFont(QFont("Segoe UI", 9))
            desc_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
            text_layout.addWidget(desc_label)
            
            btn_layout.addLayout(text_layout, 1)
            
            arrow_label = QLabel("→")
            arrow_label.setFont(QFont("Segoe UI", 18))
            arrow_label.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
            btn_layout.addWidget(arrow_label)
            
            action_btn.mousePressEvent = lambda e, f=func: f()
            
            q_layout.addWidget(action_btn)
        
        row_layout.addWidget(quick_section, 1)
        
        stats_section = QFrame()
        stats_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow2 = QGraphicsDropShadowEffect()
        shadow2.setBlurRadius(20)
        shadow2.setXOffset(0)
        shadow2.setYOffset(6)
        shadow2.setColor(QColor(0, 0, 0, 60))
        stats_section.setGraphicsEffect(shadow2)
        
        s_layout = QVBoxLayout()
        stats_section.setLayout(s_layout)
        s_layout.setContentsMargins(28, 28, 28, 28)
        s_layout.setSpacing(20)
        
        s_header = QHBoxLayout()
        
        s_title = QLabel("📊 نظرة عامة")
        s_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        s_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        s_header.addWidget(s_title)
        
        s_header.addStretch()
        
        refresh_btn = QPushButton("🔄")
        refresh_btn.setFixedSize(32, 32)
        refresh_btn.setFont(QFont("Segoe UI", 14))
        refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {PREMIUM_COLORS['gold']};
                border: none;
                border-radius: 16px;
                color: {PREMIUM_COLORS['navy']};
            }}
            QPushButton:hover {{
                background-color: {PREMIUM_COLORS['platinum']};
            }}
        """)
        refresh_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        refresh_btn.clicked.connect(self.update_dashboard)
        s_header.addWidget(refresh_btn)
        
        s_layout.addLayout(s_header)
        
        stats_items = [
            ("إجمالي المشاركات", stats['total_participants'] + stats['total_teams'], "👥", "#3B82F6"),
            ("نسبة الإكمال", f"{min(100, stats['total_results'] * 20)}%", "📈", "#10B981"),
            ("الفعاليات النشطة", stats['total_events'], "🎯", "#8B5CF6"),
            ("أعلى نقاط", stats['top_score'], "🏆", "#C9A961"),
        ]
        
        for label_text, value, icon, color in stats_items:
            stat_item = QFrame()
            stat_item.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(255, 255, 255, 5);
                    border-left: 4px solid {color};
                    border-radius: 8px;
                    padding: 16px;
                }}
            """)
            
            item_layout = QHBoxLayout()
            stat_item.setLayout(item_layout)
            item_layout.setSpacing(12)
            
            stat_icon = QLabel(icon)
            stat_icon.setFont(QFont("Segoe UI", 24))
            item_layout.addWidget(stat_icon)
            
            text_v = QVBoxLayout()
            text_v.setSpacing(2)
            
            label = QLabel(label_text)
            label.setFont(QFont("Segoe UI", 10))
            label.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
            text_v.addWidget(label)
            
            value_label = QLabel(str(value))
            value_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
            value_label.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
            text_v.addWidget(value_label)
            
            item_layout.addLayout(text_v, 1)
            
            s_layout.addWidget(stat_item)
        
        s_layout.addStretch()
        
        advanced_btn = PremiumButton("📊  إحصائيات متقدمة", "", "secondary")
        advanced_btn.clicked.connect(self.show_statistics)
        s_layout.addWidget(advanced_btn)
        
        row_layout.addWidget(stats_section, 1)
        
        self.display_layout.addLayout(row_layout)
        
        projects_section = QFrame()
        projects_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow3 = QGraphicsDropShadowEffect()
        shadow3.setBlurRadius(20)
        shadow3.setXOffset(0)
        shadow3.setYOffset(6)
        shadow3.setColor(QColor(0, 0, 0, 60))
        projects_section.setGraphicsEffect(shadow3)
        
        p_layout = QVBoxLayout()
        projects_section.setLayout(p_layout)
        p_layout.setContentsMargins(28, 28, 28, 28)
        p_layout.setSpacing(20)
        
        p_title = QLabel("🏆 أفضل المشاريع")
        p_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        p_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        p_layout.addWidget(p_title)
        
        projects_grid = QGridLayout()
        
        sample_projects = [
            {
                'title': 'نظام الذكاء الاصطناعي للتعليم',
                'description': 'منصة تعليمية ذكية تستخدم تقنيات الذكاء الاصطناعي لتخصيص التعليم',
                'team': 'فريق الابتكار',
                'category': 'تكنولوجيا التعليم',
                'score': 98
            },
            {
                'title': 'روبوت الإسعافات الأولية',
                'description': 'روبوت قادر على تقديم الإسعافات الأولية في حالات الطوارئ',
                'team': 'مهندسو المستقبل',
                'category': 'الروبوتات',
                'score': 95
            },
            {
                'title': 'تطبيق الزراعة الذكية',
                'description': 'تطبيق لمراقبة وتحسين إنتاجية المحاصيل باستخدام IoT',
                'team': 'المزارعين الذكيين',
                'category': 'الزراعة الذكية',
                'score': 92
            },
            {
                'title': 'منصة التجارة الإلكترونية',
                'description': 'نظام متكامل لإدارة المتاجر الإلكترونية مع تحليل البيانات',
                'team': 'مطورو الويب',
                'category': 'تطوير الويب',
                'score': 90
            }
        ]
        
        for i, project in enumerate(sample_projects):
            card = ProjectCard(project)
            projects_grid.addWidget(card, i // 2, i % 2)
        
        p_layout.addLayout(projects_grid)
        
        self.display_layout.addWidget(projects_section)
        
        self.display_layout.addStretch()
    
    def update_dashboard(self):
        stats = db.get_statistics()
        if hasattr(self, 'card1'):
            self.card1.update_value(stats['total_participants'])
            self.card2.update_value(stats['total_teams'])
            self.card3.update_value(stats['total_events'])
            self.card4.update_value(stats['total_results'])
    
    # ===========================
    # صفحة المشاركون الكاملة
    # ===========================
    def show_participants(self):
        self.clear_display()
        
        title = QLabel("👨‍💼  إدارة المشاركون")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("إدارة شاملة للمشاركين في المعارض والمسابقات")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(10)
        
        form_section = QFrame()
        form_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        form_section.setGraphicsEffect(shadow)
        
        form_layout = QVBoxLayout()
        form_section.setLayout(form_layout)
        form_layout.setContentsMargins(32, 32, 32, 32)
        form_layout.setSpacing(20)
        
        form_title = QLabel("➕  تسجيل مشارك جديد")
        form_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        form_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        form_layout.addWidget(form_title)
        
        fields = QGridLayout()
        fields.setSpacing(16)
        
        fields.addWidget(QLabel("الاسم الكامل *"), 0, 0)
        self.p_name = PremiumInput("أدخل الاسم الكامل")
        fields.addWidget(self.p_name, 1, 0)
        
        fields.addWidget(QLabel("البريد الإلكتروني"), 0, 1)
        self.p_email = PremiumInput("example@university.edu")
        fields.addWidget(self.p_email, 1, 1)
        
        fields.addWidget(QLabel("رقم التسجيل"), 2, 0)
        self.p_id = PremiumInput("أدخل رقم التسجيل")
        fields.addWidget(self.p_id, 3, 0)
        
        fields.addWidget(QLabel("رقم الهاتف"), 2, 1)
        self.p_phone = PremiumInput("05xxxxxxxx")
        fields.addWidget(self.p_phone, 3, 1)
        
        fields.addWidget(QLabel("القسم/التخصص"), 4, 0)
        self.p_dept = PremiumInput("علوم الحاسب - الذكاء الاصطناعي")
        fields.addWidget(self.p_dept, 5, 0)
        
        fields.addWidget(QLabel("المهارات"), 4, 1)
        self.p_skills = PremiumInput("برمجة، تصميم، قيادة")
        fields.addWidget(self.p_skills, 5, 1)
        
        form_layout.addLayout(fields)
        
        btns = QHBoxLayout()
        btns.setSpacing(16)
        
        save_btn = PremiumButton("✓  حفظ المشارك", "", "success")
        save_btn.setMinimumHeight(52)
        save_btn.clicked.connect(self.save_participant_db)
        btns.addWidget(save_btn)
        
        clear_btn = PremiumButton("✕  مسح الحقول", "", "secondary")
        clear_btn.setMinimumHeight(52)
        clear_btn.clicked.connect(self.clear_participant_form)
        btns.addWidget(clear_btn)
        
        import_btn = PremiumButton("📁  استيراد من ملف", "", "info")
        import_btn.setMinimumHeight(52)
        import_btn.clicked.connect(self.import_participants)
        btns.addWidget(import_btn)
        
        btns.addStretch()
        
        form_layout.addLayout(btns)
        
        self.display_layout.addWidget(form_section)
        self.display_layout.addSpacing(24)
        
        table_section = QFrame()
        table_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        t_shadow = QGraphicsDropShadowEffect()
        t_shadow.setBlurRadius(20)
        t_shadow.setXOffset(0)
        t_shadow.setYOffset(6)
        t_shadow.setColor(QColor(0, 0, 0, 60))
        table_section.setGraphicsEffect(t_shadow)
        
        t_layout = QVBoxLayout()
        table_section.setLayout(t_layout)
        t_layout.setContentsMargins(32, 32, 32, 32)
        t_layout.setSpacing(20)
        
        t_header = QHBoxLayout()
        
        t_title = QLabel("📋  قائمة المشاركون")
        t_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        t_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        t_header.addWidget(t_title)
        
        t_header.addStretch()
        
        export_btn = PremiumButton("📤  تصدير البيانات", "", "primary")
        export_btn.clicked.connect(self.export_participants)
        t_header.addWidget(export_btn)
        
        t_layout.addLayout(t_header)
        
        self.p_table = QTableWidget()
        self.p_table.setColumnCount(8)
        self.p_table.setHorizontalHeaderLabels(["الاسم", "البريد", "التسجيل", "الهاتف", "القسم", "المهارات", "التاريخ", "إجراءات"])
        self.p_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.p_table.setAlternatingRowColors(True)
        self.p_table.verticalHeader().setVisible(False)
        self.p_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
            QTableWidget::item:alternate {{
                background-color: {PREMIUM_COLORS['bg_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {PREMIUM_COLORS['royal_blue']};
            }}
        """)
        
        self.update_participants_table()
        t_layout.addWidget(self.p_table)
        
        self.display_layout.addWidget(table_section)
    
    def save_participant_db(self):
        name = self.p_name.text().strip()
        if not name:
            self.show_notification("الرجاء إدخال اسم المشارك", "error")
            return
        
        participant_data = {
            'name': name,
            'email': self.p_email.text().strip(),
            'id': self.p_id.text().strip(),
            'phone': self.p_phone.text().strip(),
            'department': self.p_dept.text().strip(),
            'skills': self.p_skills.text().strip()
        }
        
        try:
            db.add_participant(participant_data)
            self.show_notification(f"✓  تم إضافة المشارك: {name}", "success")
            self.clear_participant_form()
            self.update_participants_table()
            self.update_dashboard()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def clear_participant_form(self):
        self.p_name.clear()
        self.p_email.clear()
        self.p_id.clear()
        self.p_phone.clear()
        self.p_dept.clear()
        self.p_skills.clear()
    
    def update_participants_table(self):
        participants = db.get_participants()
        self.p_table.setRowCount(len(participants))
        
        for i, participant in enumerate(participants):
            self.p_table.setItem(i, 0, QTableWidgetItem(participant[1]))  # الاسم
            self.p_table.setItem(i, 1, QTableWidgetItem(participant[2] if participant[2] else "—"))  # البريد
            self.p_table.setItem(i, 2, QTableWidgetItem(participant[3] if participant[3] else "—"))  # التسجيل
            self.p_table.setItem(i, 3, QTableWidgetItem(participant[4] if participant[4] else "—"))  # الهاتف
            self.p_table.setItem(i, 4, QTableWidgetItem(participant[5] if participant[5] else "—"))  # القسم
            self.p_table.setItem(i, 5, QTableWidgetItem(participant[6] if participant[6] else "—"))  # المهارات
            self.p_table.setItem(i, 6, QTableWidgetItem(participant[7]))  # التاريخ
            
            btn_layout = QHBoxLayout()
            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            
            edit_btn = PremiumButton("✏️", "", "info")
            edit_btn.setFixedWidth(60)
            edit_btn.clicked.connect(lambda _, idx=participant[0]: self.edit_participant(idx))
            
            del_btn = PremiumButton("🗑", "", "danger")
            del_btn.setFixedWidth(60)
            del_btn.clicked.connect(lambda _, idx=participant[0]: self.delete_participant_db(idx))
            
            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(del_btn)
            
            self.p_table.setCellWidget(i, 7, btn_widget)
    
    def delete_participant_db(self, participant_id):
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            "هل تريد حذف هذا المشارك؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.delete_participant(participant_id)
                self.show_notification("تم حذف المشارك بنجاح", "warning")
                self.update_participants_table()
                self.update_dashboard()
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def edit_participant(self, participant_id):
        self.show_notification("ميزة التعديل قيد التطوير", "info")
    
    def import_participants(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "استيراد المشاركين",
            "",
            "CSV Files (*.csv);;JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            if filename.endswith('.csv'):
                self.import_csv_participants(filename)
            elif filename.endswith('.json'):
                self.import_json_participants(filename)
    
    def export_participants(self):
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "تصدير المشاركين",
            f"participants_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "CSV Files (*.csv)"
        )
        
        if filename:
            try:
                participants = db.get_participants()
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['الاسم', 'البريد', 'رقم التسجيل', 'الهاتف', 'القسم', 'المهارات', 'التاريخ'])
                    for p in participants:
                        writer.writerow([p[1], p[2], p[3], p[4], p[5], p[6], p[7]])
                self.show_notification("✓  تم تصدير البيانات بنجاح", "success")
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    # ===========================
    # صفحة الفرق والمشاريع الكاملة
    # ===========================
    def show_teams(self):
        self.clear_display()
        
        title = QLabel("👥  إدارة الفرق والمشاريع")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("إدارة فرق العمل والمشاريع المشاركة في المعرض")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        # أقسام الفرق
        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 10px;
                background: {PREMIUM_COLORS['bg_card']};
                margin-top: 10px;
            }}
            QTabBar::tab {{
                background: {PREMIUM_COLORS['bg_light']};
                color: {PREMIUM_COLORS['text_white']};
                padding: 12px 24px;
                margin-right: 4px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
            QTabBar::tab:selected {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                font-weight: bold;
            }}
            QTabBar::tab:hover {{
                background: {PREMIUM_COLORS['royal_blue']};
            }}
        """)
        
        # تبويب تسجيل فريق جديد
        register_tab = QWidget()
        register_layout = QVBoxLayout()
        register_tab.setLayout(register_layout)
        
        register_form = QFrame()
        register_form.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        form_shadow = QGraphicsDropShadowEffect()
        form_shadow.setBlurRadius(20)
        form_shadow.setXOffset(0)
        form_shadow.setYOffset(6)
        form_shadow.setColor(QColor(0, 0, 0, 60))
        register_form.setGraphicsEffect(form_shadow)
        
        form_layout = QVBoxLayout()
        register_form.setLayout(form_layout)
        form_layout.setContentsMargins(32, 32, 32, 32)
        form_layout.setSpacing(20)
        
        form_title = QLabel("➕  تسجيل فريق جديد")
        form_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        form_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        form_layout.addWidget(form_title)
        
        fields = QGridLayout()
        fields.setSpacing(16)
        
        fields.addWidget(QLabel("اسم الفريق *"), 0, 0)
        self.team_name = PremiumInput("أدخل اسم الفريق")
        fields.addWidget(self.team_name, 1, 0)
        
        fields.addWidget(QLabel("اسم المشروع *"), 0, 1)
        self.project_title = PremiumInput("أدخل عنوان المشروع")
        fields.addWidget(self.project_title, 1, 1)
        
        fields.addWidget(QLabel("فئة المشروع"), 2, 0)
        self.project_category = PremiumCombo()
        self.project_category.addItems(["تكنولوجيا", "هندسة", "طب", "تعليم", "ريادة أعمال", "فنون", "أخرى"])
        fields.addWidget(self.project_category, 3, 0)
        
        fields.addWidget(QLabel("قائد الفريق"), 2, 1)
        self.team_leader = PremiumCombo()
        participants = db.get_participants()
        for p in participants:
            self.team_leader.addItem(p[1], p[0])
        fields.addWidget(self.team_leader, 3, 1)
        
        fields.addWidget(QLabel("وصف المشروع"), 4, 0, 1, 2)
        self.project_desc = QTextEdit()
        self.project_desc.setPlaceholderText("أدخل وصفاً مفصلاً للمشروع...")
        self.project_desc.setMaximumHeight(120)
        self.project_desc.setStyleSheet(f"""
            QTextEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                font-size: 11px;
            }}
            QTextEdit:focus {{
                border: 2px solid {PREMIUM_COLORS['gold']};
            }}
        """)
        fields.addWidget(self.project_desc, 5, 0, 1, 2)
        
        form_layout.addLayout(fields)
        
        btns = QHBoxLayout()
        btns.setSpacing(16)
        
        save_btn = PremiumButton("✓  حفظ الفريق", "", "success")
        save_btn.setMinimumHeight(52)
        save_btn.clicked.connect(self.save_team)
        btns.addWidget(save_btn)
        
        clear_btn = PremiumButton("✕  مسح الحقول", "", "secondary")
        clear_btn.setMinimumHeight(52)
        clear_btn.clicked.connect(self.clear_team_form)
        btns.addWidget(clear_btn)
        
        btns.addStretch()
        
        form_layout.addLayout(btns)
        
        register_layout.addWidget(register_form)
        register_layout.addStretch()
        
        # تبويب عرض الفرق
        teams_tab = QWidget()
        teams_layout = QVBoxLayout()
        teams_tab.setLayout(teams_layout)
        
        teams_table = QFrame()
        teams_table.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        table_shadow = QGraphicsDropShadowEffect()
        table_shadow.setBlurRadius(20)
        table_shadow.setXOffset(0)
        table_shadow.setYOffset(6)
        table_shadow.setColor(QColor(0, 0, 0, 60))
        teams_table.setGraphicsEffect(table_shadow)
        
        table_layout = QVBoxLayout()
        teams_table.setLayout(table_layout)
        table_layout.setContentsMargins(32, 32, 32, 32)
        table_layout.setSpacing(20)
        
        table_title = QLabel("📋  قائمة الفرق والمشاريع")
        table_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        table_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        table_layout.addWidget(table_title)
        
        self.teams_table = QTableWidget()
        self.teams_table.setColumnCount(6)
        self.teams_table.setHorizontalHeaderLabels(["اسم الفريق", "المشروع", "الفئة", "القائد", "التاريخ", "إجراءات"])
        self.teams_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.teams_table.setAlternatingRowColors(True)
        self.teams_table.verticalHeader().setVisible(False)
        self.teams_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
            QTableWidget::item:alternate {{
                background-color: {PREMIUM_COLORS['bg_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {PREMIUM_COLORS['royal_blue']};
            }}
        """)
        
        self.update_teams_table()
        table_layout.addWidget(self.teams_table)
        
        teams_layout.addWidget(teams_table)
        
        tabs.addTab(register_tab, "➕ تسجيل جديد")
        tabs.addTab(teams_tab, "📋 قائمة الفرق")
        
        self.display_layout.addWidget(tabs)
    
    def save_team(self):
        team_name = self.team_name.text().strip()
        project_title = self.project_title.text().strip()
        
        if not team_name or not project_title:
            self.show_notification("الرجاء إدخال اسم الفريق وعنوان المشروع", "error")
            return
        
        team_data = {
            'team_name': team_name,
            'project_title': project_title,
            'category': self.project_category.currentText(),
            'leader_id': self.team_leader.currentData() if self.team_leader.currentIndex() >= 0 else None,
            'description': self.project_desc.toPlainText().strip(),
            'members': []
        }
        
        try:
            db.add_team(team_data)
            self.show_notification(f"✓  تم تسجيل الفريق: {team_name}", "success")
            self.clear_team_form()
            self.update_teams_table()
            self.update_dashboard()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def clear_team_form(self):
        self.team_name.clear()
        self.project_title.clear()
        self.project_desc.clear()
    
    def update_teams_table(self):
        teams = db.get_teams()
        self.teams_table.setRowCount(len(teams))
        
        for i, team in enumerate(teams):
            self.teams_table.setItem(i, 0, QTableWidgetItem(team[1]))  # اسم الفريق
            self.teams_table.setItem(i, 1, QTableWidgetItem(team[4] if team[4] else "—"))  # المشروع
            self.teams_table.setItem(i, 2, QTableWidgetItem(team[5] if team[5] else "—"))  # الفئة
            self.teams_table.setItem(i, 3, QTableWidgetItem(str(team[2]) if team[2] else "—"))  # القائد
            self.teams_table.setItem(i, 4, QTableWidgetItem(team[7]))  # التاريخ
            
            btn_layout = QHBoxLayout()
            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            
            view_btn = PremiumButton("👁️", "", "info")
            view_btn.setFixedWidth(60)
            view_btn.clicked.connect(lambda _, idx=team[0]: self.view_team_details(idx))
            
            del_btn = PremiumButton("🗑", "", "danger")
            del_btn.setFixedWidth(60)
            del_btn.clicked.connect(lambda _, idx=team[0]: self.delete_team(idx))
            
            btn_layout.addWidget(view_btn)
            btn_layout.addWidget(del_btn)
            
            self.teams_table.setCellWidget(i, 5, btn_widget)
    
    def view_team_details(self, team_id):
        self.show_notification(f"عرض تفاصيل الفريق #{team_id}", "info")
    
    def delete_team(self, team_id):
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            "هل تريد حذف هذا الفريق؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                cursor = db.conn.cursor()
                cursor.execute('DELETE FROM teams WHERE id = ?', (team_id,))
                db.conn.commit()
                self.show_notification("تم حذف الفريق بنجاح", "warning")
                self.update_teams_table()
                self.update_dashboard()
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    # ===========================
    # صفحة الفعاليات الكاملة
    # ===========================
    def show_events(self):
        self.clear_display()
        
        title = QLabel("📅  إدارة الفعاليات والمسابقات")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("تنظيم وإدارة الفعاليات والمسابقات في المعرض")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        events_section = QFrame()
        events_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        events_section.setGraphicsEffect(shadow)
        
        events_layout = QVBoxLayout()
        events_section.setLayout(events_layout)
        events_layout.setContentsMargins(32, 32, 32, 32)
        events_layout.setSpacing(24)
        
        events_header = QHBoxLayout()
        
        events_title = QLabel("🗓️  جدول الفعاليات")
        events_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        events_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        events_header.addWidget(events_title)
        
        events_header.addStretch()
        
        new_event_btn = PremiumButton("➕  فعالية جديدة", "", "success")
        new_event_btn.clicked.connect(self.create_new_event)
        events_header.addWidget(new_event_btn)
        
        events_layout.addLayout(events_header)
        
        # جدول الفعاليات
        self.events_table = QTableWidget()
        self.events_table.setColumnCount(6)
        self.events_table.setHorizontalHeaderLabels(["اسم الفعالية", "النوع", "تاريخ البداية", "تاريخ النهاية", "الحالة", "إجراءات"])
        self.events_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.events_table.setAlternatingRowColors(True)
        self.events_table.verticalHeader().setVisible(False)
        self.events_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
            QTableWidget::item:alternate {{
                background-color: {PREMIUM_COLORS['bg_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {PREMIUM_COLORS['royal_blue']};
            }}
        """)
        
        self.update_events_table()
        events_layout.addWidget(self.events_table)
        
        self.display_layout.addWidget(events_section)
    
    def create_new_event(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("إنشاء فعالية جديدة")
        dialog.setFixedSize(600, 500)
        dialog.setStyleSheet(f"""
            QDialog {{
                background-color: {PREMIUM_COLORS['bg_dark']};
            }}
        """)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        form = QFrame()
        form.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        form_layout = QVBoxLayout()
        form.setLayout(form_layout)
        form_layout.setContentsMargins(24, 24, 24, 24)
        form_layout.setSpacing(16)
        
        title = QLabel("إنشاء فعالية جديدة")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        form_layout.addWidget(title)
        
        fields = QGridLayout()
        fields.setSpacing(12)
        
        fields.addWidget(QLabel("اسم الفعالية *"), 0, 0)
        event_name = PremiumInput("أدخل اسم الفعالية")
        fields.addWidget(event_name, 1, 0)
        
        fields.addWidget(QLabel("نوع الفعالية"), 0, 1)
        event_type = PremiumCombo()
        event_type.addItems(["مسابقة", "ورشة عمل", "محاضرة", "معرض", "تكريم", "أخرى"])
        fields.addWidget(event_type, 1, 1)
        
        fields.addWidget(QLabel("تاريخ البداية"), 2, 0)
        start_date = QDateEdit()
        start_date.setDate(QDate.currentDate())
        start_date.setCalendarPopup(True)
        start_date.setStyleSheet(f"""
            QDateEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
            }}
        """)
        fields.addWidget(start_date, 3, 0)
        
        fields.addWidget(QLabel("تاريخ النهاية"), 2, 1)
        end_date = QDateEdit()
        end_date.setDate(QDate.currentDate().addDays(1))
        end_date.setCalendarPopup(True)
        end_date.setStyleSheet(f"""
            QDateEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
            }}
        """)
        fields.addWidget(end_date, 3, 1)
        
        fields.addWidget(QLabel("الوصف"), 4, 0, 1, 2)
        description = QTextEdit()
        description.setPlaceholderText("أدخل وصفاً للفعالية...")
        description.setMaximumHeight(100)
        description.setStyleSheet(f"""
            QTextEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
            }}
        """)
        fields.addWidget(description, 5, 0, 1, 2)
        
        form_layout.addLayout(fields)
        
        btns = QHBoxLayout()
        btns.setSpacing(16)
        
        save_btn = PremiumButton("✓  حفظ", "", "success")
        save_btn.clicked.connect(lambda: self.save_event(
            event_name.text(),
            event_type.currentText(),
            start_date.date().toString("yyyy-MM-dd"),
            end_date.date().toString("yyyy-MM-dd"),
            description.toPlainText(),
            dialog
        ))
        btns.addWidget(save_btn)
        
        cancel_btn = PremiumButton("✕  إلغاء", "", "secondary")
        cancel_btn.clicked.connect(dialog.close)
        btns.addWidget(cancel_btn)
        
        btns.addStretch()
        
        form_layout.addLayout(btns)
        
        layout.addWidget(form)
        
        dialog.exec()
    
    def save_event(self, name, type_, start_date, end_date, description, dialog):
        if not name:
            self.show_notification("الرجاء إدخال اسم الفعالية", "error")
            return
        
        event_data = {
            'name': name,
            'type': type_,
            'description': description,
            'start_date': start_date,
            'end_date': end_date,
            'max_participants': 100,
            'judges': []
        }
        
        try:
            db.add_event(event_data)
            self.show_notification(f"✓  تم إنشاء الفعالية: {name}", "success")
            self.update_events_table()
            self.update_dashboard()
            dialog.close()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def update_events_table(self):
        events = db.get_events()
        self.events_table.setRowCount(len(events))
        
        for i, event in enumerate(events):
            self.events_table.setItem(i, 0, QTableWidgetItem(event[1]))  # الاسم
            self.events_table.setItem(i, 1, QTableWidgetItem(event[2] if event[2] else "—"))  # النوع
            self.events_table.setItem(i, 2, QTableWidgetItem(event[4] if event[4] else "—"))  # تاريخ البداية
            self.events_table.setItem(i, 3, QTableWidgetItem(event[5] if event[5] else "—"))  # تاريخ النهاية
            self.events_table.setItem(i, 4, QTableWidgetItem(event[9] if event[9] else "—"))  # الحالة
            
            btn_layout = QHBoxLayout()
            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            
            view_btn = PremiumButton("👁️", "", "info")
            view_btn.setFixedWidth(60)
            view_btn.clicked.connect(lambda _, idx=event[0]: self.view_event_details(idx))
            
            del_btn = PremiumButton("🗑", "", "danger")
            del_btn.setFixedWidth(60)
            del_btn.clicked.connect(lambda _, idx=event[0]: self.delete_event(idx))
            
            btn_layout.addWidget(view_btn)
            btn_layout.addWidget(del_btn)
            
            self.events_table.setCellWidget(i, 5, btn_widget)
    
    def view_event_details(self, event_id):
        self.show_notification(f"عرض تفاصيل الفعالية #{event_id}", "info")
    
    def delete_event(self, event_id):
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            "هل تريد حذف هذه الفعالية؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                cursor = db.conn.cursor()
                cursor.execute('DELETE FROM events WHERE id = ?', (event_id,))
                db.conn.commit()
                self.show_notification("تم حذف الفعالية بنجاح", "warning")
                self.update_events_table()
                self.update_dashboard()
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    # ===========================
    # صفحة إدخال النتائج الكاملة
    # ===========================
    def show_results_entry(self):
        self.clear_display()
        
        title = QLabel("🏆  إدخال وتقييم النتائج")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("تسجيل وتقييم نتائج المشاركين والفرق في المسابقات")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        results_section = QFrame()
        results_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        results_section.setGraphicsEffect(shadow)
        
        results_layout = QVBoxLayout()
        results_section.setLayout(results_layout)
        results_layout.setContentsMargins(32, 32, 32, 32)
        results_layout.setSpacing(24)
        
        results_header = QHBoxLayout()
        
        results_title = QLabel("📝  تسجيل نتيجة جديدة")
        results_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        results_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        results_header.addWidget(results_title)
        
        results_header.addStretch()
        
        results_layout.addLayout(results_header)
        
        form = QGridLayout()
        form.setSpacing(16)
        
        form.addWidget(QLabel("الفعالية *"), 0, 0)
        self.result_event = PremiumCombo()
        events = db.get_events()
        for event in events:
            self.result_event.addItem(event[1], event[0])
        form.addWidget(self.result_event, 1, 0)
        
        form.addWidget(QLabel("نوع المشارك"), 0, 1)
        self.result_type = PremiumCombo()
        self.result_type.addItems(["مشارك فرد", "فريق"])
        self.result_type.currentTextChanged.connect(self.on_result_type_changed)
        form.addWidget(self.result_type, 1, 1)
        
        form.addWidget(QLabel("المشارك/الفريق *"), 2, 0)
        self.result_participant = PremiumCombo()
        participants = db.get_participants()
        for p in participants:
            self.result_participant.addItem(p[1], ('participant', p[0]))
        form.addWidget(self.result_participant, 3, 0)
        
        form.addWidget(QLabel("الترتيب *"), 2, 1)
        self.result_rank = PremiumCombo()
        self.result_rank.addItems(["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"])
        form.addWidget(self.result_rank, 3, 1)
        
        form.addWidget(QLabel("النقاط *"), 4, 0)
        self.result_points = PremiumInput("أدخل عدد النقاط")
        self.result_points.setText("0")
        form.addWidget(self.result_points, 5, 0)
        
        form.addWidget(QLabel("اسم الحكم"), 4, 1)
        self.result_judge = PremiumInput("أدخل اسم الحكم")
        form.addWidget(self.result_judge, 5, 1)
        
        form.addWidget(QLabel("ملاحظات"), 6, 0, 1, 2)
        self.result_notes = QTextEdit()
        self.result_notes.setPlaceholderText("أدخل ملاحظات حول النتيجة...")
        self.result_notes.setMaximumHeight(100)
        self.result_notes.setStyleSheet(f"""
            QTextEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
            }}
        """)
        form.addWidget(self.result_notes, 7, 0, 1, 2)
        
        results_layout.addLayout(form)
        
        btns = QHBoxLayout()
        btns.setSpacing(16)
        
        save_btn = PremiumButton("✓  حفظ النتيجة", "", "success")
        save_btn.setMinimumHeight(52)
        save_btn.clicked.connect(self.save_result)
        btns.addWidget(save_btn)
        
        clear_btn = PremiumButton("✕  مسح الحقول", "", "secondary")
        clear_btn.setMinimumHeight(52)
        clear_btn.clicked.connect(self.clear_result_form)
        btns.addWidget(clear_btn)
        
        btns.addStretch()
        
        results_layout.addLayout(btns)
        
        self.display_layout.addWidget(results_section)
        self.display_layout.addSpacing(24)
        
        table_section = QFrame()
        table_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        t_shadow = QGraphicsDropShadowEffect()
        t_shadow.setBlurRadius(20)
        t_shadow.setXOffset(0)
        t_shadow.setYOffset(6)
        t_shadow.setColor(QColor(0, 0, 0, 60))
        table_section.setGraphicsEffect(t_shadow)
        
        t_layout = QVBoxLayout()
        table_section.setLayout(t_layout)
        t_layout.setContentsMargins(32, 32, 32, 32)
        t_layout.setSpacing(20)
        
        t_title = QLabel("📋  سجل النتائج")
        t_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        t_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        t_layout.addWidget(t_title)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(8)
        self.results_table.setHorizontalHeaderLabels(["الفعالية", "المشارك/الفريق", "الترتيب", "النقاط", "الحكم", "الملاحظات", "التاريخ", "إجراءات"])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
            QTableWidget::item:alternate {{
                background-color: {PREMIUM_COLORS['bg_light']};
            }}
            QTableWidget::item:selected {{
                background-color: {PREMIUM_COLORS['royal_blue']};
            }}
        """)
        
        self.update_results_table()
        t_layout.addWidget(self.results_table)
        
        self.display_layout.addWidget(table_section)
    
    def on_result_type_changed(self, text):
        self.result_participant.clear()
        
        if text == "مشارك فرد":
            participants = db.get_participants()
            for p in participants:
                self.result_participant.addItem(p[1], ('participant', p[0]))
        else:  # فريق
            teams = db.get_teams()
            for t in teams:
                self.result_participant.addItem(t[1], ('team', t[0]))
    
    def save_result(self):
        if self.result_event.currentIndex() < 0:
            self.show_notification("الرجاء اختيار الفعالية", "error")
            return
        
        if self.result_participant.currentIndex() < 0:
            self.show_notification("الرجاء اختيار المشارك أو الفريق", "error")
            return
        
        try:
            points = int(self.result_points.text())
        except ValueError:
            self.show_notification("الرجاء إدخال رقم صحيح للنقاط", "error")
            return
        
        participant_data = self.result_participant.currentData()
        result_data = {
            'event_id': self.result_event.currentData(),
            'rank': int(self.result_rank.currentText()),
            'points': points,
            'notes': self.result_notes.toPlainText().strip(),
            'judge_name': self.result_judge.text().strip()
        }
        
        if participant_data[0] == 'participant':
            result_data['participant_id'] = participant_data[1]
            result_data['team_id'] = None
        else:
            result_data['participant_id'] = None
            result_data['team_id'] = participant_data[1]
        
        try:
            db.add_result(result_data)
            self.show_notification("✓  تم حفظ النتيجة بنجاح", "success")
            self.clear_result_form()
            self.update_results_table()
            self.update_dashboard()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def clear_result_form(self):
        self.result_points.setText("0")
        self.result_judge.clear()
        self.result_notes.clear()
    
    def update_results_table(self):
        results = db.get_results()
        self.results_table.setRowCount(len(results))
        
        for i, result in enumerate(results):
            self.results_table.setItem(i, 0, QTableWidgetItem(result[10] if result[10] else "—"))  # الفعالية
            
            participant_name = result[8] if result[8] else result[9] if result[9] else "—"
            self.results_table.setItem(i, 1, QTableWidgetItem(participant_name))  # المشارك/الفريق
            
            self.results_table.setItem(i, 2, QTableWidgetItem(str(result[3])))  # الترتيب
            self.results_table.setItem(i, 3, QTableWidgetItem(str(result[4])))  # النقاط
            self.results_table.setItem(i, 4, QTableWidgetItem(result[6] if result[6] else "—"))  # الحكم
            self.results_table.setItem(i, 5, QTableWidgetItem(result[5] if result[5] else "—"))  # الملاحظات
            self.results_table.setItem(i, 6, QTableWidgetItem(result[7]))  # التاريخ
            
            btn_layout = QHBoxLayout()
            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            
            del_btn = PremiumButton("🗑", "", "danger")
            del_btn.setFixedWidth(60)
            del_btn.clicked.connect(lambda _, idx=result[0]: self.delete_result(idx))
            
            btn_layout.addWidget(del_btn)
            
            self.results_table.setCellWidget(i, 7, btn_widget)
    
    def delete_result(self, result_id):
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            "هل تريد حذف هذه النتيجة؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                cursor = db.conn.cursor()
                cursor.execute('DELETE FROM results WHERE id = ?', (result_id,))
                db.conn.commit()
                self.show_notification("تم حذف النتيجة بنجاح", "warning")
                self.update_results_table()
                self.update_dashboard()
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    # ===========================
    # صفحة النتائج النهائية
    # ===========================
    def show_final_results(self):
        self.clear_display()
        
        title = QLabel("📈  التصنيفات والنتائج النهائية")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("عرض التصنيفات النهائية والنتائج المجمعة")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 10px;
                background: {PREMIUM_COLORS['bg_card']};
                margin-top: 10px;
            }}
            QTabBar::tab {{
                background: {PREMIUM_COLORS['bg_light']};
                color: {PREMIUM_COLORS['text_white']};
                padding: 12px 24px;
                margin-right: 4px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
            QTabBar::tab:selected {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                font-weight: bold;
            }}
        """)
        
        # تبويب تصنيف المشاركين
        participants_tab = QWidget()
        participants_layout = QVBoxLayout()
        participants_tab.setLayout(participants_layout)
        
        participants_section = QFrame()
        participants_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        p_layout = QVBoxLayout()
        participants_section.setLayout(p_layout)
        p_layout.setContentsMargins(32, 32, 32, 32)
        p_layout.setSpacing(20)
        
        p_title = QLabel("🥇  تصنيف المشاركين الأفراد")
        p_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        p_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        p_layout.addWidget(p_title)
        
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT p.name, SUM(r.points) as total_points, COUNT(r.id) as events_count
            FROM results r
            JOIN participants p ON r.participant_id = p.id
            WHERE r.participant_id IS NOT NULL
            GROUP BY r.participant_id
            ORDER BY total_points DESC
            LIMIT 20
        ''')
        top_participants = cursor.fetchall()
        
        participants_table = QTableWidget()
        participants_table.setColumnCount(4)
        participants_table.setHorizontalHeaderLabels(["الترتيب", "اسم المشارك", "إجمالي النقاط", "عدد المسابقات"])
        participants_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        participants_table.setRowCount(len(top_participants))
        
        for i, (name, points, count) in enumerate(top_participants):
            participants_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            participants_table.setItem(i, 1, QTableWidgetItem(name))
            participants_table.setItem(i, 2, QTableWidgetItem(str(points)))
            participants_table.setItem(i, 3, QTableWidgetItem(str(count)))
        
        participants_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
        """)
        
        p_layout.addWidget(participants_table)
        participants_layout.addWidget(participants_section)
        
        # تبويب تصنيف الفرق
        teams_tab = QWidget()
        teams_layout = QVBoxLayout()
        teams_tab.setLayout(teams_layout)
        
        teams_section = QFrame()
        teams_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        t_layout = QVBoxLayout()
        teams_section.setLayout(t_layout)
        t_layout.setContentsMargins(32, 32, 32, 32)
        t_layout.setSpacing(20)
        
        t_title = QLabel("🏆  تصنيف الفرق")
        t_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        t_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        t_layout.addWidget(t_title)
        
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT t.team_name, SUM(r.points) as total_points, COUNT(r.id) as events_count
            FROM results r
            JOIN teams t ON r.team_id = t.id
            WHERE r.team_id IS NOT NULL
            GROUP BY r.team_id
            ORDER BY total_points DESC
            LIMIT 20
        ''')
        top_teams = cursor.fetchall()
        
        teams_table = QTableWidget()
        teams_table.setColumnCount(4)
        teams_table.setHorizontalHeaderLabels(["الترتيب", "اسم الفريق", "إجمالي النقاط", "عدد المسابقات"])
        teams_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        teams_table.setRowCount(len(top_teams))
        
        for i, (team_name, points, count) in enumerate(top_teams):
            teams_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            teams_table.setItem(i, 1, QTableWidgetItem(team_name))
            teams_table.setItem(i, 2, QTableWidgetItem(str(points)))
            teams_table.setItem(i, 3, QTableWidgetItem(str(count)))
        
        teams_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
        """)
        
        t_layout.addWidget(teams_table)
        teams_layout.addWidget(teams_section)
        
        tabs.addTab(participants_tab, "👨‍💼 المشاركون")
        tabs.addTab(teams_tab, "👥 الفرق")
        
        self.display_layout.addWidget(tabs)
        
        # زر إنشاء التقرير
        report_btn = PremiumButton("📄  إنشاء تقرير PDF", "", "success")
        report_btn.setMinimumHeight(60)
        report_btn.clicked.connect(self.generate_report)
        self.display_layout.addWidget(report_btn)
    
    # ===========================
    # صفحة الإحصائيات المتقدمة
    # ===========================
    def show_statistics(self):
        self.clear_display()
        
        title = QLabel("📊  الإحصائيات والتحليلات المتقدمة")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("تحليل البيانات والإحصائيات التفصيلية")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        stats_section = QFrame()
        stats_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        stats_section.setGraphicsEffect(shadow)
        
        stats_layout = QVBoxLayout()
        stats_section.setLayout(stats_layout)
        stats_layout.setContentsMargins(32, 32, 32, 32)
        stats_layout.setSpacing(24)
        
        stats_title = QLabel("📈  الإحصائيات التفصيلية")
        stats_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        stats_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        stats_layout.addWidget(stats_title)
        
        cursor = db.conn.cursor()
        
        # إحصائيات عامة
        stats_grid = QGridLayout()
        stats_grid.setSpacing(16)
        
        cursor.execute('SELECT COUNT(*) FROM participants')
        total_participants = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM teams')
        total_teams = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM events')
        total_events = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM results')
        total_results = cursor.fetchone()[0]
        
        cursor.execute('SELECT AVG(points) FROM results')
        avg_points = cursor.fetchone()[0] or 0
        
        cursor.execute('SELECT MAX(points) FROM results')
        max_points = cursor.fetchone()[0] or 0
        
        stats_items = [
            ("👨‍💼 إجمالي المشاركين", str(total_participants), PREMIUM_COLORS['success']),
            ("👥 إجمالي الفرق", str(total_teams), PREMIUM_COLORS['info']),
            ("📅 إجمالي الفعاليات", str(total_events), PREMIUM_COLORS['purple']),
            ("🏆 إجمالي النتائج", str(total_results), PREMIUM_COLORS['gold']),
            ("📊 متوسط النقاط", f"{avg_points:.1f}", PREMIUM_COLORS['warning']),
            ("🚀 أعلى نقاط", str(max_points), PREMIUM_COLORS['danger']),
        ]
        
        for i, (label, value, color) in enumerate(stats_items):
            stat_frame = QFrame()
            stat_frame.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(255, 255, 255, 5);
                    border-left: 4px solid {color};
                    border-radius: 8px;
                    padding: 20px;
                }}
            """)
            
            stat_layout = QVBoxLayout()
            stat_frame.setLayout(stat_layout)
            stat_layout.setSpacing(4)
            
            label_widget = QLabel(label)
            label_widget.setFont(QFont("Segoe UI", 11))
            label_widget.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
            stat_layout.addWidget(label_widget)
            
            value_widget = QLabel(value)
            value_widget.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
            value_widget.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
            stat_layout.addWidget(value_widget)
            
            stats_grid.addWidget(stat_frame, i // 3, i % 3)
        
        stats_layout.addLayout(stats_grid)
        
        self.display_layout.addWidget(stats_section)
        self.display_layout.addSpacing(24)
        
        # تحليل الفعاليات
        events_section = QFrame()
        events_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        events_shadow = QGraphicsDropShadowEffect()
        events_shadow.setBlurRadius(20)
        events_shadow.setXOffset(0)
        events_shadow.setYOffset(6)
        events_shadow.setColor(QColor(0, 0, 0, 60))
        events_section.setGraphicsEffect(events_shadow)
        
        events_layout = QVBoxLayout()
        events_section.setLayout(events_layout)
        events_layout.setContentsMargins(32, 32, 32, 32)
        events_layout.setSpacing(20)
        
        events_title = QLabel("📅  تحليل الفعاليات")
        events_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        events_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        events_layout.addWidget(events_title)
        
        cursor.execute('''
            SELECT e.name, COUNT(r.id) as results_count, AVG(r.points) as avg_points
            FROM events e
            LEFT JOIN results r ON e.id = r.event_id
            GROUP BY e.id
            ORDER BY results_count DESC
        ''')
        events_stats = cursor.fetchall()
        
        events_table = QTableWidget()
        events_table.setColumnCount(4)
        events_table.setHorizontalHeaderLabels(["اسم الفعالية", "عدد النتائج", "متوسط النقاط", "الحالة"])
        events_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        events_table.setRowCount(len(events_stats))
        
        for i, (name, count, avg) in enumerate(events_stats):
            events_table.setItem(i, 0, QTableWidgetItem(name))
            events_table.setItem(i, 1, QTableWidgetItem(str(count)))
            events_table.setItem(i, 2, QTableWidgetItem(f"{avg:.1f}" if avg else "0.0"))
            events_table.setItem(i, 3, QTableWidgetItem("نشطة" if count > 0 else "غير نشطة"))
        
        events_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: none;
                gridline-color: {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: {PREMIUM_COLORS['text_white']};
                border-bottom: 1px solid {PREMIUM_COLORS['bg_light']};
            }}
            QHeaderView::section {{
                background: {PREMIUM_COLORS['gradient_gold']};
                color: {PREMIUM_COLORS['navy']};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }}
        """)
        
        events_layout.addWidget(events_table)
        self.display_layout.addWidget(events_section)
    
    # ===========================
    # صفحة المعرض
    # ===========================
    def show_gallery(self):
        self.clear_display()
        
        title = QLabel("🎨  معرض المشاريع")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("عرض المشاريع المشاركة في المعرض")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        gallery_section = QFrame()
        gallery_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        gallery_section.setGraphicsEffect(shadow)
        
        gallery_layout = QVBoxLayout()
        gallery_section.setLayout(gallery_layout)
        gallery_layout.setContentsMargins(32, 32, 32, 32)
        gallery_layout.setSpacing(24)
        
        gallery_title = QLabel("🏆  المشاريع المتميزة")
        gallery_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        gallery_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        gallery_layout.addWidget(gallery_title)
        
        projects_grid = QGridLayout()
        projects_grid.setSpacing(20)
        
        teams = db.get_teams()
        for i, team in enumerate(teams[:6]):  # عرض أول 6 مشاريع
            project_card = self.create_project_card(team)
            projects_grid.addWidget(project_card, i // 2, i % 2)
        
        gallery_layout.addLayout(projects_grid)
        self.display_layout.addWidget(gallery_section)
    
    def create_project_card(self, team_data):
        card = QFrame()
        card.setFixedHeight(180)
        card.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout()
        card.setLayout(layout)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title_layout = QHBoxLayout()
        
        title = QLabel(team_data[1])  # team_name
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        
        category = QLabel(team_data[5] if team_data[5] else "عام")
        category.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        category.setStyleSheet(f"""
            QLabel {{
                background-color: {PREMIUM_COLORS['purple']};
                color: white;
                padding: 4px 12px;
                border-radius: 12px;
            }}
        """)
        title_layout.addWidget(category)
        
        layout.addLayout(title_layout)
        layout.addSpacing(8)
        
        if team_data[4]:  # project_title
            project_title = QLabel(team_data[4])
            project_title.setFont(QFont("Segoe UI", 12))
            project_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_light']};")
            layout.addWidget(project_title)
        
        if team_data[6]:  # description
            description = QLabel(team_data[6][:100] + "..." if len(team_data[6]) > 100 else team_data[6])
            description.setFont(QFont("Segoe UI", 10))
            description.setStyleSheet(f"color: {PREMIUM_COLORS['text_dim']};")
            description.setWordWrap(True)
            layout.addWidget(description)
        
        layout.addStretch()
        
        footer = QHBoxLayout()
        footer.addStretch()
        
        view_btn = PremiumButton("👁️  عرض التفاصيل", "", "info")
        view_btn.setFixedWidth(120)
        view_btn.clicked.connect(lambda: self.show_project_details(team_data[0]))
        footer.addWidget(view_btn)
        
        layout.addLayout(footer)
        
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 12px;
            }}
            QFrame:hover {{
                background-color: {PREMIUM_COLORS['bg_light']};
                border-color: {PREMIUM_COLORS['success']};
            }}
        """)
        
        return card
    
    def show_project_details(self, project_id):
        self.show_notification(f"عرض تفاصيل المشروع #{project_id}", "info")
    
    # ===========================
    # صفحة الإعدادات
    # ===========================
    def show_settings(self):
        self.clear_display()
        
        title = QLabel("⚙️  الإعدادات والنظام")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        self.display_layout.addWidget(title)
        
        subtitle = QLabel("إعدادات النظام والتهيئة")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet(f"color: {PREMIUM_COLORS['gold']};")
        self.display_layout.addWidget(subtitle)
        
        self.display_layout.addSpacing(24)
        
        settings_section = QFrame()
        settings_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        settings_section.setGraphicsEffect(shadow)
        
        settings_layout = QVBoxLayout()
        settings_section.setLayout(settings_layout)
        settings_layout.setContentsMargins(32, 32, 32, 32)
        settings_layout.setSpacing(24)
        
        settings_title = QLabel("⚙️  إعدادات النظام")
        settings_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        settings_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        settings_layout.addWidget(settings_title)
        
        # إعدادات النظام
        form = QGridLayout()
        form.setSpacing(16)
        
        form.addWidget(QLabel("اسم المؤسسة"), 0, 0)
        institution_name = PremiumInput("الجامعة الوطنية")
        institution_name.setText("نظام المعارض العالمي")
        form.addWidget(institution_name, 1, 0)
        
        form.addWidget(QLabel("عدد المشاركين الأقصى"), 0, 1)
        max_participants = PremiumInput("100")
        max_participants.setText("500")
        form.addWidget(max_participants, 1, 1)
        
        form.addWidget(QLabel("نقاط المركز الأول"), 2, 0)
        first_place_points = PremiumInput("15")
        first_place_points.setText("20")
        form.addWidget(first_place_points, 3, 0)
        
        form.addWidget(QLabel("اللغة الافتراضية"), 2, 1)
        language_combo = PremiumCombo()
        language_combo.addItems(["العربية", "English", "Français", "Español"])
        form.addWidget(language_combo, 3, 1)
        
        settings_layout.addLayout(form)
        
        settings_layout.addSpacing(16)
        
        # أزرار الإعدادات
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)
        
        save_settings_btn = PremiumButton("💾  حفظ الإعدادات", "", "success")
        save_settings_btn.clicked.connect(lambda: self.show_notification("تم حفظ الإعدادات", "success"))
        buttons_layout.addWidget(save_settings_btn)
        
        reset_btn = PremiumButton("🔄  إعادة تعيين", "", "warning")
        reset_btn.clicked.connect(lambda: self.show_notification("تم إعادة التعيين", "warning"))
        buttons_layout.addWidget(reset_btn)
        
        backup_btn = PremiumButton("📁  نسخة احتياطية", "", "info")
        backup_btn.clicked.connect(self.backup_database)
        buttons_layout.addWidget(backup_btn)
        
        buttons_layout.addStretch()
        
        settings_layout.addLayout(buttons_layout)
        
        self.display_layout.addWidget(settings_section)
        self.display_layout.addSpacing(24)
        
        # معلومات النظام
        info_section = QFrame()
        info_section.setStyleSheet(f"""
            QFrame {{
                background: {PREMIUM_COLORS['gradient_card']};
                border: 2px solid {PREMIUM_COLORS['gold']};
                border-radius: 16px;
            }}
        """)
        
        info_shadow = QGraphicsDropShadowEffect()
        info_shadow.setBlurRadius(20)
        info_shadow.setXOffset(0)
        info_shadow.setYOffset(6)
        info_shadow.setColor(QColor(0, 0, 0, 60))
        info_section.setGraphicsEffect(info_shadow)
        
        info_layout = QVBoxLayout()
        info_section.setLayout(info_layout)
        info_layout.setContentsMargins(32, 32, 32, 32)
        info_layout.setSpacing(20)
        
        info_title = QLabel("📊  معلومات النظام")
        info_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        info_title.setStyleSheet(f"color: {PREMIUM_COLORS['text_white']};")
        info_layout.addWidget(info_title)
        
        system_info = QTextEdit()
        system_info.setReadOnly(True)
        system_info.setMaximumHeight(150)
        
        info_text = f"""
        🚀 نظام إدارة المعارض العالمي - الإصدار 3.0
        
        📅 تاريخ الإصدار: 2024
        🖥️ نظام التشغيل: {sys.platform}
        🐍 إصدار بايثون: {sys.version.split()[0]}
        💾 حجم قاعدة البيانات: {self.get_database_size()} KB
        
        📊 إحصائيات النظام:
        • إجمالي المشاركين: {db.get_statistics()['total_participants']}
        • إجمالي الفرق: {db.get_statistics()['total_teams']}
        • إجمالي الفعاليات: {db.get_statistics()['total_events']}
        • إجمالي النتائج: {db.get_statistics()['total_results']}
        """
        
        system_info.setText(info_text)
        system_info.setStyleSheet(f"""
            QTextEdit {{
                background-color: {PREMIUM_COLORS['bg_card']};
                border: 2px solid {PREMIUM_COLORS['bg_light']};
                border-radius: 10px;
                padding: 16px;
                color: {PREMIUM_COLORS['text_white']};
                font-size: 11px;
                line-height: 1.5;
            }}
        """)
        
        info_layout.addWidget(system_info)
        self.display_layout.addWidget(info_section)
    
    def get_database_size(self):
        try:
            import os
            size = os.path.getsize('premium_system.db')
            return size // 1024
        except:
            return 0
    
    def backup_database(self):
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "نسخة احتياطية",
            f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db",
            "Database Files (*.db)"
        )
        
        if filename:
            try:
                import shutil
                shutil.copy2('premium_system.db', filename)
                self.show_notification("✓  تم إنشاء النسخة الاحتياطية", "success")
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def generate_report(self):
        self.show_notification("ميزة إنشاء التقارير قيد التطوير", "info")
    
    def save_data(self):
        data = {
            "participants": [list(p) for p in db.get_participants()],
            "teams": [list(t) for t in db.get_teams()],
            "events": [list(e) for e in db.get_events()],
            "results": [list(r) for r in db.get_results()],
            "timestamp": datetime.now().isoformat()
        }
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "حفظ البيانات",
            f"global_exhibition_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "JSON Files (*.json)"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.show_notification("✓  تم حفظ البيانات بنجاح", "success")
            except Exception as e:
                self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def import_csv_participants(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # تخطي العناوين
                for row in reader:
                    if len(row) >= 6:
                        participant_data = {
                            'name': row[0],
                            'email': row[1],
                            'id': row[2],
                            'phone': row[3],
                            'department': row[4],
                            'skills': row[5]
                        }
                        db.add_participant(participant_data)
            self.show_notification("✓  تم استيراد المشاركين بنجاح", "success")
            self.update_participants_table()
            self.update_dashboard()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")
    
    def import_json_participants(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for participant in data:
                    db.add_participant(participant)
            self.show_notification("✓  تم استيراد المشاركين بنجاح", "success")
            self.update_participants_table()
            self.update_dashboard()
        except Exception as e:
            self.show_notification(f"✕  خطأ: {str(e)}", "error")

# ===========================
# تشغيل التطبيق
# ===========================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = MainWindow()
    sys.exit(app.exec())