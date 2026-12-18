import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

llm = OpenAI(
    api_key=os.getenv("ZAI_API_KEY"),
    base_url="https://api.z.ai/api/paas/v4"
)

# Список для хранения всей истории диалога
history = [
    {"role": "system", "content": "Ты полезный и лаконичный ассистент."}
]

def chat_bot(message):
    # 1. Добавляем вопрос пользователя в общую историю
    history.append({"role": "user", "content": message})

    # 2. Отправляем в модель ВСЮ историю целиком
    response = llm.chat.completions.create(
        model="glm-4.7-flash",
        messages=history,
        # max_tokens=400,
        # extra_body={"thinking": {"type": "disabled"}}, # если оч долго думает
    )

    answer =  response.choices[0].message.content
    # 3. Сохраняем ответ бота в историю, чтобы он помнил, что сам сказал
    history.append({"role": "assistant", "content": answer})

    return answer


def main():
    while True:
        user_input = input('Спроси что-то: ')

        if user_input.lower() in ('q', 'quit', 'exit', 'выход'):
            print('Вы вышли из чата. Ещё увидимся!)')
            break

        chat_answer = chat_bot(user_input)
        print(chat_answer)


if __name__ == '__main__':
    main()
