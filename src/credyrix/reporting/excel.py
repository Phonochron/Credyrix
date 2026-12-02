"""Generate a navigable, aggregate-only Excel workbook."""

from datetime import datetime
from io import BytesIO

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.axis import DateAxis
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.table import Table, TableStyleInfo

from credyrix.reporting.exports import fields_for, plain_value
from credyrix.reporting.templates import TITLES

FORMULA = '=IF(B7=0,"",B6/B7)'


def excel_value(field, value):
    if field in ("month", "as_of") and value is not None:
        return datetime.fromisoformat(value)
    return plain_value(value)


def format_for(field, label, value):
    if isinstance(value, datetime):
        return "yyyy-mm-dd"
    if field == "value":
        field = str(label).lower().replace(" ", "_")
    if isinstance(value, (int, float)) and (
        field.endswith(("_share", "_rate", "_precision", "_auc"))
        or field == "label_coverage"
    ):
        return "0.00%"
    if "_ntd" in field and isinstance(value, (int, float)):
        return '#,##0.00 "NTD"'
    if field.endswith("_cents") and isinstance(value, (int, float)):
        return '#,##0 "cents"'
    return "#,##0" if isinstance(value, int) else "General"


def write_workbook(tables):
    book = Workbook()
    book.remove(book.active)
    for index, (key, records) in enumerate(tables.items(), 1):
        title = TITLES[key]
        sheet = book.create_sheet(title)
        sheet.sheet_view.showGridLines = False
        sheet["A2"] = title
        sheet["A2"].font = Font(name="Calibri", size=14, bold=True, color="743A2B")
        sheet["A3"] = (
            "Return to first worksheet"
            if index > 1
            else "See Report Metadata for sources and scope"
        )
        target = book.sheetnames[0] if index > 1 else "Report Metadata"
        sheet["A3"].hyperlink = Hyperlink(ref="A3", location=f"'{target}'!A2")
        fields = fields_for(key, records)
        for column, field in enumerate(fields, 1):
            header = sheet.cell(5, column, field)
            header.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            header.fill = PatternFill("solid", fgColor="87452F")
            header.alignment = Alignment(horizontal="center")
            widths = [len(str(plain_value(row.get(field)) or "")) for row in records]
            sheet.column_dimensions[get_column_letter(column)].width = min(
                64, max(14, len(field) + 3, max(widths, default=0) + 2)
            )
        for line, record in enumerate(records, 6):
            for column, field in enumerate(fields, 1):
                value = excel_value(field, record.get(field))
                cell = sheet.cell(line, column, value)
                if isinstance(value, str):
                    cell.data_type = "s"
                cell.font = Font(name="Calibri", size=10, color="392923")
                cell.alignment = Alignment(
                    vertical="center",
                    wrap_text=isinstance(value, str) and len(value) > 55,
                )
                cell.number_format = format_for(
                    field, next(iter(record.values())), value
                )
                if line % 2 == 0:
                    cell.fill = PatternFill("solid", fgColor="FBEEE3")
            if any(isinstance(v, str) and len(v) > 55 for v in record.values()):
                sheet.row_dimensions[line].height = 48
        sheet.freeze_panes = "B6"
        if records:
            table = Table(
                displayName=f"Credyrix{index}",
                ref=f"A5:{get_column_letter(len(fields))}{5 + len(records)}",
            )
            table.tableStyleInfo = TableStyleInfo(
                name="TableStyleLight1", showRowStripes=False
            )
            sheet.add_table(table)
        if key == "executive_summary":
            sheet["A11"] = "Excel check: defaults / labeled clients"
            sheet["B11"] = FORMULA
            sheet["B11"].number_format = "0.00%"
            sheet.conditional_formatting.add(
                "B11",
                CellIsRule(
                    operator="notEqual",
                    formula=["B8"],
                    fill=PatternFill("solid", fgColor="FFE0D1"),
                ),
            )
        if key == "monthly_payment_metrics" and records:
            chart = BarChart()
            chart.title = "Positive repayment status by month"
            chart.x_axis = DateAxis(
                crossAx=chart.y_axis.axId, numFmt="mmm yyyy", axPos="b"
            )
            chart.y_axis.crossAx = chart.x_axis.axId
            chart.y_axis.title = "Client-month records"
            column = fields.index("positive_status_rows") + 1
            chart.add_data(
                Reference(sheet, min_col=column, min_row=5, max_row=5 + len(records)),
                titles_from_data=True,
            )
            chart.set_categories(
                Reference(sheet, min_col=1, min_row=6, max_row=5 + len(records))
            )
            chart.series[0].graphicalProperties.solidFill = "B95C35"
            chart.legend = None
            sheet.add_chart(chart, "B" + str(8 + len(records)))
    output = BytesIO()
    book.save(output)
    result = output.getvalue()
    validate_workbook(result, tables)
    return result


def validate_workbook(content, tables):
    book = load_workbook(BytesIO(content))
    if book.sheetnames != [TITLES[key] for key in tables]:
        raise ValueError("Workbook worksheet inventory does not match the report.")
    for key, rows in tables.items():
        sheet = book[TITLES[key]]
        fields = fields_for(key, rows)
        for line, row in enumerate(rows, 6):
            for column, field in enumerate(fields, 1):
                expected = excel_value(field, row.get(field))
                actual = sheet.cell(line, column)
                if actual.data_type == "f" or (
                    actual.value != expected
                    and not (
                        isinstance(expected, float)
                        and isinstance(actual.value, (int, float))
                        and abs(actual.value - expected)
                        <= max(1e-12, abs(expected) * 1e-14)
                    )
                    and not (expected == "" and actual.value is None)
                ):
                    raise ValueError(f"Workbook content mismatch in {sheet.title}.")
    if "executive_summary" in tables:
        summary = book["Executive Summary"]
        defaults, labeled, authoritative = (
            summary[f"B{row}"].value for row in (6, 7, 8)
        )
        expected = defaults / labeled if labeled else None
        if summary["B11"].value != FORMULA or expected != authoritative:
            raise ValueError(
                "Workbook demonstration formula failed independent validation."
            )
