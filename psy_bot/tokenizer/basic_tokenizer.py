"""Create basic tokenizer"""

import re
from typing import List, Dict, Pattern

def split_text(text):
    split_pattern: Pattern = re.compile(r'([,.:;?_!"\'()]|--|\s)')
    tokens = split_pattern.split(text)
    tokens = [tok.strip() for tok in tokens if tok.strip()]
    all_tokens  = sorted(set(tokens))   
    return all_tokens            


def make_token_index(text):
    all_tokens  = split_text(text)     
    vocab_size  = len(all_tokens)                  
    print(f'token vocab size {vocab_size}') 
    token_index = {token: idx for idx, token in enumerate(all_tokens)}  
    return token_index


def preprocess(text):
    text = (
        text.replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("Ä", "Ae")
        .replace("Ö", "Oe")
        .replace("Ü", "Ue")
        .replace("ß", "ss")
    )
    return text

class BasicTokeniser:
    """
    A minimal whitespace- and punctuation-based tokenizer
    with bidirectional mapping between tokens and integer IDs.
    """
    def __init__(
        self,
        token_index: Dict[str, int],
        split_pattern: Pattern = re.compile(r'([,.:;?_!"\'()]|--|\s)'),
        rejoin_pattern: Pattern = re.compile(r'\s+([,.:;?_!"\'()])')
    ):
        # forward and reverse vocab
        self.token_index = token_index
        self.index_token = {idx: tok for tok, idx in token_index.items()}

        # patterns for tokenization and for stitching text back together
        self._split_pattern = split_pattern
        self._rejoin_pattern = rejoin_pattern

        # optional unknown token ID
        self.unknown_id = token_index.get("<UNK>", None)

    def _tokenize(self, text: str) -> List[str]:
        """
        Split on punctuation, double-dash, or whitespace,
        strip out empty pieces.
        """
        raw = self._split_pattern.split(text)
        return [piece.strip() for piece in raw if piece.strip()]

    def encode(self, text: str) -> List[int]:
        """
        Convert a string into a list of token IDs.
        Unknown tokens map to <UNK> if present, otherwise are skipped.
        """
        text =  preprocess(text)
        tokens = self._tokenize(text)
        ids = []
        for tok in tokens:
            if tok in self.token_index:
                ids.append(self.token_index[tok])
            elif self.unknown_id is not None:
                ids.append(self.unknown_id)
            # else: drop it
        return ids

    def decode(self, ids: List[int]) -> str:
        """
        Convert a list of IDs back into a human-readable string,
        rejoining tokens with spaces, then fixing space-before-punctuation.
        """
        # map IDs → tokens, skip missing IDs
        tokens = [self.index_token[i] for i in ids if i in self.index_token]
        text = " ".join(tokens)
        # remove unwanted spaces before punctuation
        return self._rejoin_pattern.sub(r"\1", text)