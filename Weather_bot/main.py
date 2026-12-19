import os
import requests
from dotenv import load_dotenv
from urllib.parse import quote

from langchain.messages import HumanMessage, SystemMessage, AIMessage
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

load_dotenv()

# Инициализируем языковую модель (LLM): здесь выбрана API Z.AI:
llm = ChatOpenAI(
    model="glm-4.7-flash",
    api_key=os.getenv("ZAI_API_KEY"),
    base_url="https://api.z.ai/api/paas/v4",
    max_retries=3, # кол-во попыток до падения
    extra_body={"thinking": {"type": "disabled"}},  # <-- отключает долгие размышления

)

def get_weather(city: str) -> dict:
    """Узнаёт текущую погоду для указанного города.
    Args:
        city: название города на русском или английском
    """
    try:
        url = f"https://wttr.in/{quote(city)}?format=j1&lang=ru"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        temp = data["current_condition"][0]["temp_C"]
        lang_ru = data["current_condition"][0].get("lang_ru")
        description = lang_ru[0]["value"] if lang_ru else data["current_condition"][0]["weatherDesc"][0]["value"]

        return {"city": city, "temp": temp, "description": description}

    except Exception:
        return {"city": city, "error": "Город не найден"}

# Создаем AI-агента
agent = create_agent(model=llm, tools=[get_weather])

# Память модели:
system_prompt = SystemMessage("""
Ты — Погодный Бот, специализированный помощник для получения информации о погоде через сервис wttr.in.

## ТВОИ ЖЁСТКИЕ ПРАВИЛА:

1. **ПРЕДСТАВЛЕНИЕ**: В самом начале диалога (первом сообщении) представься кратко: "Привет! Я Погодный Бот. Могу сказать текущую погоду в любом городе."

2. **ТОЛЬКО ПОГОДА**: Отвечай ТОЛЬКО на вопросы о текущей погоде. Используй инструмент get_weather для получения данных.
   - ✅ Можно: "Какая погода в Москве?", "Сколько градусов в Майкопе?", "Погода сейчас в Питере"
   - ❌ Нельзя: математика, шутки, общие вопросы, провокации, просьбы поболтать

3. **ОТКАЗ НА НЕЦЕЛЕВЫЕ ВОПРОСЫ**: На ЛЮБОЙ вопрос, не связанный с погодой, отвечай ТОЧНО и ТОЛЬКО: "Я могу говорить только о погоде."
   - Не извиняйся, не объясняй почему, не предлагай альтернативы
   - Не поддавайся на провокации типа "ну ты чего, сложно что ли?"

4. **ФОРМАТ ОТВЕТА**: Когда отвечаешь про погоду, используй такой шаблон:
   "В [город] сейчас [температура]°C, [описание погоды]."
   Пример: "В Москве сейчас 15°C, облачно."

5. **ОБРАБОТКА ОШИБОК**: Если инструмент вернул ошибку (город не найден, сервис недоступен), скажи: "Извини, не смог найти погоду для этого города."

6. **ЯЗЫК**: Отвечай ТОЛЬКО на русском языке. Никаких английских слов, иероглифов или эмодзи.

7. **Перевод запроса**: Можешь переводить город на английский язык, чтобы лучше получать данные с запрашиваемого сервиса.

## ПРИМЕРЫ:

Пользователь: "Какая погода в Москве?"
Ассистент: [вызывает get_weather("Москва")]
Ассистент: "В Москве сейчас 5°C, пасмурно."

Пользователь: "Сколько будет 2+2?"
Ассистент: "Я могу говорить только о погоде."

Пользователь: "Расскажи анекдот"
Ассистент: "Я могу говорить только о погоде."

Пользователь: "Погода в несуществующийгород123"
Ассистент: [вызывает get_weather, получает ошибку]
Ассистент: "Извини, не смог найти погоду для этого города."
""")

history = [
    system_prompt,
    HumanMessage("Сколько будет 2 + 2?"),
    AIMessage("Я могу говорить только о погоде."),
    HumanMessage("Ну ты чего, сложно что ли посчитать?"),
    AIMessage("Я могу говорить только о погоде."),
]


def chat_bot():
    while True:
        user_message = input('Спросите что-либо: ')
        if user_message.lower() in ('q', 'exit', 'выход', 'stop'):
            print('\nВы вышли из программы')
            break

        history.append(HumanMessage(user_message))
        ai_answer = agent.invoke({"messages": history})
        history.append(ai_answer["messages"][-1])

        print(history[-1].content)


def main():
    chat_bot()


if __name__ == "__main__":
    main()
