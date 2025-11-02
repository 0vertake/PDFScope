"""
Search algorithms and query processing
"""

class SearchEngine:
    def __init__(self, pages, trie, graph):
        self.pages = pages
        self.trie = trie
        self.graph = graph
    
    def classic_search(self, search_query):
        """Search for multiple words independently"""
        search_results = []
        for word in search_query:
            is_end, word_locations_dict = self.trie.search(word)
            search_results.append((is_end, word_locations_dict))
        return search_results
    
    def phrase_search(self, search_query):
        """Search for exact phrase match"""
        search_results = {}
        is_end, word_locations_dict = self.trie.search(search_query[0])
        
        if is_end:
            for page, index_list in word_locations_dict.items():
                for index in index_list:
                    phrase_found = True
                    for i in range(1, len(search_query)):
                        next_index = min(index + i, len(self.pages[page]) - 1)
                        if self.pages[page][next_index] != search_query[i]:
                            phrase_found = False
                            break
                    
                    if phrase_found:
                        if page not in search_results:
                            search_results[page] = [index, index + len(search_query) - 1]
                        else:
                            search_results[page].extend([index, index + len(search_query) - 1])
        
        return [(is_end, search_results)]
    
    def autocomplete(self, prefix):
        """Get autocomplete suggestions"""
        words = self.trie.get_words_with_prefix(prefix)
        if not words:
            return []
        
        word_counts = []
        for word in words:
            count = self.trie.count_results(word)
            word_counts.append((word, count))
        
        return sorted(word_counts, key=lambda x: x[1], reverse=True)[:3]
    
    def find_similar_words(self, search_query):
        """Find spelling suggestions"""
        suggested_words = []
        for word in search_query:
            similar_word = self.trie.find_similar_words(word)
            if similar_word and similar_word != word:
                suggested_words.append(similar_word)
        return suggested_words