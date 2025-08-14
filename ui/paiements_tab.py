# ui/paiements_tab.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QDialog, QFormLayout, QMessageBox, QPushButton, QComboBox, QLineEdit)
from PyQt6.QtCore import Qt
import utils_excel as db
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

ELEVE_FILE = "eleves.xlsx"
PAI_FILE = "paiements.xlsx"
HEADERS = ["Code", "Nom", "Prénom", "Classe", "Montant", "Date"]
db.ensure_file(ELEVE_FILE, ["Code", "Nom", "Prénom", "Classe"])
db.ensure_file(PAI_FILE, HEADERS)

class PaiementsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.build(); self.load_table()

    def build(self):
        root = QVBoxLayout(self)
        title = self._title("Gestion des paiements"); root.addWidget(title)

        srow = QHBoxLayout()
        self.search = QLineEdit(placeholderText="Rechercher par code élève ou date")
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
        add = QPushButton("Ajouter paiement")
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
        pdf = QPushButton("Exporter facture")
        pdf.setStyleSheet("""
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
        """); 
        add.clicked.connect(self.open_add_dialog); delete.clicked.connect(self.delete_selected)
        pdf.clicked.connect(self.export_invoice_dialog)
        for b in (add, delete, pdf): arow.addWidget(b)
        root.addLayout(arow)

    def _title(self, text):
        from PyQt6.QtWidgets import QLabel
        t = QLabel(text); t.setObjectName("Title"); return t

    def load_table(self, rows=None):
        if rows is None:
            rows = db.read_all(PAI_FILE)
        # Sécuriser rows : on s'assure que c'est une liste ou un tuple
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
        if not q: self.load_table(); return
        rows = db.read_all(PAI_FILE)
        filt = [r for r in rows if q in str(r[0]).lower() or q in str(r[5]).lower()]
        self.load_table(filt)

    def open_add_dialog(self):
        d = QDialog(self); d.setWindowTitle("Ajouter paiement")
        form = QFormLayout(d)

        eleves = db.read_all(ELEVE_FILE)
        codes = [str(e[0]) for e in eleves]
        cb_code = QComboBox(); cb_code.addItems(codes)
        nom = QLineEdit(); nom.setReadOnly(True)
        prenom = QLineEdit(); prenom.setReadOnly(True)
        classe = QLineEdit(); classe.setReadOnly(True)
        montant = QLineEdit(placeholderText="Montant (GNF)")
        date = QLineEdit(placeholderText="JJ/MM/AAAA"); date.setText(datetime.now().strftime("%d/%m/%Y"))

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
        form.addRow("Montant", montant)
        form.addRow("Date", date)

        btns = QHBoxLayout()
        ok = QPushButton("Valider"); cancel = QPushButton("Annuler")
        btns.addWidget(ok); btns.addWidget(cancel); form.addRow(btns)

        def save():
            try:
                m = float(montant.text().strip())
                if m <= 0: raise ValueError
            except:
                QMessageBox.warning(self, "Montant", "Montant numérique positif requis"); return
            db.append_row(PAI_FILE, [cb_code.currentText(), nom.text(), prenom.text(), classe.text(), m, date.text().strip()])
            d.accept(); self.load_table()

        ok.clicked.connect(save); cancel.clicked.connect(d.reject); d.exec()

    def delete_selected(self):
        r = self.table.currentRow()
        if r < 0: 
            QMessageBox.warning(self, "Suppression", "Sélectionnez une ligne"); return
        vals = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
        rows = db.read_all(PAI_FILE)
        new = [x for x in rows if [str(v) for v in x] != vals]
        db.write_all(PAI_FILE, HEADERS, new)
        self.load_table()

    def export_invoice_dialog(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.information(self, "Facture", "Sélectionnez une ligne d’un élève"); return
        nomcomplet = f"{self.table.item(r,1).text()} {self.table.item(r,2).text()} ({self.table.item(r,3).text()})"
        self.create_invoice(nomcomplet)

    def create_invoice(self, student_str, frais=50000):
        rows = db.read_all(PAI_FILE)
        paylist = [p for p in rows if f"{p[1]} {p[2]} ({p[3]})" == student_str]
        total = sum(float(p[4] or 0) for p in paylist)
        reste = frais - total
        os.makedirs("data", exist_ok=True)
        path = os.path.join("data", f"Facture_{student_str.replace(' ', '_')}.pdf")
        c = canvas.Canvas(path, pagesize=A4)
        w, h = A4
        c.setFont("Helvetica-Bold", 16); c.drawCentredString(w/2, h-80, "FACTURE DE SCOLARITÉ")
        c.setFont("Helvetica", 12)
        c.drawString(60, h-130, f"Élève : {student_str}")
        c.drawString(60, h-150, f"Frais scolarité : {frais} GNF")
        c.drawString(60, h-170, f"Total payé : {int(total)} GNF")
        c.drawString(60, h-190, f"Reste dû : {int(reste)} GNF")
        c.drawString(60, h-220, "Détails :")
        y = h-240
        for p in paylist:
            c.drawString(80, y, f"- {int(float(p[4]))} GNF le {p[5]}")
            y -= 16
            if y < 60:
                c.showPage(); y = h-60
        c.showPage(); c.save()
        QMessageBox.information(self, "Facture", f"PDF généré : {path}")
