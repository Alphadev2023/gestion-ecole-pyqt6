import openpyxl
import os

def ensure_file(filename, headers):
    """Crée le fichier s'il n'existe pas ou met à jour les en-têtes s'il manque des colonnes"""
    if not os.path.exists(filename):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(headers)
        wb.save(filename)
    else:
        wb = openpyxl.load_workbook(filename)
        ws = wb.active
        existing_headers = [cell.value for cell in ws[1]]

        # Si les en-têtes ne correspondent pas, on les met à jour
        if existing_headers != headers:
            for i, h in enumerate(headers, start=1):
                ws.cell(row=1, column=i).value = h
            wb.save(filename)

        # Si des lignes n'ont pas assez de colonnes, on complète avec des valeurs par défaut
        for row in ws.iter_rows(min_row=2, values_only=False):
            if len(row) < len(headers):
                for i in range(len(row), len(headers)):
                    ws.cell(row=row[0].row, column=i + 1).value = "1" if headers[i] == "Trimestre" else ""
        wb.save(filename)


def read_all(filename):
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        data.append(list(row))
    return data


def append_row(filename, row_data):
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    ws.append(row_data)
    wb.save(filename)


def write_all(filename, headers, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(headers)
    for row in rows:
        ws.append(row)
    wb.save(filename)
