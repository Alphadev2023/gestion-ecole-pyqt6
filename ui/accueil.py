# ui/accueil_dashboard.py
import os
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt
import utils_excel as db

ELEVE_FILE = "eleves.xlsx"

class AccueilDashboard(QWidget):
    def __init__(self, assets_dir="assets", parent=None):
        super().__init__(parent)
        self.assets_dir = assets_dir
        self.build()

    def build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(15)

        # --- Header ---
        header = QHBoxLayout()
        logo_path = os.path.join(self.assets_dir, "logo.png")
        logo_lbl = QLabel()
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaledToHeight(60, Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
        header.addWidget(logo_lbl, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        title = QLabel("Tableau de bord - École Abdourahman BALDE")
        title.setFont(QFont("Inter", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #1e293b;")
        header.addWidget(title, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        header.addStretch()
        root.addLayout(header)

        # --- Hero Section ---
        hero = QHBoxLayout()
        hero.setSpacing(10)

        # Image du bâtiment
        bat_path = os.path.join(self.assets_dir, "batiment.jpg")
        bat_lbl = QLabel()
        bat_lbl.setMinimumHeight(100)  # réduit la hauteur
        pix_bat = QPixmap(bat_path).scaledToHeight(600)
        if os.path.exists(bat_path):
            bat_lbl.setPixmap(pix_bat)
        
        bat_container = QHBoxLayout()
        bat_container.addStretch()
        bat_container.addWidget(bat_lbl)
        bat_container.addStretch()
        hero.addLayout(bat_container, 1)
        root.addLayout(hero)

        # --- Cartes statistiques ---
        cards = QHBoxLayout()
        cards.setSpacing(15)
        info_list = [("Élèves", str(self.count_eleves())),
                     ("Notes", str(self.count_notes())),
                     ("Absences", str(self.count_absences())),
                     ("Paiements", str(self.count_paiements()))]
        for title, value in info_list:
            cards.addWidget(self.info_card(title, value))
        root.addLayout(cards)

        

    # --- Méthodes utilitaires ---
    def info_card(self, title, value):
        card = QFrame()
        card.setFixedSize(150, 100)
        card.setStyleSheet("""
            QFrame {
                background:#2563eb; 
                border-radius:12px;
            }
            QFrame:hover {
                background:#1e40af;
            }
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(10, 10, 10, 10)

        t = QLabel(title)
        t.setStyleSheet("color:#f1f5f9; font-weight:600;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)

        v = QLabel(value)
        v.setFont(QFont("Inter", 20, QFont.Weight.Bold))
        v.setStyleSheet("color: #f1f5f9;")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(t)
        lay.addWidget(v)
        return card


    def count_eleves(self):
        return len(db.read_all(ELEVE_FILE))

    def count_notes(self):
        return len(db.read_all("notes.xlsx"))

    def count_absences(self):
        return len(db.read_all("absences.xlsx"))

    def count_paiements(self):
        return len(db.read_all("paiements.xlsx"))
