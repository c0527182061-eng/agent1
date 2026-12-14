import json
import os
from pathlib import Path
from dotenv import load_dotenv
import requests

from report import create_report
from settlement import settle_expenses


API_URL = "https://api.openai.com/v1/chat/completions"
MODEL = "gpt-4o-mini"

INSTRUCTIONS = """
את סוכנת לחלוקה שווה של הוצאות בין חברות.
כשיש מספיק מידע, קראי לכלי settle_expenses.
כללי כל משתתפת פעם אחת, גם אם שילמה 0.
אם משתתפת שילמה על כמה דברים, חברי את הסכומים שלה.
המירי שקלים לאגורות שלמות: 60.50 ש"ח הם 6050 אגורות.
אם חסר שם או סכום ולא ברור מהו, שאלי שאלת הבהרה בעברית.
"""

TOOL = {
    "type": "function",
    "function": {
        "name": "settle_expenses",
        "description": "מחשב מי צריכה להחזיר למי בחלוקה שווה.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "participants": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "paid_agorot": {"type": "integer"},
                        },
                        "required": ["name", "paid_agorot"],
                        "additionalProperties": False,
                    },
                },
            },
            "required": ["participants"],
            "additionalProperties": False,
        },
    },
}


def ask_model(messages, api_key):
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": MODEL,
            "messages": messages,
            "tools": [TOOL],
            "parallel_tool_calls": False,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]


def main(send_to_model=ask_model):
    load_dotenv(Path(__file__).resolve().with_name(".env"))
    api_key = os.getenv("OPENAI_API_KEY")

    messages = [{"role": "system", "content": INSTRUCTIONS}]
    prompt = "כתבי מי השתתפה וכמה כל אחת שילמה: "

    while True:
        user_text = input(prompt).strip()
        if not user_text:
            return

        messages.append({"role": "user", "content": user_text})
        message = send_to_model(messages, api_key)
        tool_calls = message.get("tool_calls") or []

        if not tool_calls:
            clarification = message.get("content") or "אפשר לפרט את ההוצאות?"
            print(clarification)
            messages.append({"role": "assistant", "content": clarification})
            prompt = "תשובה או Enter לסיום: "
            continue

        arguments = json.loads(tool_calls[0]["function"]["arguments"])
        paid_agorot = {}

        for participant in arguments["participants"]:
            name = participant["name"].strip()
            amount = participant["paid_agorot"]

            if not name or name in paid_agorot or type(amount) is not int or amount < 0:
                raise ValueError("כל משתתפת צריכה שם ייחודי וסכום תקין באגורות.")

            paid_agorot[name] = amount

        transfers = settle_expenses(paid_agorot)
        report_path = create_report(transfers, Path("refund_report.html"))
        print(f"הדוח נוצר כאן: {report_path.resolve()}")
        return


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError) as error:
        print(f"לא הצלחנו להפיק את הדוח: {error}")