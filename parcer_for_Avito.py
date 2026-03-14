import random
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class Avito_item:
    def __init__(self, title, price, link):
        self.title = title
        self.price = price
        self.link = link


options = uc.ChromeOptions()
options.add_argument('--window-size=2560,1440')
driver = uc.Chrome(options=options, version_main=132)

try:
    print("Открываю Авито...")
    driver.get("https://www.avito.ru/")
    time.sleep(3)

    print("Ищу строку поиска...")
    search_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '[data-marker="search-form/suggest/input"]'))
    )
    search_input.send_keys("iphone 15")
    time.sleep(random.uniform(0.5, 1.5))
    search_input.send_keys(Keys.ENTER)

    print("Жду загрузки карточек товаров...")
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '[data-marker="item"]'))
    )

    items = driver.find_elements(By.CSS_SELECTOR, '[data-marker="item"]')
    print(f"Найдено товаров на странице: {len(items)}")

    min_price = 30000
    max_price = 100000
    found = 0
    avito_items_list = []
    for idx, item in enumerate(items, 1):
        time.sleep(random.uniform(0.3, 1.0))

        try:
            price_element = item.find_element(By.CSS_SELECTOR, '[data-marker="item-price"]')
            price_text = price_element.text.strip()
            digits = ''.join(filter(str.isdigit, price_text))
            numeric_price = int(digits) if digits else 0
            title_text = "Без названия"
            link = None

            try:
                title_element = item.find_element(By.CSS_SELECTOR, '[data-marker="item-title"]')
                title_text = title_element.text.strip()
                link = title_element.get_attribute("href")
            except:
                try:
                    title_element = item.find_element(By.CSS_SELECTOR, 'a[href*="/"]')
                    link = title_element.get_attribute("href")
                    # Пробуем взять текст из найденного элемента
                    title_text = title_element.text.strip() or "Заголовок не найден"
                except:
                    print(f"Товар {idx}: не удалось найти ссылку или заголовок")
                    continue

            if link and not link.startswith("http"):
                link = "https://www.avito.ru" + link
            if min_price <= numeric_price <= max_price and link:
                new_item = Avito_item(title_text, numeric_price, link)
                avito_items_list.append(new_item)
                print(f"Добавлен: {title_text[:30]}... | {numeric_price} руб.")

        except Exception as e:
            print(f"Ошибка при обработке товара {idx}: {e}")

    sorted_items = sorted(avito_items_list, key=lambda x: x.price)
    print("\n" + "=" * 50)
    print(f"ИТОГОВЫЙ СПИСОК (Найдено: {len(sorted_items)})")
    print("=" * 50)

    file_name = "avito_results.txt"

    with open(file_name, "w", encoding="utf-8") as file:
        file.write("=" * 50 + "\n")
        file.write(f"ОТЧЕТ ПО ПОИСКУ (Найдено: {len(sorted_items)})\n")
        file.write("=" * 50 + "\n\n")

        if not sorted_items:
            file.write("Ни одного товара в заданном диапазоне не найдено.\n")
        else:
            for i, item in enumerate(sorted_items, 1):
                line = f"{i}. [{item.price} руб.] {item.title}\n   Ссылка: {item.link}\n\n"
                file.write(line)


                print(f"Записано в файл: {item.title[:30]}...")

    print(f"\nГотово! Все результаты сохранены в файл: {file_name}")

    if not sorted_items:
        print("Ни одного товара в заданном диапазоне не найдено.")

except Exception as e:
    print(f"Процесс прерван ошибкой: {e}")

finally:
    print("Закрываю браузер через 10 секунд...")
    time.sleep(10)
    driver.quit()