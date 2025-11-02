"""
Result ranking algorithms
"""

class Ranker:
    def __init__(self, pages, graph):
        self.pages = pages
        self.graph = graph
    
    def rank_results(self, search_results):
        """Rank search results by relevance"""
        ranks = {}
        
        for is_end, word_locations_dict in search_results:
            if not is_end:
                continue
            
            pages_to_visit = []
            for page, index_list in word_locations_dict.items():
                unique_indices = sorted(set(index_list))
                
                if page not in ranks:
                    ranks[page] = [unique_indices, len(unique_indices)]
                else:
                    ranks[page][0].extend(index_list)
                    ranks[page][0] = sorted(set(ranks[page][0]))
                    ranks[page][1] += len(unique_indices)
                
                pages_to_visit.append(page)
            
            # Add PageRank-style scoring
            for page in pages_to_visit:
                if page in self.graph.graph:
                    for reference in self.graph.graph[page]:
                        if reference in ranks:
                            ranks[page][1] += 1
        
        ranks, word_set = self._rank_for_multiple_words(ranks)
        sorted_pages = dict(sorted(ranks.items(), 
                                  key=lambda item: item[1][1], 
                                  reverse=True))
        
        return sorted_pages, word_set
    
    def _rank_for_multiple_words(self, ranks):
        """Boost ranking for pages with multiple unique words"""
        word_set = set()
        
        for page in ranks:
            for index in ranks[page][0]:
                word = self.pages[page][index]
                # Remove punctuation
                if word[-1] not in [".", ",", "!", "?", ";", ":"]:
                    word_set.add(word)
            
            word_counter = len(word_set)
            ranks[page][1] *= word_counter
        
        return ranks, word_set