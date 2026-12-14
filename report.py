from html import escape
from pathlib import Path

from settlement import settle_expenses


def create_report(transfers: list[dict], output_path: Path) -> Path:
    rows = []

    for transfer in transfers:
        sender = escape(transfer["from"])
        recipient = escape(transfer["to"])
        shekels, agorot = divmod(transfer["amount_agorot"], 100)

        rows.append(
            f"<tr><td>{sender}</td><td>{recipient}</td>"
            f'<td><bdi>{shekels}.{agorot:02d}</bdi> ₪</td></tr>'
        )

    table_rows = "\n".join(rows)
    if not table_rows:
        table_rows = '<tr><td colspan="3">אין צורך בהחזרים</td></tr>'

    page = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
    <meta charset="utf-8">
    <title>חלוקת הוצאות</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 650px;
                margin: 40px auto; padding: 0 16px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ border: 1px solid #aaa; padding: 12px; text-align: right; }}
        th {{ background: #f0f0f0; }}
        button {{ margin-top: 20px; padding: 8px 16px; }}
        @media print {{ button {{ display: none; }} }}
    </style>
</head>
<body>
    <h1>חלוקת הוצאות</h1>
    <table>
        <thead>
            <tr><th>מי מחזירה</th><th>למי</th><th>סכום</th></tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
    <button type="button" onclick="window.print()">הדפסה</button>
</body>
</html>
"""

    output_path.write_text(page, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    paid_agorot = {"חיה": 12_000, "דנה": 6_000, "מיכל": 0}
    transfers = settle_expenses(paid_agorot)
    report_path = create_report(transfers, Path("refund_report.html"))
    print(f"הדוח נוצר כאן: {report_path.resolve()}")