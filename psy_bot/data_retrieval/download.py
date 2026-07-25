import argparse


import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import re
from data.wiki_terms import therapy_keywords


def retrieve_from_wiki(page_keywords, data_path):
    for page_keyword in page_keywords:
        print(quote(page_keyword))
        url = f"https://de.wikipedia.org/wiki/{quote(page_keyword)}"

        headers = {
            "User-Agent": "GermanPsychLM/0.1 (your@email.com)"
        }

        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        if response.status_code != 200:
            print(f"{page_keyword}: {response.status_code}")
            continue


        content = soup.find("div", {"id": "mw-content-text"})
        cleaned_content = content.get_text(separator="\n", strip=True)


        filename = re.sub(r'[\\/*?:"<>|]', "_", page_keyword)
        with open(f'{data_path}/{filename}.txt', 'w', encoding="utf-8") as f:
            f.write(cleaned_content)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="Download articles from wikipedia."
    )
    parser.add_argument(
        "--output_data_path",
        "-o",
        required=True,
        type=str,
        help="Output data path for the scraped articles"
    )

    args = parser.parse_args()
    retrieve_from_wiki(therapy_keywords, args.output_data_path)

