import argparse
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.pre_tokenizers import Whitespace
from tokenizers.trainers import BpeTrainer


def train_tokenizer_text(text, vocab_size=30_000, save_tokenizer=True, save_path='tokenizer.json'):
    tokenizer = Tokenizer(BPE(unk_token="[UNK]"))
    tokenizer.pre_tokenizer = Whitespace()

    trainer = BpeTrainer(
        vocab_size=vocab_size,
        special_tokens=["[UNK]", "[CLS]", "[SEP]", "[PAD]", "[MASK]"],
    )

    tokenizer.train_from_iterator([text], trainer=trainer)

    if save_tokenizer:
        tokenizer.save(save_path)


    return tokenizer

def load_tokenizer(tokenzer_path):
    return Tokenizer.from_file(tokenzer_path)


if __name__ == '__main__':
    import json

    parser = argparse.ArgumentParser(
        description="Download articles from wikipedia."
    )
    parser.add_argument(
            "--input_text_path",
            "-i",
            required=True,
            type=str,
            help="Input text for the tokenizer"
        )
    parser.add_argument(
        "--output_tokenizer_path",
        "-o",
        required=True,
        type=str,
        help="Output path for the tokenizer"
    )
    parser.add_argument(
        "--save_tokenizer",
        "-s",
        required=True,
        type=bool,
        help="Bool whether to save the tokenizer"
    )
    parser.add_argument(
        "--vocab_size",
        "-v",
        required=True,
        type=int,
        help="size of the tokenizer vocab"
    )

    args = parser.parse_args()

    data = []
    
    with open(args.input_text_path, "r", encoding="utf-8") as f:
        for line in f:
            data.append(json.loads(line))

    text = "".join([f"{text['file_name']} {text['text']}" for text in data])
    train_tokenizer_text(text, args.vocab_size, args.save_tokenizer, args.output_tokenizer_path)

