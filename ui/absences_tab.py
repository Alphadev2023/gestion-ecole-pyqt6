# ui/absences_tab.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QDialog, QFormLayout, QMessageBox, QPushButton, QComboBox, QLineEdit)
from PyQt6.QtCore import Qt
import utils_excel as db

ELEVE_FILE = "eleves.xlsx"
ABS_FILE = "absences.xlsx"
HEADERS = ["Code", "Nom", "Prénom", "Classe", "Date", "Motif"]
db.ensure_file(ELEVE_FILE, ["Code", "Nom", "Prénom", "Classe"])
db.ensure_file(ABS_FILE, HEADERS)

class AbsencesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.build(); self.load_table()

    def build(self):
        root = QVBoxLayout(self)
        title = self._title("Gestion des absences"); root.addWidget(title)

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

        self.table = QTableWidget(0, len(HEADERS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table)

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
                background-color: darkred;
            }
        """); delete = QPushButton("Supprimer sélection")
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
        add.clicked.connect(self.open_add_dialog); delete.clicked.connect(self.delete_selected)
        arow.addWidget(add); arow.addWidget(delete)
        root.addLayout(arow)

    def _title(self, text):
        from PyQt6.QtWidgets import QLabel
        t = QLabel(text); t.setObjectName("Title"); return t

    def load_table(self, rows=None):
        if rows is None:
            rows = db.read_all(ABS_FILE)
        self.table.setRowCount(0)
        for r in rows:
            row = self.table.rowCount(); self.table.insertRow(row)
            for c, v in enumerate(r):
                item = QTableWidgetItem("" if v is None else str(v))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, c, item)

    def search_rows(self):
        q = self.search.text().strip().lower()
        if not q: self.load_table(); return
        rows = db.read_all(ABS_FILE)
        filt = [r for r in rows if q in str(r[0]).lower() or q in str(r[3]).lower()]
        self.load_table(filt)

    def open_add_dialog(self):
        d = QDialog(self); d.setWindowTitle("Ajouter une absence")
        form = QFormLayout(d)

        eleves = db.read_all(ELEVE_FILE)
        codes = [str(e[0]) for e in eleves]
        cb_code = QComboBox(); cb_code.addItems(codes)
        nom = QLineEdit(); nom.setReadOnly(True)
        prenom = QLineEdit(); prenom.setReadOnly(True)
        classe = QLineEdit(); classe.setReadOnly(True)
        date = QLineEdit(placeholderText="JJ/MM/AAAA")
        motif = QLineEdit(placeholderText="Motif")

        def fill():
            sel = cb_code.currentText()
            info = next((e for e in eleves if str(e[0]) == sel), None)
            if info:
                nom.setText(str(info[1] or "")); prenom.setText(str(info[2] or "")); classe.setText(str(info[3] or ""))

        cb_code.currentIndexChanged.connect(fill)
        if codes: fill()

        form.addRow("Code", cb_code)
        form.addRow("Nom", nom)
        form.addRow("Prénom", prenom)
        form.addRow("Classe", classe)
        form.addRow("Date", date)
        form.addRow("Motif", motif)

        btns = QHBoxLayout()
        ok = QPushButton("Valider"); cancel = QPushButton("Annuler")
        btns.addWidget(ok); btns.addWidget(cancel); form.addRow(btns)

        def save():
            if not cb_code.currentText() or not date.text().strip():
                QMessageBox.warning(self, "Champs", "Code et Date requis"); return
            db.append_row(ABS_FILE, [cb_code.currentText(), nom.text(), prenom.text(), classe.text(), date.text().strip(), motif.text().strip()])
            d.accept(); self.load_table()

        ok.clicked.connect(save); cancel.clicked.connect(d.reject); d.exec()

    def delete_selected(self):
        r = self.table.currentRow()
        if r < 0: 
            QMessageBox.warning(self, "Suppression", "Sélectionnez une ligne"); return
        vals = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
        rows = db.read_all(ABS_FILE)
        new = [x for x in rows if [str(v) for v in x] != vals]
        db.write_all(ABS_FILE, HEADERS, new)
        self.load_table()
