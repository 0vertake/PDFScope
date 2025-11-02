class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.word_locations_dict = {}


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, page_num, word_index):
        if len(word) > 20 or word in [".", ",", "!", "?", ";", ":"]:
            return
        while word and (word[0].isalpha() or word[0].isdigit()) and word[-1] in [".", ",", "!", "?", ";", ":"]:
            word = word[:-1]

        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        if page_num not in node.word_locations_dict:
            node.word_locations_dict[page_num] = [word_index]
        else:
            node.word_locations_dict[page_num].append(word_index)

    def search(self, word):
        node = self.root
        for char in word:
            if char not in node.children:
                return False, None
            node = node.children[char]
        return node.is_end, node.word_locations_dict

    def find_node(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def get_all_words(self, node, prefix, words):
        if node.is_end:
            words.append(prefix)
        for char, child_node in node.children.items():
            self.get_all_words(child_node, prefix + char, words)

    def get_words_with_prefix(self, prefix):
        node = self.find_node(prefix)
        if not node:
            return []
        words = []
        self.get_all_words(node, prefix, words)
        return words

    def count_results(self, word):
        node = self.find_node(word)
        if not node or not node.is_end:
            return 0
        return sum(len(indexes) for indexes in node.word_locations_dict.values())

    def find_similar_words(self, word):
        similar_words = self.get_words_with_prefix(word[:2])
        if not similar_words:
            return None

        max_count = 0
        best_match = None
        for similar_word in similar_words:
            count = self.count_results(similar_word)
            if count > max_count:
                max_count = count
                best_match = similar_word

        return best_match


def load_text_to_trie(pages):
    trie = Trie()
    for page in pages:
        for i in range(len(pages[page])):
            trie.insert(pages[page][i], page, i)
    return trie
