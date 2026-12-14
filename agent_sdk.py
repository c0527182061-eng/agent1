from openai import APIError, OpenAI

from agent_api import MODEL, TOOL, main


def ask_model_sdk(messages, api_key):
    client = OpenAI(api_key=api_key, timeout=30.0, max_retries=0)

    completion = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=[TOOL],
        parallel_tool_calls=False,
    )

    return completion.choices[0].message.model_dump()


if __name__ == "__main__":
    try:
        main(send_to_model=ask_model_sdk)
    except (APIError, ValueError) as error:
        print(f"לא הצלחנו להפיק את הדוח: {error}")