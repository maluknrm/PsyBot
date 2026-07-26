from collections import Counter


class BPETokenizerSimple:

    def __init__(self, ):
        # Maps token_id to token_str (e.g., {11246: "some"})
        self.vocab = {}
        # Maps token_str to token_id (e.g., {"some": 11246})
        self.inverse_vocab = {}
        self.end_of_word_token = '</w>'
        self.unknown_token_id = 'NaN'

    def merge_tokens(self, word_tuple):
        word_tokens = []
        for i in range(len(word_tuple)):
            if i == len(word_tuple) - 1:
                continue
            word_tokens.append(word_tuple[i: i+2])
        return word_tokens

    def get_max_token(self, merged_tokens_counter):
        max_token_count = 0
        max_token = None

        for k,v in merged_tokens_counter.items():
            if v > max_token_count:
                max_token = k
                max_token_count = v
        return max_token, max_token_count


    def update_token_dict(self, encoded_tokens, max_token):

        new_encoded_tokens = {}

        for k, v in encoded_tokens.items():
            merged_token = "".join(max_token)
            if merged_token in "".join(k):
                second_index = None
                modified_token = []

                for i in range(len(k)):
                    if (k[i] == max_token[0]) and (k[i + 1] == max_token[1]):
                        second_index = i + 1
                        modified_token.append(merged_token)

                    elif i == second_index:
                        continue

                    else:
                        modified_token.append(k[i])

                new_encoded_tokens[tuple(modified_token)] = v

                
            else:
                new_encoded_tokens[k] = v

        return new_encoded_tokens

    def initialise_vocab_chars(self, text):
        unique_chars = set([char for char in text])
        for i, char in enumerate(unique_chars):
            self.vocab[i] = char

        self.vocab[len(self.vocab)] = self.end_of_word_token

    def train(self, text, vocab_size):
        # byte pair encoding
        self.initialise_vocab_chars(text)
        single_words = text.split()
        counter_dict = dict(Counter(single_words))

        # begin
        encoded_tokens = {
            tuple(list(k) + [self.end_of_word_token]): v for k, v in counter_dict.items()
        }


        while len(self.vocab) < vocab_size:
            pair_counter = Counter()

            for word, frequency in encoded_tokens.items():
                for pair in self.merge_tokens(word):
                    pair_counter[pair] += frequency

            # merged_tokens_counter = dict(Counter(all_tokens))
            max_token, _ = self.get_max_token(pair_counter)

            if not max_token:
                break
            self.vocab[len(self.vocab)] = "".join(max_token)
            encoded_tokens = self.update_token_dict(encoded_tokens, max_token)


        self.inverse_vocab = {v: k for k, v in self.vocab.items()}

    def get_sub_token_ids(self, word):
        sub_tokens = []

        current = 0

        while current < len(word):
            end = current + 1

            # Find the longest token starting at `current`
            while end <= len(word) and word[current:end] in self.inverse_vocab:
                end += 1

            token = word[current:end - 1]
            sub_tokens.append(self.inverse_vocab[token])

            current = end - 1

        return sub_tokens
        

    def encode(self, text):
        token_ids = []
        # Split text into tokens, keeping newlines intact
        words = text.replace("\n", " \n ").split()  # Ensure '\n' is treated as a separate token

        for word in words:
            if word in self.inverse_vocab:
                token_ids.append(self.inverse_vocab[word])

            else:
                sub_token_ids = self.get_sub_token_ids(word)
                token_ids = token_ids + sub_token_ids

        return token_ids

    def decode(self, token_ids):
        text_list = [self.vocab.get(token, self.unknown_token_id) for token in token_ids]
        return "".join(text_list)

