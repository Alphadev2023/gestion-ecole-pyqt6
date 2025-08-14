# main.py
import os, sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLineEdit,
    QPushButton, QStackedWidget, QFrame, QLabel
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt

from ui.accueil import AccueilDashboard
from ui.eleves_tab import ElevesTab
from ui.notes_tab import NotesTab
from ui.absences_tab import AbsencesTab
from ui.paiements_tab import PaiementsTab

APP_TITLE = "Gestion École • PyQt6"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1200, 760)

        # charger style
        qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

        central = QWidget(); self.setCentralWidget(central)
        root = QHBoxLayout(central)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        s_lay = QVBoxLayout(self.sidebar)
        brand = QLabel("Mon EPPAB"); brand.setObjectName("Brand")
        s_lay.addWidget(brand)
        s_lay.addSpacing(8)

        self.btn_acc = self._nav_btn("🏠  Accueil", checked=True)
        self.btn_elv = self._nav_btn("👨‍🎓  Élèves")
        self.btn_not = self._nav_btn("📘  Notes")
        self.btn_abs = self._nav_btn("🗓️  Absences")
        self.btn_pay = self._nav_btn("💳  Paiements")

        for b in (self.btn_acc, self.btn_elv, self.btn_not, self.btn_abs, self.btn_pay):
            s_lay.addWidget(b)

        s_lay.addStretch(1)
        root.addWidget(self.sidebar, 0)

        # Pile de pages
        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        # Pages
        self.page_accueil = AccueilDashboard(assets_dir=os.path.join(os.path.dirname(__file__), "assets"))
        self.page_elv = ElevesTab()
        self.page_not = NotesTab()
        self.page_abs = AbsencesTab()
        self.page_pay = PaiementsTab()

        for p in (self.page_accueil, self.page_elv, self.page_not, self.page_abs, self.page_pay):
            self.stack.addWidget(p)

        # Actions
        self.btn_acc.clicked.connect(lambda: self.switch_page(0))
        self.btn_elv.clicked.connect(lambda: self.switch_page(1))
        self.btn_not.clicked.connect(lambda: self.switch_page(2))
        self.btn_abs.clicked.connect(lambda: self.switch_page(3))
        self.btn_pay.clicked.connect(lambda: self.switch_page(4))

    def _nav_btn(self, text, checked=False):
        b = QPushButton(text)
        b.setObjectName("NavBtn")
        b.setCheckable(True)
        b.setChecked(checked)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        return b

    def switch_page(self, idx):
        # Mettre à jour l’état "checked" pour le style
        for i, btn in enumerate([self.btn_acc, self.btn_elv, self.btn_not, self.btn_abs, self.btn_pay]):
            btn.setChecked(i == idx)
        self.stack.setCurrentIndex(idx)

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔑 Connexion")
        self.setGeometry(300, 200, 400, 300)

        layout = QVBoxLayout()

        title = QLabel("Connexion à l'application")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Nom d'utilisateur")
        layout.addWidget(self.username)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Mot de passe")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: red;")
        layout.addWidget(self.error_label)

        login_btn = QPushButton("Se connecter")
        login_btn.setStyleSheet("background-color:#28a745; color:white; height:35px; border-radius:8px;")
        login_btn.clicked.connect(self.check_login)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def check_login(self):
        user = self.username.text()
        pwd = self.password.text()

        # Identifiants en dur
        if user == "admin" and pwd == "1234":
            
            win = MainWindow()
            win.show()
            self.close()
        else:
            self.error_label.setText("❌ Identifiants incorrects")


def main():
    app = QApplication(sys.argv)
    login = LoginWindow()
    login.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
