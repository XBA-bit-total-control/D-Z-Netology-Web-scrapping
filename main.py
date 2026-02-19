from bs4 import BeautifulSoup
from tqdm import tqdm
import requests
import re


print(" Запуск программы ".center(60, "-"))

# Вопросы по методу поиска
question_1 = input("""Искать слова стоящие отдельно или также входящие в состав других?
Введите пожалуйста 0 или 1 соответственно: """)

print(" ~ - ~ " * 9)

question_2 = input("""Слова искать внутри статей или только в заголовках и описании?
Введите пожалуйста 2 или 3 соответственно: """)

print(" ~ - ~ " * 9)

KEYWORDS = ['дизайн', 'фото', 'web', 'python']

found_list = []

pattern = r""

# Обработка первого ответа пользователя
if question_1 == "0":
    for word in range(len(KEYWORDS)):
        if word != len(KEYWORDS) - 1:
            pattern += r"\s+" + KEYWORDS[word] + r"(\s|\W)|"
        else:
            pattern += r"\s+" + KEYWORDS[word] + r"(\s|\W)"
else:
    for word in range(len(KEYWORDS)):
        if word != len(KEYWORDS) - 1:
            pattern += KEYWORDS[word] + "|"
        else:
            pattern += KEYWORDS[word]

try:
    # Отправка get-запроса
    main_page = requests.get("https://habr.com/ru/articles/").text

    # Создание "объекта-супа" для работы с ним
    soap = BeautifulSoup(main_page, features="lxml")

    # Сбор всех статей отдельно
    articles_list = soap.find_all("article")

    # Перебор каждой статьи и её проверка на наличие искомых слов
    for article in tqdm(articles_list):
        # Поиск содержимого
        link = "https://habr.com" + article.find("a", class_="tm-article-datetime-published")["href"]
        header = article.find("h2").find("span").text
        time = article.find("time")["title"]
        full_info = header

        # Обработка второго ответа пользователя
        if question_2 == "2":
            new_page = requests.get(link)
            opt_soap = BeautifulSoup(new_page.text, features="lxml")
            art_content = opt_soap.find("body").text

            full_info += art_content
        else:
            # Объединение для разового поиска
            description = article.find_all("p")
            for text in description:
                full_info += " " + text.text

        # Проверка наличия слов
        if re.findall(pattern, full_info, flags=re.IGNORECASE):
            found_list.append(f"<{time}> – <{header}> – <{link}>")

# Небольшая обработка ошибок
except requests.exceptions.ConnectTimeout as error:
    raise error("Сервер долго отвечает - получить данные не получилось")

except Exception as error:
    raise error("Ошибка в исполнении кода")

# Обработка найденных значений
if found_list:
    print("Найдено:")
    for rec in found_list:
        print("    ", rec)
else:
    print("Совпадений не найдено(")

print(" Конец исполнения программы ".center(60, "-"))
