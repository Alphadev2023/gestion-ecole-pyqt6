# ui/eleves_tab.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QFormLayout, QMessageBox, QPushButton, QLineEdit, QLabel
)
from PyQt6.QtCore import Qt
import utils_excel as db

ELEVE_FILE = "eleves.xlsx"
HEADERS = ["Code", "Nom", "Prénom", "Classe", "Tel parrent"]
db.ensure_file(ELEVE_FILE, HEADERS)

class ElevesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.build()
        self.load_table()

    def build(self):
        root = QVBoxLayout(self)
        title = self._title("Gestion des élèves")
        root.addWidget(title)

        # Barre de recherche
        srow = QHBoxLayout()
        self.search = QLineEdit(placeholderText="Rechercher par code ou classe")
        btn_s = QPushButton("Rechercher")
        btn_s.setStyleSheet("""
            QPushButton {
                background-color: blue;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: darkred;
            }
        """)
        btn_s.clicked.connect(self.search_rows)
        srow.addWidget(self.search)
        srow.addWidget(btn_s)
        root.addLayout(srow)

        # Tableau
        self.table = QTableWidget(0, len(HEADERS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table)

        # Boutons d'action
        arow = QHBoxLayout()
        add = QPushButton("Ajouter")
        add.setStyleSheet("""
            QPushButton {
                background-color: blue;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: darkblue;
            }
        """)
        edit = QPushButton("Modifier")
        edit.setStyleSheet("""
            QPushButton {
                background-color: green;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: darkred;
            }
        """)
        delete = QPushButton("Supprimer sélection")
        delete.setStyleSheet("""
            QPushButton {
                background-color: red;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: darkred;
            }
        """)
        add.clicked.connect(self.open_add_dialog)
        edit.clicked.connect(self.open_edit_dialog)
        delete.clicked.connect(self.delete_selected)
        arow.addWidget(add)
        arow.addWidget(edit)
        arow.addWidget(delete)
        arow.addStretch(1)
        root.addLayout(arow)

    def _title(self, text):
        t = QLabel(text)
        t.setObjectName("Title")
        return t

    def load_table(self, rows=None):
        if rows is None:
            rows = db.read_all(ELEVE_FILE)
        if not isinstance(rows, (list, tuple)):
            rows = []

        self.table.setRowCount(0)
        for r in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for c, v in enumerate(r):
                item = QTableWidgetItem("" if v is None else str(v))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, c, item)

    def search_rows(self):
        q = self.search.text().strip().lower()
        if not q:
            self.load_table()
            return
        rows = db.read_all(ELEVE_FILE)
        filt = [r for r in rows if q in str(r[0]).lower() or q in str(r[3]).lower()]
        self.load_table(filt)

    def open_add_dialog(self):
        d = QDialog(self)
        d.setWindowTitle("Ajouter un élève")
        form = QFormLayout(d)

        code = QLineEdit()
        nom = QLineEdit()
        prenom = QLineEdit()
        classe = QLineEdit()
        tel = QLineEdit()
        code.setPlaceholderText("E001")

        form.addRow("Code", code)
        form.addRow("Nom", nom)
        form.addRow("Prénom", prenom)
        form.addRow("Classe", classe)
        form.addRow("Tel parent", tel)

        btns = QHBoxLayout()
        ok = QPushButton("Valider")
        cancel = QPushButton("Annuler")
        btns.addWidget(ok)
        btns.addWidget(cancel)
        form.addRow(btns)

        def save():
            if not code.text().strip() or not nom.text().strip() or not prenom.text().strip() or not classe.text().strip() or not tel.text().strip():
                QMessageBox.warning(self, "Champs", "Tous les champs sont obligatoires")
                return
            db.append_row(ELEVE_FILE, [code.text().strip(), nom.text().strip(), prenom.text().strip(), classe.text().strip(), tel.text().strip()])
            d.accept()
            self.load_table()

        ok.clicked.connect(save)
        cancel.clicked.connect(d.reject)
        d.exec()

    def open_edit_dialog(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.warning(self, "Modification", "Sélectionnez une ligne à modifier")
            return

        # Valeurs actuelles
        code_val = self.table.item(r, 0).text()
        nom_val = self.table.item(r, 1).text()
        prenom_val = self.table.item(r, 2).text()
        classe_val = self.table.item(r, 3).text()
        tel_val = self.table.item(r, 4).text()

        d = QDialog(self)
        d.setWindowTitle("Modifier un élève")
        form = QFormLayout(d)

        code = QLineEdit(code_val)
        code.setReadOnly(True)  # On ne modifie pas le code
        nom = QLineEdit(nom_val)
        prenom = QLineEdit(prenom_val)
        classe = QLineEdit(classe_val)
        tel = QLineEdit(tel_val)

        form.addRow("Code", code)
        form.addRow("Nom", nom)
        form.addRow("Prénom", prenom)
        form.addRow("Classe", classe)
        form.addRow("Tel parent", tel)

        btns = QHBoxLayout()
        ok = QPushButton("Enregistrer")
        cancel = QPushButton("Annuler")
        btns.addWidget(ok)
        btns.addWidget(cancel)
        form.addRow(btns)

        def save_edit():
            rows = db.read_all(ELEVE_FILE)
            for i, row in enumerate(rows):
                if str(row[0]) == code_val:
                    rows[i] = [
                        code_val,
                        nom.text().strip(),
                        prenom.text().strip(),
                        classe.text().strip(),
                        tel.text().strip()
                    ]
                    break
            db.write_all(ELEVE_FILE, HEADERS, rows)
            d.accept()
            self.load_table()

        ok.clicked.connect(save_edit)
        cancel.clicked.connect(d.reject)
        d.exec()

    def delete_selected(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.warning(self, "Suppression", "Sélectionnez une ligne")
            return
        code = self.table.item(r, 0).text()
        rows = db.read_all(ELEVE_FILE)
        new_rows = [row for row in rows if str(row[0]) != code]
        db.write_all(ELEVE_FILE, HEADERS, new_rows)
        self.load_table()
