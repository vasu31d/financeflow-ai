from io import BytesIO
from fpdf import FPDF

from services.report_service import ReportService


class PDFReportService:

    @staticmethod
    def generate_dashboard_pdf(report: dict):

        pdf = FPDF()

        pdf.set_auto_page_break(True, margin=15)

        pdf.add_page()

        pdf.set_font("Arial", "B", 18)
        pdf.cell(0, 12, "FinanceFlow AI Report", ln=True)

        pdf.ln(5)

        pdf.set_font("Arial", "", 12)

        dashboard = report["dashboard"]

        pdf.cell(
            0,
            8,
            f"Income : ₹{dashboard['total_income']}",
            ln=True,
        )

        pdf.cell(
            0,
            8,
            f"Expense : ₹{dashboard['total_expense']}",
            ln=True,
        )

        pdf.cell(
            0,
            8,
            f"Cash Flow : ₹{dashboard['cash_flow']}",
            ln=True,
        )

        pdf.ln(10)

        health = report["financial_health"]

        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Financial Health", ln=True)

        pdf.set_font("Arial", "", 12)

        pdf.cell(
            0,
            8,
            f"Score : {health['score']}",
            ln=True,
        )

        pdf.cell(
            0,
            8,
            f"Status : {health['status']}",
            ln=True,
        )

        pdf.ln(10)

        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Recommendations", ln=True)

        pdf.set_font("Arial", "", 12)

        for recommendation in health["recommendations"]:
            pdf.multi_cell(
                0,
                8,
                f"- {recommendation}",
            )

        output = BytesIO()

        output.write(pdf.output(dest="S").encode("latin1"))

        output.seek(0)

        return output