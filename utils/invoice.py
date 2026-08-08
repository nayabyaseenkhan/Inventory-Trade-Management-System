from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_invoice_pdf(
    invoice,
    items
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    elements = []

    # =====================================================
    # COMPANY HEADER
    # =====================================================

    elements.append(
        Paragraph(
            "<b>NEXORA TRADERS</b>",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Wholesale Inventory & Trade Management System",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 10))

    # =====================================================
    # INVOICE INFORMATION
    # =====================================================

    invoice_info = [
        [
            Paragraph(
                f"<b>Invoice:</b> "
                f"{invoice['invoice_number']}",
                styles["Normal"]
            ),
            Paragraph(
                f"<b>Date:</b> "
                f"{invoice['invoice_date']}",
                styles["Normal"]
            )
        ],
        [
            Paragraph(
                f"<b>Customer:</b> "
                f"{invoice['customer_name']}",
                styles["Normal"]
            ),
            ""
        ]
    ]

    info_table = Table(
        invoice_info,
        colWidths=[90 * mm, 80 * mm]
    )

    info_table.setStyle(
        TableStyle([
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )
        ])
    )

    elements.append(info_table)

    elements.append(Spacer(1, 10))

    # =====================================================
    # ITEMS TABLE
    # =====================================================

    table_data = [
        [
            "Product",
            "Qty",
            "Price",
            "Total"
        ]
    ]

    for item in items:

        table_data.append(
            [
                item["product_name"],
                str(item["quantity"]),
                f"₹{item['selling_price']:,.2f}",
                f"₹{item['total_amount']:,.2f}"
            ]
        )

    items_table = Table(
        table_data,
        colWidths=[
            80 * mm,
            20 * mm,
            35 * mm,
            35 * mm
        ]
    )

    items_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "ALIGN",
                (1, 1),
                (-1, -1),
                "RIGHT"
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )
        ])
    )

    elements.append(items_table)

    elements.append(Spacer(1, 15))

    # =====================================================
    # TOTALS
    # =====================================================

    totals = [
        [
            "Subtotal",
            f"₹{invoice['subtotal']:,.2f}"
        ],
        [
            "Discount",
            f"₹{invoice['discount']:,.2f}"
        ],
        [
            "Tax",
            f"₹{invoice['tax']:,.2f}"
        ],
        [
            "<b>Grand Total</b>",
            f"<b>₹{invoice['grand_total']:,.2f}</b>"
        ]
    ]

    totals_table = Table(
        [
            [
                Paragraph(row[0], styles["Normal"]),
                Paragraph(row[1], styles["Normal"])
            ]
            for row in totals
        ],
        colWidths=[
            120 * mm,
            50 * mm
        ]
    )

    totals_table.setStyle(
        TableStyle([
            (
                "ALIGN",
                (1, 0),
                (1, -1),
                "RIGHT"
            ),
            (
                "LINEABOVE",
                (0, -1),
                (-1, -1),
                1,
                colors.black
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                5
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                5
            )
        ])
    )

    elements.append(totals_table)

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "Thank you for your business!",
            styles["Normal"]
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer