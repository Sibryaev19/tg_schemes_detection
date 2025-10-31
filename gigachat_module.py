from gigachat import GigaChat
import logging

logger = logging.getLogger("tg_app.giga")

class FraudClassifier:
    def __init__(self, api_key, imitation=True):
        self.api_key = api_key
        self.imitation = imitation

        self.client = None

    def connect(self):
        if not self.imitation:
            try:
                self.client = GigaChat(
                    credentials=self.api_key,
                    verify_ssl_certs=False
                )
                logger.info("Подключение к GigaChat прошло успешно!")
                return 0
            except Exception as e:
                self.imitation = True
                logger.warning(f"Ошибка подключения к Gigachat: {e}!")
        logger.info("Режим имитации проверки сообщений GigaChat!")

    def detect_fraud(self, text_list):
        true_list = [True] * len(text_list)
        result = []
        if not self.imitation:
            prompt = """
            Привет. Проанализируй несколько текстов. Выбери тексты, которые потенциально можно отнести к мошенническим схемам, попытке обмана пользователя или 
            к использованию уязвимостей. Ниже будут представлено некое количество пронумерованных текстов. 
            Каждому тексту сопоставь одно число: 0 или 1. 1 если присутствует хотя бы небольшая вероятность того, что текст относится к правилу выше.
            0 - если совсем не соответствует.
            В качестве ответы выведи ИСКЛЮЧИТЕЛЬНО значения для каждого из текстов в порядке их следования. Раздели их запятыми без пробелов. 
            То есть в ответе будет только строчка вида: 0,1,1,0,0,... (число цифр строго равно числу текстов)
            """
            for i, text in enumerate(text_list):
                prompt += f"Текст {i+1}: {text}\n"

            try:
                response = self.client.chat(prompt)
                response = response.choices[0].message.content
                print(response)
                for char in response:
                    if char == '1':
                        result.append(True)
                    elif char == '0':
                        result.append(False)
            except Exception as e:
                logger.warning(f"Ошибка работы Gigachat: {e}!")

        if len(text_list) >= len(result) > 0:
            logger.info("Тексты успешно проверены!")
            return result[:len(text_list)]
        else:
            logger.info("Имитация проверки текстов!")
            return true_list
