import sys
import sqlite3
import json
from datetime import date
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QLineEdit, QLabel, QCheckBox, QDateEdit, QDialog, QFormLayout, 
    QTextEdit, QFrame, QScrollArea, QMessageBox, QComboBox, QListWidget, QGroupBox,
    QInputDialog
)
from PyQt6.QtCore import Qt, QDate

# Sütun sırası DÜZELTİLDİ - İKN sona eklenmedi, mantıklı sıraya yerleştirildi
TENDER_COLUMNS = "id, name, details, ikn, quantity, costOffersCollected, systemEntriesDone, systemEntryDate, outputsSigning, outputsSigned, sentToTradeDept, sentToTradeDeptDate, tenderDateSet, tenderDate, isCompleted, contractSigned, isCancelled, description, tenderProcedure, tenderType"

# ★ Başlıklar İKN ile uyumlu hale getirildi
ALL_HEADERS = [
    "İKN", "İhale Adı", "İhale Usulü", "İhale Türü", "Miktar", "Sistem Girişi",
    "Evrak İmza Durumu", "Ticaret'e Gönderim", "İhale Tarihi", "Durum", "Açıklama", "İşlemler"
]

# --- Veritabanı Yönetimi ---
def setup_db():
    conn = sqlite3.connect("ihale_takip.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tenders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, details TEXT, ikn TEXT, quantity TEXT,
            costOffersCollected INTEGER, systemEntriesDone INTEGER, systemEntryDate TEXT,
            outputsSigning INTEGER, outputsSigned INTEGER,
            sentToTradeDept INTEGER, sentToTradeDeptDate TEXT,
            tenderDateSet INTEGER, tenderDate TEXT,
            isCompleted INTEGER, contractSigned INTEGER DEFAULT 0,
            isCancelled INTEGER, description TEXT,
            tenderProcedure TEXT, tenderType TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # Default_settings içinde İKN'yi çıkar
    default_settings = {
        "visible_columns": json.dumps([h for h in ALL_HEADERS if h != "İKN"]),  # İKN varsayılan kapalı
        "procedures": json.dumps(["Açık İhale", "Belli İstekliler Arasında", "Pazarlık Usulü", "Doğrudan Temin"]),
        "types": json.dumps(["Mal Alımı", "Hizmet Alımı", "Yapım İşi", "Danışmanlık Hizmeti"])
    }

    for key, val in default_settings.items():
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))

    # Mevcut tablolara İKN sütunu ekle
    cursor.execute("PRAGMA table_info(tenders)")
    columns = [info[1] for info in cursor.fetchall()]
    if "ikn" not in columns:
        cursor.execute("ALTER TABLE tenders ADD COLUMN ikn TEXT")
    alterations = [("tenderProcedure", "TEXT"), ("tenderType", "TEXT")]
    for col_name, col_type in alterations:
        if col_name not in columns:
            cursor.execute(f"ALTER TABLE tenders ADD COLUMN {col_name} {col_type}")
            
    conn.commit()
    conn.close()

def get_setting(key, default=None):
    try:
        conn = sqlite3.connect("ihale_takip.db")
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = cursor.fetchone()
        conn.close()
        return json.loads(row[0]) if row else default
    except:
        return default

def save_setting(key, value):
    conn = sqlite3.connect("ihale_takip.db")
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, json.dumps(value)))
    conn.commit()
    conn.close()

# --- Ortak Stil Tanımları ---
GLOBAL_STYLE = """
    QMainWindow { background-color: #f8fafc; }
    QTableWidget { 
        background-color: white; 
        alternate-background-color: #EEFAFE;
        border: 1px solid #e2e8f0; 
        border-radius: 16px;
        gridline-color: #f1f5f9; 
        font-size: 13px; 
        color: #1e293b;
    }
    QHeaderView::section { 
        background-color: #ffffff; 
        padding: 14px; 
        border: none; 
        border-bottom: 2px solid #f1f5f9;
        font-weight: bold; 
        color: #64748b; 
        text-transform: uppercase; 
        font-size: 11px;
    }
    QLineEdit#search { 
        padding: 12px 18px; 
        border: 2px solid #e2e8f0; 
        border-radius: 12px; 
        background: white; 
        font-size: 14px; 
        min-width: 400px;
    }
    QLineEdit#search:focus { border: 2px solid #2563eb; background-color: #ffffff; }
    
    QPushButton { 
        padding: 8px 16px; 
        border-radius: 10px; 
        font-weight: bold; 
        font-size: 12px; 
        border: none; 
    }
    
    QPushButton#add { background-color: #2563eb; color: white; min-height: 42px; border-radius: 12px; }
    QPushButton#add:hover { background-color: #1d4ed8; }

    QPushButton#settings_btn { background-color: #2563eb; color: white; min-height: 42px; border-radius: 12px; }
    QPushButton#settings_btn:hover { background-color: #1d4ed8; }
    
    QPushButton#about { background-color: #FFFFFF; color: #4D4D4D; border: 1px solid #e2e8f0; min-height: 42px; }
    QPushButton#about:hover { background-color: #eff6ff; color: #2563eb; }

    QPushButton#clear { background-color: #fef2f2; color: #991b1b; border: 1px solid #fee2e2; min-height: 42px; }
    QPushButton#clear:hover { background-color: #fee2e2; }
    
    QPushButton#close { background-color: #2563eb; color: white; min-height: 33px; min-width: 99px; border-radius: 5px; }
    QPushButton#close:hover { background-color: #1d4ed8; }

    QPushButton#filter_btn { 
        background-color: #ffffff; 
        color: #475569; 
        border: 1px solid #e2e8f0; 
        padding: 10px 20px;
        font-size: 12px;
        font-weight: 800;
        border-radius: 20px;
        min-width: 120px;
        min-height: 20px;
    }
    
    QPushButton#filter_btn:hover { 
        background-color: #f1f5f9; 
        border-color: #cbd5e1; 
    }
    
    QPushButton#filter_btn:checked { 
        background-color: #ffffff !important; 
        color: #2563eb !important; 
        border-color: #1e40af !important; 
    }
    
    QPushButton#date_tool_btn { 
        background-color: #f1f5f9; 
        color: #475569; 
        border: 1px solid #e2e8f0; 
        padding: 4px 8px;
        font-size: 10px;
    }

    QPushButton#edit_btn { background-color: #eff6ff; color: #2563eb; min-height: 28px; }
    QPushButton#edit_btn:hover { background-color: #dbeafe; }

    QPushButton#delete_btn { background-color: #fef2f2; color: #dc2626; min-height: 28px; }
    QPushButton#delete_btn:hover { background-color: #fee2e2; }
    
    QCheckBox { font-size: 13px; color: #334155; spacing: 8px; font-weight: 600; }
"""

# --- Hakkında Penceresi ---
class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Uygulama Hakkında")
        self.setFixedSize(450, 420)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        info_label = QLabel()
        info_label.setWordWrap(True)
        info_label.setTextFormat(Qt.TextFormat.RichText)
        
        info_text = """
        <div style='font-family: sans-serif; color: #334155;'>
            <h2 style='color: #2563eb; margin-bottom: 5px;'>Planlanan İhaleler v2.5.1</h2>
            <hr style='border: 0; border-top: 1px solid #e2e8f0;'>
            
            <p style='margin-top: 15px;'><b>Geliştirici Bilgileri:</b></p>
            <ul style='margin-left: -20px;'>
                <li>Geliştirici: Mustafa Halil GÖRENTAŞ</li>
                <li>E-Posta: <a href='mailto:halil.mustafa@gmail.com' style='color: #2563eb; text-decoration: none;'>halil.mustafa@gmail.com</a></li>
            </ul>
            
            <p><b>Teknik Bilgiler:</b></p>
            <ul style='margin-left: -20px;'>
                <li>Platform: Google AI Studio ve Perplexity.AI</li>
                <li>Programlama Dili: Python 3.12.4</li>
                <li>Framework: PyQt6</li>
                <li>Veri Tabanı: SQLite</li>
            </ul>
            
            <p style='margin-top: 20px; font-size: 12px; color: #334155;'>
                GPL Lisansı Altında Dağıtılmaktadır | 2026
            </p>
        </div>
        """
        info_label.setText(info_text)
        layout.addWidget(info_label)

        close_btn = QPushButton("Kapat")
        close_btn.setObjectName("close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

# --- Ayarlar Penceresi ---
class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sistem Ayarları")
        self.setMinimumWidth(600)
        self.all_headers = ALL_HEADERS
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(GLOBAL_STYLE + """
            QDialog { background-color: #f8fafc; }
            QGroupBox { 
                font-weight: bold; 
                color: #2563eb; 
                border: 1px solid #e2e8f0; 
                border-radius: 12px; 
                margin-top: 20px;
                padding-top: 15px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; padding: 0 5px; }
            QListWidget { 
                border: 1px solid #e2e8f0; 
                border-radius: 8px; 
                padding: 5px; 
                background: #f8fafc;
            }
        """)
        layout = QVBoxLayout(self)
        col_group = QGroupBox("Tablo Sütunlarını Yönet (Göster / Gizle)")
        col_layout = QVBoxLayout(col_group)
        current_visible = get_setting("visible_columns", self.all_headers)
        self.col_checks = {}
        grid = QHBoxLayout()
        l_col = QVBoxLayout()
        r_col = QVBoxLayout()
        for i, h in enumerate(self.all_headers):
            cb = QCheckBox(h)
            cb.setChecked(h in current_visible)
            if h in ["İhale Adı", "İşlemler"]: cb.setEnabled(False)  # Sadece İhale Adı ve İşlemler zorunlu
            self.col_checks[h] = cb
            if i < len(self.all_headers) / 2: l_col.addWidget(cb)
            else: r_col.addWidget(cb)
        grid.addLayout(l_col)
        grid.addLayout(r_col)
        col_layout.addLayout(grid)
        layout.addWidget(col_group)

        lists_layout = QHBoxLayout()
        proc_group = QGroupBox("İhale Usulleri")
        proc_vbox = QVBoxLayout(proc_group)

        # ★ İhale Usulleri - ÇİFT TIKLAMA EKLE
        self.proc_list = QListWidget()
        self.proc_list.addItems(get_setting("procedures", []))
        self.proc_list.itemDoubleClicked.connect(self.edit_list_item)  # ← YENİ
        proc_vbox.addWidget(self.proc_list)
        
        p_btns = QHBoxLayout()
        add_p = QPushButton("Ekle")
        add_p.setObjectName("add")
        rem_p = QPushButton("Sil")
        rem_p.setObjectName("clear")
        add_p.clicked.connect(lambda: self.add_item(self.proc_list))
        rem_p.clicked.connect(lambda: self.proc_list.takeItem(self.proc_list.currentRow()))
        p_btns.addWidget(add_p)
        p_btns.addWidget(rem_p)
        proc_vbox.addLayout(p_btns)
        lists_layout.addWidget(proc_group)
        
        
        type_group = QGroupBox("İhale Türleri")
        type_vbox = QVBoxLayout(type_group)
        
        # ★ İhale Türleri - ÇİFT TIKLAMA EKLE  
        self.type_list = QListWidget()
        self.type_list.addItems(get_setting("types", []))
        self.type_list.itemDoubleClicked.connect(self.edit_list_item)  # ← YENİ
        type_vbox.addWidget(self.type_list)
        
        t_btns = QHBoxLayout()
        add_t = QPushButton("Ekle")
        add_t.setObjectName("add")
        rem_t = QPushButton("Sil")
        rem_t.setObjectName("clear")
        add_t.clicked.connect(lambda: self.add_item(self.type_list))
        rem_t.clicked.connect(lambda: self.type_list.takeItem(self.type_list.currentRow()))
        t_btns.addWidget(add_t)
        t_btns.addWidget(rem_t)
        type_vbox.addLayout(t_btns)
        lists_layout.addWidget(type_group)
        layout.addLayout(lists_layout)

        save_btn = QPushButton("Değişiklikleri Kaydet")
        save_btn.setObjectName("add")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        

    # ★ YENİ METOD
    def edit_list_item(self, item):
        text, ok = QInputDialog.getText(self, "Öğe Düzenle", "Değeri düzenleyin:", text=item.text())
        if ok and text:
            item.setText(text)
            
    def add_item(self, list_widget):
        text, ok = QInputDialog.getText(self, "Yeni Öğe", "Eklenecek değeri yazınız:")
        if ok and text: list_widget.addItem(text)

    def save_settings(self):
        save_setting("visible_columns", [h for h, cb in self.col_checks.items() if cb.isChecked()])
        save_setting("procedures", [self.proc_list.item(i).text() for i in range(self.proc_list.count())])
        save_setting("types", [self.type_list.item(i).text() for i in range(self.type_list.count())])
        self.accept()

# --- Detay ve Düzenleme Penceresi ---
class TenderDialog(QDialog):
    def __init__(self, parent=None, tender_data=None, read_only=False):
        super().__init__(parent)
        self.tender_data = tender_data
        self.read_only = read_only
        self.init_ui()

    def create_date_widget(self, label_text):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(30, 0, 0, 0)
        layout.setSpacing(4)
        
        header_layout = QHBoxLayout()
        label = QLabel(label_text)
        label.setStyleSheet("font-size: 11px; color: #64748b; font-weight: bold;")
        
        today_btn = QPushButton("Bugün")
        today_btn.setObjectName("date_tool_btn")
        today_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        
        clear_btn = QPushButton("Temizle")
        clear_btn.setObjectName("date_tool_btn")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        
        header_layout.addWidget(label)
        header_layout.addStretch()
        header_layout.addWidget(today_btn)
        header_layout.addWidget(clear_btn)
        
        date_edit = QDateEdit(calendarPopup=True)
        date_edit.setDate(QDate.currentDate())
        
        layout.addLayout(header_layout)
        layout.addWidget(date_edit)
        
        today_btn.clicked.connect(lambda: date_edit.setDate(QDate.currentDate()))
        clear_btn.clicked.connect(lambda: date_edit.setDate(QDate(1900, 1, 1)))
        
        return container, date_edit

    def init_ui(self):
        title = "İhale Detayları" if self.read_only else ("Düzenle" if self.tender_data else "Yeni Kayıt")
        self.setWindowTitle(title)
        self.setMinimumWidth(600)
        self.setStyleSheet(GLOBAL_STYLE + """
            QDialog { background-color: #f8fafc; }
            QLabel { font-weight: bold; color: #475569; font-size: 13px; }
            QLineEdit, QTextEdit, QDateEdit { 
                padding: 10px; border: 1px solid #e2e8f0; border-radius: 8px; background: #ffffff;
                font-size: 14px; color: #1e293b;
            }
        """)

        layout = QVBoxLayout(self)
        form_scroll = QScrollArea()
        form_scroll.setWidgetResizable(True)
        form_scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        container = QWidget()
        self.form_layout = QFormLayout(container)
        self.form_layout.setSpacing(15)

        self.ikn_input = QLineEdit()
        self.ikn_input.setPlaceholderText("Örn: 2026/123456")
        self.name_input = QTextEdit()
        self.details_input = QTextEdit()
        self.details_input.setMaximumHeight(80)
        self.tender_procedure_input = QComboBox()
        self.tender_procedure_input.addItems(get_setting("procedures", []))
        self.tender_type_input = QComboBox()
        self.tender_type_input.addItems(get_setting("types", []))
        self.quantity_input = QLineEdit()
        
        self.checks = {
            "costOffersCollected": QCheckBox("Yaklaşık Maliyet Teklifleri Toplandı"),
            "systemEntriesDone": QCheckBox("Sistem Girişleri Yapıldı"),
            "outputsSigning": QCheckBox("Çıktılar imza aşamasında"),
            "outputsSigned": QCheckBox("Çıktılar imzalandı"),
            "sentToTradeDept": QCheckBox("Dosya Ticaret İşleri Dai. Bşk.'lığına Gönderildi"),
            "tenderDateSet": QCheckBox("İhale Tarihi Belirlendi"),
            "isCompleted": QCheckBox("İhale gerçekleşti"),
            "contractSigned": QCheckBox("Sözleşme İmzalandı"),
            "isCancelled": QCheckBox("İhale İptal edildi")
        }
        
        self.system_date_container, self.system_entry_date = self.create_date_widget("Sistem Giriş Tarihi:")
        self.trade_date_container, self.trade_dept_date = self.create_date_widget("Gönderim Tarihi:")
        self.tender_date_container, self.tender_date = self.create_date_widget("İhale Tarihi:")

        self.system_date_container.setVisible(False)
        self.trade_date_container.setVisible(False)
        self.tender_date_container.setVisible(False)

        def handle_checkbox_change(state, container, date_edit):
            is_checked = (state == 2)
            container.setVisible(is_checked)
            if is_checked: date_edit.setDate(QDate.currentDate())

        self.checks["systemEntriesDone"].stateChanged.connect(lambda s: handle_checkbox_change(s, self.system_date_container, self.system_entry_date))
        self.checks["sentToTradeDept"].stateChanged.connect(lambda s: handle_checkbox_change(s, self.trade_date_container, self.trade_dept_date))
        self.checks["tenderDateSet"].stateChanged.connect(lambda s: handle_checkbox_change(s, self.tender_date_container, self.tender_date))

        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)

        self.form_layout.addRow("İKN:", self.ikn_input)
        self.form_layout.addRow("İhale Adı:", self.name_input)
        self.form_layout.addRow("İhale Detayları:", self.details_input)
        self.form_layout.addRow("İhale Usulü:", self.tender_procedure_input)
        self.form_layout.addRow("İhale Türü:", self.tender_type_input)
        self.form_layout.addRow("Miktarı:", self.quantity_input)
        
        step_label = QLabel("SÜREÇ ADIMLARI")
        step_label.setStyleSheet("color: #2563eb; font-size: 11px; font-weight: 900; letter-spacing: 1px; margin-top: 10px;")
        self.form_layout.addRow(step_label)
        
        for key in ["costOffersCollected", "systemEntriesDone"]: 
            self.form_layout.addRow(self.checks[key])
        self.form_layout.addRow(self.system_date_container)
        for key in ["outputsSigning", "outputsSigned", "sentToTradeDept"]: 
            self.form_layout.addRow(self.checks[key])
        self.form_layout.addRow(self.trade_date_container)
        self.form_layout.addRow(self.checks["tenderDateSet"])
        self.form_layout.addRow(self.tender_date_container)
        for key in ["isCompleted", "contractSigned", "isCancelled"]: 
            self.form_layout.addRow(self.checks[key])
        self.form_layout.addRow("Açıklama:", self.description_input)

        if self.tender_data: 
            self.load_tender_data()
        if self.read_only: 
            self.set_read_only()

        form_scroll.setWidget(container)
        layout.addWidget(form_scroll)

        btn_layout = QHBoxLayout()
        if not self.read_only:
            save_btn = QPushButton("Kaydet")
            save_btn.setObjectName("add")
            save_btn.clicked.connect(self.accept)
            btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Kapat")
        cancel_btn.setObjectName("clear")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def load_tender_data(self):
        d = self.tender_data
        self.ikn_input.setText(str(d[3]) if d[3] else "")
        self.name_input.setText(str(d[1]))
        self.details_input.setPlainText(str(d[2]))
        self.quantity_input.setText(str(d[4]))
        self.checks["costOffersCollected"].setChecked(bool(d[5]))
        self.checks["systemEntriesDone"].setChecked(bool(d[6]))
        if d[7]: 
            self.system_entry_date.setDate(QDate.fromString(d[7], "yyyy-MM-dd"))
        self.checks["outputsSigning"].setChecked(bool(d[8]))
        self.checks["outputsSigned"].setChecked(bool(d[9]))
        self.checks["sentToTradeDept"].setChecked(bool(d[10]))
        if d[11]: 
            self.trade_dept_date.setDate(QDate.fromString(d[11], "yyyy-MM-dd"))
        self.checks["tenderDateSet"].setChecked(bool(d[12]))
        if d[13]: 
            self.tender_date.setDate(QDate.fromString(d[13], "yyyy-MM-dd"))
        self.checks["isCompleted"].setChecked(bool(d[14]))
        self.checks["contractSigned"].setChecked(bool(d[15]))
        self.checks["isCancelled"].setChecked(bool(d[16]))
        self.description_input.setPlainText(str(d[17]))
        if d[18]: 
            self.tender_procedure_input.setCurrentText(d[18])
        if d[19]: 
            self.tender_type_input.setCurrentText(d[19])

    def set_read_only(self):
        for w in [self.ikn_input, self.name_input, self.details_input, self.quantity_input, self.description_input, self.tender_procedure_input, self.tender_type_input]:
            w.setEnabled(False)
        for container in [self.system_date_container, self.trade_date_container, self.tender_date_container]:
            for child in container.findChildren(QWidget): 
                child.setEnabled(False)
        for cb in self.checks.values(): 
            cb.setEnabled(False)

    def get_data(self):
        def qdate_to_str(qdate_widget, checkbox):
            if qdate_widget.date() == QDate(1900, 1, 1): 
                return ""
            return qdate_widget.date().toString("yyyy-MM-dd") if checkbox.isChecked() else ""
        
        return (
            self.name_input.toPlainText(),
            self.details_input.toPlainText(),
            self.ikn_input.text(),
            self.quantity_input.text(),
            int(self.checks["costOffersCollected"].isChecked()),
            int(self.checks["systemEntriesDone"].isChecked()), 
            qdate_to_str(self.system_entry_date, self.checks["systemEntriesDone"]),
            int(self.checks["outputsSigning"].isChecked()),
            int(self.checks["outputsSigned"].isChecked()),
            int(self.checks["sentToTradeDept"].isChecked()), 
            qdate_to_str(self.trade_dept_date, self.checks["sentToTradeDept"]),
            int(self.checks["tenderDateSet"].isChecked()), 
            qdate_to_str(self.tender_date, self.checks["tenderDateSet"]),
            int(self.checks["isCompleted"].isChecked()),
            int(self.checks["contractSigned"].isChecked()),
            int(self.checks["isCancelled"].isChecked()),
            self.description_input.toPlainText(),
            self.tender_procedure_input.currentText(),
            self.tender_type_input.currentText()
        )

# --- Ana Pencere ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Planlanan İhaleler")
        self.setMinimumSize(1800, 850)
        setup_db()
        self.setStyleSheet(GLOBAL_STYLE)
        self.headers = ALL_HEADERS
        self.active_filters = {k: False for k in ["costOffersCollected", "systemEntriesDone", "outputsSigning", "outputsSigned", "sentToTradeDept", "tenderDateSet", "isCompleted", "contractSigned", "isCancelled"]}
        self.init_ui()
        self.apply_visibility()
        self.load_data()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(30, 25, 30, 30)
        layout.setSpacing(20)

        # Üst Panel
        top_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search")
        self.search_input.setPlaceholderText("İhale adı, İKN, miktar veya açıklama içerisinde ara...")
        self.search_input.textChanged.connect(self.load_data)
        
        clear_btn = QPushButton("Filtreyi Temizle")
        clear_btn.setObjectName("clear")
        clear_btn.clicked.connect(self.clear_all)
        
        about_btn = QPushButton("Hakkında...")
        about_btn.setObjectName("about")
        about_btn.clicked.connect(lambda: AboutDialog(self).exec())

        stgs = QPushButton("⚙️ Ayarlar")
        stgs.setObjectName("settings_btn")
        stgs.clicked.connect(self.open_settings)

        add_btn = QPushButton("+ Yeni İhale Ekle")
        add_btn.setObjectName("add")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_tender)

        top_layout.addWidget(self.search_input)
        top_layout.addWidget(clear_btn)
        top_layout.addStretch()
        top_layout.addWidget(about_btn)
        top_layout.addWidget(stgs)
        top_layout.addWidget(add_btn)
        layout.addLayout(top_layout)

        # Gelişmiş Filtre Paneli
        filter_panel = QFrame()
        filter_panel.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 20px;")
        filter_layout = QVBoxLayout(filter_panel)
        filter_layout.setContentsMargins(20, 15, 20, 15)
        
        f_header = QLabel("Süreç Adımları Filtresi")
        f_header.setStyleSheet("color: #94a3b8; font-size: 14px; font-weight: 800; letter-spacing: 1px; border: none; margin-bottom: 5px;")
        filter_layout.addWidget(f_header)
        
        btns_row = QHBoxLayout()
        btns_row.setSpacing(10)
        
        filter_data = [
            ("💰 Maliyet Toplandı", "costOffersCollected"),
            ("🖥️ Sistem Girişi", "systemEntriesDone"),
            ("✍️ İmza Aşamasında", "outputsSigning"),
            ("📜 Çıktılar İmzalandı", "outputsSigned"),
            ("🚚 Ticaret'e Gönderildi", "sentToTradeDept"),
            ("📅 İhale Tarih Belirlendi", "tenderDateSet"),
            ("✅ İhale Yapıldı", "isCompleted"),
            ("🖋️ Sözleşme İmzalandı", "contractSigned"),
            ("🚫 İhale İptal Edildi", "isCancelled")
        ]
        
        self.filter_buttons = {}
        for text, key in filter_data:
            btn = QPushButton(text)
            btn.setObjectName("filter_btn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self.toggle_filter(k, checked))
            self.filter_buttons[key] = btn
            btns_row.addWidget(btn)
        
        btns_row.addStretch()
        filter_layout.addLayout(btns_row)
        layout.addWidget(filter_panel)

        self.table = QTableWidget()        
        self.table.setHorizontalHeaderLabels(self.headers)  # ★ Bu satır otomatik güncellenir!
        self.table.setColumnCount(len(self.headers))
        self.table.setHorizontalHeaderLabels(self.headers)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(54)
        self.table.itemDoubleClicked.connect(self.view_tender)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

    def toggle_filter(self, key, state):
        self.active_filters[key] = state
        self.load_data()

    def clear_all(self):
        self.search_input.clear()
        for key in self.active_filters:
            self.active_filters[key] = False
            self.filter_buttons[key].setChecked(False)
        self.load_data()

    def apply_visibility(self):
        visible = get_setting("visible_columns", self.headers)
        for i, h in enumerate(self.headers):
            self.table.setColumnHidden(i, h not in visible)

    def open_settings(self):
        if SettingsDialog(self).exec():
            self.apply_visibility()
            self.load_data()

    def load_data(self):
        search_text = self.search_input.text().lower()
        conn = sqlite3.connect("ihale_takip.db")
        cursor = conn.cursor()
        query = f"SELECT {TENDER_COLUMNS} FROM tenders WHERE 1=1"
        params = []
        if search_text:
            query += " AND (LOWER(name) LIKE ? OR LOWER(details) LIKE ? OR LOWER(ikn) LIKE ? OR LOWER(quantity) LIKE ? OR LOWER(description) LIKE ? OR LOWER(tenderProcedure) LIKE ? OR LOWER(tenderType) LIKE ?)"
            params.extend([f"%{search_text}%"] * 7)  # İKN arama eklendi
        for key, active in self.active_filters.items():
            if active: 
                query += f" AND {key} = 1"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        self.table.setRowCount(0)
        self.table.setSortingEnabled(False)

        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)

            # 0 — İKN (index 3)
            ikn_item = QTableWidgetItem(str(row_data[3]) if row_data[3] else "-")
            self.table.setItem(row_idx, 0, ikn_item)

            # 1 — İhale Adı (ve arka planda tüm veri setini sakla)
            name_item = QTableWidgetItem(str(row_data[1]))
            name_item.setData(Qt.ItemDataRole.UserRole, row_data)
            self.table.setItem(row_idx, 1, name_item)

            # 2 — Usul (index 18)
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data[18]) if row_data[18] else "-"))
            
            # 3 — Tür (index 19)
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row_data[19]) if row_data[19] else "-"))
            
            # 4 — Miktar (index 4)
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(row_data[4])))

           # ★ 5 — SİSTEM GİRİŞİ (index 6,7) - DOĞRU SÜTUN 5
            s_val = f"✅ {row_data[7]}" if row_data[6] and row_data[7] else ("✅" if row_data[6] else "❌")
            self.table.setItem(row_idx, 5, self.create_status_item(s_val, bool(row_data[6])))                            
            

            # ★ 6 — Evrak İmza Durumu (index 8) - DOĞRU SÜTUN 6 (YENİ LOJİK)
            if row_data[9]:  # outputsSigned (Çıktılar imzalandı)
                o_val = "✅ İmzalar Tamamlandı"
            elif row_data[8]:  # outputsSigning (Çıktılar imza aşamasında)
                o_val = "🖋️ İmza Sürecinde"
            else:
                o_val = "❌"
            self.table.setItem(row_idx, 6, self.create_status_item(o_val, bool(row_data[8] or row_data[9])))


            # ★ 7 — Ticaret'e Dosya Gönderimi (index 10,11) - DOĞRU SÜTUN 7
            tr_val = f"{row_data[11]}" if row_data[10] and row_data[11] else ("🚚" if row_data[10] else "❌")
            self.table.setItem(row_idx, 7, self.create_status_item(tr_val, bool(row_data[10])))


            # 8 — İhale Tarihi (index 12,13) ★ RENKLİ
            date_text = str(row_data[13]) if row_data[12] and row_data[13] else "-"
            date_item = QTableWidgetItem(date_text)
            if row_data[12] and row_data[13]:  # tenderDateSet=1 VE tarih dolu
                date_item.setForeground(Qt.GlobalColor.darkGreen)  # ✅ YEŞİL
            else:
                date_item.setForeground(Qt.GlobalColor.gray)        # ❌ GRİ
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 8, date_item)
                

            # 9 — Durum
            status = "Süreç devam ediyor"
            if row_data[16]: status = "İhale İptal Edildi"
            elif row_data[15]: status = "Sözleşme İmzalandı"
            elif row_data[14]: status = "İhale Yapıldı"
            
            item_status = QTableWidgetItem(status)
            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if status == "İhale İptal Edildi": 
                item_status.setForeground(Qt.GlobalColor.red)
            elif status in ("İhale Yapıldı", "Sözleşme İmzalandı"): 
                item_status.setForeground(Qt.GlobalColor.darkGreen)
            else: 
                item_status.setForeground(Qt.GlobalColor.blue)
            self.table.setItem(row_idx, 9, item_status)

            # 10 — Açıklama (index 17)
            self.table.setItem(row_idx, 10, QTableWidgetItem(str(row_data[17]) if row_data[17] else "-"))

            # 11 — İşlemler
            actions = QWidget()
            alayout = QHBoxLayout(actions)
            alayout.setContentsMargins(5, 2, 5, 2)
            ebtn = QPushButton("Düzenle")
            ebtn.setObjectName("edit_btn")
            ebtn.clicked.connect(lambda ch, r=row_data: self.edit_tender(r))
            dbtn = QPushButton("Sil")
            dbtn.setObjectName("delete_btn")
            dbtn.clicked.connect(lambda ch, i=row_data[0]: self.delete_tender(i))
            alayout.addWidget(ebtn)
            alayout.addWidget(dbtn)
            self.table.setCellWidget(row_idx, 11, actions)

        self.table.setSortingEnabled(True)

    def create_status_item(self, text, active):
        item = QTableWidgetItem(text)
        item.setForeground(Qt.GlobalColor.darkGreen if active else Qt.GlobalColor.gray)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        return item

    def add_tender(self):
        dialog = TenderDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            conn = sqlite3.connect("ihale_takip.db")
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO tenders ({TENDER_COLUMNS.replace('id, ', '')}) VALUES ({','.join(['?']*len(data))})",
                data
            )
            conn.commit()
            conn.close()
            self.load_data()

    def edit_tender(self, row_data):
        dialog = TenderDialog(self, tender_data=row_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            conn = sqlite3.connect("ihale_takip.db")
            cursor = conn.cursor()
            set_clause = ", ".join([f"{c}=?" for c in TENDER_COLUMNS.replace("id, ", "").split(", ")])
            cursor.execute(f"UPDATE tenders SET {set_clause} WHERE id=?", (*data, row_data[0]))
            conn.commit()
            conn.close()
            self.load_data()

    def view_tender(self, item):
        row_data = self.table.item(item.row(), 1).data(Qt.ItemDataRole.UserRole)  # İhale adı sütunu (1)
        if row_data:
            TenderDialog(self, tender_data=row_data, read_only=True).exec()

    def delete_tender(self, tender_id):
        if QMessageBox.question(
            self, "Onay",
            "Bu ihale kaydı kalıcı olarak silinecektir. Emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        ) == QMessageBox.StandardButton.Yes:
            conn = sqlite3.connect("ihale_takip.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tenders WHERE id=?", (tender_id,))
            conn.commit()
            conn.close()
            self.load_data()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
