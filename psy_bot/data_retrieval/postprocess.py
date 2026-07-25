"""Module to postprocess scraped data"""

import argparse
import re
import unicodedata
import os
import json

def normalize(text):
    """Normalizes based on unicodedata NFKC"""
    text = unicodedata.normalize("NFKC", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean(text):
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"[ ]+", " ", text)

    text = (
        text.replace("ä", "ae")
            .replace("ö", "oe")
            .replace("ü", "ue")
            .replace("Ä", "Ae")
            .replace("Ö", "Oe")
            .replace("Ü", "Ue")
            .replace("ß", "ss")
    )

    # Keep letters, spaces, commas, periods, question marks and exclamation marks
    text = re.sub(r"[^A-Za-z .,?!\n]", "", text)

    # Remove spaces before punctuation
    text = re.sub(r"\s+([.,?!])", r"\1", text)

    # Ensure exactly one space after punctuation (except before newline/end)
    text = re.sub(r"([.,?!])\s*", r"\1 ", text)

    # Ensure exactly one space before punctuation (except before newline/end)
    text = re.sub(r"\s*([.,?!])", r" \1", text)

    # Remove spaces before newlines
    text = re.sub(r" +\n", "\n", text)

    # Collapse multiple spaces again
    text = re.sub(r" {2,}", " ", text)


    return text.strip()


def postprocess_text(text, file_name) -> dict[str, str]:
    """Transforms text into dict for jsonl storage"""
    text = normalize(text)
    text = clean(text)
    text_dict = {
        "file_name": file_name, 
        "text": text
    }
    return text_dict

def read_text(file):
    with open(file, "r") as f:
        text = f.read()
    return text

def read_jsonl(path):

    data = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            data.append(json.loads(line))
    return data



def clean_store_articles(files_data_path, output_jsonl_path):

    files = os.listdir(files_data_path)

    with open(output_jsonl_path, "w", encoding="utf-8") as out:

        for file in files:
            if file.startswith('.'):
                continue

            path = os.path.join(files_data_path, file)
            try:
                text = read_text(path)
            except:
                print(f'problem with file {file}')
            text_dict = postprocess_text(text, file)

            json.dump(text_dict, out, ensure_ascii=False)
            out.write("\n")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
            description="Download articles from wikipedia."
    )

    parser.add_argument(
            "--input_data_path",
            "-i",
            required=True,
            type=str,
            help="Input data path where all the scraped articles are stored"
    )
    parser.add_argument(
        "--output_data_path",
        "-o",
        required=True,
        type=str,
        help="Output data path for the jsonl file"
    )

    args = parser.parse_args()
    clean_store_articles(args.input_data_path, args.output_data_path)




