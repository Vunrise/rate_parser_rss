from bs4 import BeautifulSoup
from datetime import datetime
import undetected_chromedriver as uc
import time
from datetime import datetime, timedelta
from ftplib import FTP
import config


def generate_rss():
    options = uc.ChromeOptions()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')

    driver = uc.Chrome(options=options)
    driver.get("https://exnode.ru/")
    time.sleep(6)

    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    rows = soup.find_all('div', class_='Table_body__el__IK40q')

    items = []
    for row in rows[:3]:
        price_container = row.find('div', class_='Table_body__amount____C1r')
        price_tag = price_container.find('p') if price_container else None
        price_text = price_tag.contents[0].strip() if price_tag else "[цена не найдена]"
        price_int = round(float(price_text), 2)

        name_block = row.find('p', class_='Table_body__el__name__9fI44')
        name = name_block.get_text(" ", strip=True) if name_block else "[обменник не найден]"

        moscow_time = (datetime.utcnow() + timedelta(hours=3)).strftime("%a, %d %b %Y %H:%M:%S +0300")
        short_time = (datetime.utcnow() + timedelta(hours=3)).strftime("%d %b %H:%M")

        items.append({
            "title": f"{price_int}\n{name}\n{short_time}",
            "description": f"{name}",
            "pubDate": moscow_time
        })

    rss = '<?xml version="1.0" encoding="UTF-8" ?>\n<rss version="2.0">\n<channel>\n'
    rss += '<title>Exnode Курсы</title>\n<link>https://exnode.ru/</link>\n<description>Обновление лучших курсов</description>\n'

    for item in items:
        rss += f"<item>\n<title>{item['title']}</title>\n"
        rss += f"<description>{item['description']}</description>\n"
        rss += f"<pubDate>{item['pubDate']}</pubDate>\n"
        rss += "<link>https://exnode.ru/</link>\n</item>\n"

    rss += "</channel>\n</rss>"

    with open("rss.xml", "w", encoding="utf-8") as f:
        f.write(rss)

    print("RSS обновлён")


def upload_via_ftp():
    ftp_host = config.ftp_host
    ftp_user = config.ftp_user
    ftp_pass = config.ftp_pass
    remote_path = config.remote_path

    with FTP(ftp_host) as ftp:
        ftp.login(ftp_user, ftp_pass)
        with open("rss.xml", "rb") as f:
            ftp.storbinary(f"STOR " + remote_path, f)

    print("Файл загружен по FTP")


if __name__ == "__main__":
    generate_rss()
    upload_via_ftp()
