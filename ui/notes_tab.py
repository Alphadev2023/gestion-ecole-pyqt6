# ui/notes_tab.py
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QFormLayout, QMessageBox, QPushButton,
    QComboBox, QLineEdit, QLabel, QInputDialog
)
from PyQt6.QtCore import Qt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import utils_excel as db

ELEVE_FILE = "eleves.xlsx"
NOTES_FILE = "notes.xlsx"
HEADERS = ["Code", "Nom", "Prénom", "Matière", "Note", "Trimestre"]

# Créer les fichiers Excel si ils n'existent pas
db.ensure_file(ELEVE_FILE, ["Code", "Nom", "Prénom", "Classe"])
db.ensure_file(NOTES_FILE, HEADERS)


class NotesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.build()
        self.load_table()

    def build(self):
        root = QVBoxLayout(self)
        title = QLabel("Gestion des notes")
        title.setObjectName("Title")
        root.addWidget(title)

        # Recherche + filtre trimestre
        srow = QHBoxLayout()
        self.mode = QComboBox()
        self.mode.addItems(["Code", "Matière"])
        self.search = QLineEdit(placeholderText="Rechercher…")
        self.trimestre_filter = QComboBox()
        self.trimestre_filter.addItems(["Tous", "1", "2", "3"])
        self.trimestre_filter.currentIndexChanged.connect(self.load_table)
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
        srow.addWidget(self.mode)
        srow.addWidget(self.search)
        srow.addWidget(self.trimestre_filter)
        srow.addWidget(btn_s)
        root.addLayout(srow)

        # Table
        self.table = QTableWidget(0, len(HEADERS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table)

        # Actions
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
        pdf_tri = QPushButton("Bulletin Trimestre")
        pdf_tri.setStyleSheet("""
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
        pdf_ann = QPushButton("Bulletin Annuel")
        pdf_ann.setStyleSheet("""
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
        add.clicked.connect(self.open_add_dialog)
        delete.clicked.connect(self.delete_selected)
        pdf_tri.clicked.connect(self.generate_bulletin_trimestre)
        pdf_ann.clicked.connect(self.generate_bulletin_annuel)
        for b in (add, delete, pdf_tri, pdf_ann):
            arow.addWidget(b)
        root.addLayout(arow)

    def load_table(self, filt=None):
        """Charger les données depuis Excel dans la table"""
        try:
            rows = db.read_all(NOTES_FILE)
            rows = [r for r in rows if isinstance(r, (list, tuple))]

            # Appliquer un filtre si fourni
            if filt is not None:
                rows = filt

            # Filtrer par trimestre
            tri_text = self.trimestre_filter.currentText()
            if tri_text != "Tous":
                try:
                    tri = int(tri_text)
                except:
                    tri = tri_text
                new_rows = []
                for r in rows:
                    if len(r) > 5:
                        try:
                            if int(float(r[5])) == tri:
                                new_rows.append(r)
                        except:
                            pass
                rows = new_rows

            self.table.setRowCount(len(rows))
            for row_idx, row_data in enumerate(rows):
                for col_idx, value in enumerate(row_data):
                    self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        except Exception as e:
            print("Erreur dans load_table:", e)

    def search_rows(self):
        q = self.search.text().strip().lower()
        if not q:
            self.load_table()
            return
        rows = db.read_all(NOTES_FILE)
        rows = [r for r in rows if isinstance(r, (list, tuple))]
        if self.mode.currentText() == "Code":
            filt = [r for r in rows if q in str(r[0]).lower()]
        else:
            filt = [r for r in rows if q in str(r[3]).lower()]
        self.load_table(filt)

    def open_add_dialog(self):
        d = QDialog(self)
        d.setWindowTitle("Ajouter une note")
        form = QFormLayout(d)

        eleves = db.read_all(ELEVE_FILE)
        codes = [str(e[0]) for e in eleves]
        cb_code = QComboBox()
        cb_code.addItems(codes)
        nom = QLineEdit(); nom.setReadOnly(True)
        prenom = QLineEdit(); prenom.setReadOnly(True)
        mat = QLineEdit(placeholderText="Matière")
        note = QLineEdit(placeholderText="Note (0-20)")
        trimestre = QComboBox()
        trimestre.addItems(["1", "2", "3"])

        def fill():
            sel = cb_code.currentText()
            info = next((e for e in eleves if str(e[0]) == sel), None)
            if info:
                nom.setText(str(info[1] or ""))
                prenom.setText(str(info[2] or ""))

        cb_code.currentIndexChanged.connect(fill)
        if codes: fill()

        form.addRow("Code élève", cb_code)
        form.addRow("Nom", nom)
        form.addRow("Prénom", prenom)
        form.addRow("Matière", mat)
        form.addRow("Note", note)
        form.addRow("Trimestre", trimestre)

        btns = QHBoxLayout()
        ok = QPushButton("Valider")
        cancel = QPushButton("Annuler")
        btns.addWidget(ok)
        btns.addWidget(cancel)
        form.addRow(btns)

        def save():
            if not cb_code.currentText() or not mat.text().strip() or not note.text().strip():
                QMessageBox.warning(self, "Champs", "Remplissez tous les champs")
                return
            try:
                val = float(note.text().strip())
            except:
                QMessageBox.warning(self, "Note", "Note numérique requise")
                return
            db.append_row(NOTES_FILE, [cb_code.currentText(), nom.text(), prenom.text(), mat.text().strip(), val, trimestre.currentText()])
            d.accept()
            self.load_table()

        ok.clicked.connect(save)
        cancel.clicked.connect(d.reject)
        d.exec()

    def delete_selected(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.warning(self, "Suppression", "Sélectionnez une ligne")
            return
        vals = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
        rows = db.read_all(NOTES_FILE)
        new = [x for x in rows if isinstance(x, (list, tuple)) and [str(v) for v in x] != vals]
        db.write_all(NOTES_FILE, HEADERS, new)
        self.load_table()

    def generate_bulletin_trimestre(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.information(self, "Bulletin", "Sélectionnez une ligne (élève)")
            return
        code = self.table.item(r, 0).text()

        tri, ok = QInputDialog.getItem(self, "Trimestre", "Choisir le trimestre :", ["1", "2", "3"], 0, False)
        if not ok:
            return

        all_notes = [
            n for n in db.read_all(NOTES_FILE)
            if str(n[0]) == str(code) and len(n) > 5 and n[5] not in (None, "") and int(float(n[5])) == int(tri)
        ]

        if not all_notes:
            QMessageBox.information(self, "Bulletin", f"Aucune note pour le trimestre {tri}")
            return

        eleve = next((e for e in db.read_all(ELEVE_FILE) if str(e[0]) == str(code)), None)
        if not eleve:
            QMessageBox.warning(self, "Bulletin", "Élève introuvable")
            return

        os.makedirs("bulletins", exist_ok=True)
        path = f"bulletins/Bulletin_{code}_T{tri}.pdf"

        styles = getSampleStyleSheet()
        elements = [
            Paragraph(f"<b>Bulletin - Trimestre {tri}</b>", styles["Title"]),
            Paragraph(f"Élève : {eleve[1]} {eleve[2]}", styles["Normal"]),
            Paragraph(f"Classe : {eleve[3] if len(eleve) > 3 else ''}", styles["Normal"]),
            Spacer(1, 12)
        ]
        data = [["Matière", "Note"]]
        total = 0
        for n in all_notes:
            data.append([n[3], f"{float(n[4]):.2f}"])
            total += float(n[4])
        moyenne = total / len(all_notes)
        data.append(["Moyenne", f"{moyenne:.2f}"])
        tbl = Table(data, colWidths=[320, 100])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2563eb")),
            ("TEXTCOLOR",(0,0),(-1,0), colors.white),
            ("ALIGN",(0,0),(-1,-1),"CENTER"),
            ("GRID",(0,0),(-1,-1),0.5, colors.white)
        ]))
        elements.append(tbl)
        doc = SimpleDocTemplate(path, pagesize=A4)
        doc.build(elements)
        QMessageBox.information(self, "Bulletin", f"PDF généré : {path}")

    def generate_bulletin_annuel(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.information(self, "Bulletin", "Sélectionnez une ligne (élève)")
            return
        code = self.table.item(r, 0).text()

        # Récupérer toutes les notes de l'élève
        all_notes = [n for n in db.read_all(NOTES_FILE) if str(n[0]) == str(code) and len(n) > 5 and n[5] not in (None, "")]
        if not all_notes:
            QMessageBox.information(self, "Bulletin", "Aucune note pour cet élève")
            return

        eleve = next((e for e in db.read_all(ELEVE_FILE) if str(e[0]) == str(code)), None)
        if not eleve:
            QMessageBox.warning(self, "Bulletin", "Élève introuvable")
            return

        os.makedirs("bulletins", exist_ok=True)
        path = f"bulletins/Bulletin_{code}_Annuel.pdf"

        styles = getSampleStyleSheet()
        elements = [
            Paragraph(f"<b>Bulletin Annuel</b>", styles["Title"]),
            Paragraph(f"Élève : {eleve[1]} {eleve[2]}", styles["Normal"]),
            Paragraph(f"Classe : {eleve[3] if len(eleve) > 3 else ''}", styles["Normal"]),
            Spacer(1,12)
        ]

        # Calculer les moyennes par matière et par trimestre
        matieres = {}
        for n in all_notes:
            mat = n[3]
            tri = int(float(n[5]))
            note = float(n[4])
            if mat not in matieres:
                matieres[mat] = {}
            if tri not in matieres[mat]:
                matieres[mat][tri] = []
            matieres[mat][tri].append(note)

        data = [["Matière", "Moyenne T1", "Moyenne T2", "Moyenne T3", "Moyenne Annuelle"]]
        total_annee = 0
        nb_matieres = 0

        for mat, tris in matieres.items():
            moy_tri = []
            for t in range(1, 4):
                notes_tri = tris.get(t, [])
                moy = sum(notes_tri)/len(notes_tri) if notes_tri else 0
                moy_tri.append(moy)
            moy_annee = sum(moy_tri)/3
            data.append([mat] + [f"{m:.2f}" for m in moy_tri] + [f"{moy_annee:.2f}"])
            total_annee += moy_annee
            nb_matieres += 1

        moy_gen = total_annee/nb_matieres if nb_matieres else 0
        data.append(["Moyenne Générale", "", "", "", f"{moy_gen:.2f}"])

        tbl = Table(data, colWidths=[180, 80, 80, 80, 80])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2563eb")),
            ("TEXTCOLOR",(0,0),(-1,0), colors.white),
            ("ALIGN",(0,0),(-1,-1),"CENTER"),
            ("GRID",(0,0),(-1,-1),0.5, colors.white)
        ]))
        elements.append(tbl)
        doc = SimpleDocTemplate(path, pagesize=A4)
        doc.build(elements)
        QMessageBox.information(self, "Bulletin", f"PDF généré : {path}")
