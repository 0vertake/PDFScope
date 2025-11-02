"""
User interface and display utilities
"""
import re

class Color:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'

def colorize(text, color):
    """Add color to terminal text"""
    return f"{color}{text}{Color.RESET}"

class SearchUI:
    def __init__(self, pages, search_engine, ranker, query_parser, file_name):
        self.pages = pages
        self.search_engine = search_engine
        self.ranker = ranker
        self.query_parser = query_parser
        self.file_name = file_name
    
    def run(self):
        """Main search loop"""
        while True:
            user_input = input(colorize("Search: ", Color.YELLOW)).strip()
            
            if not user_input:
                continue
            
            # Handle exit command
            if user_input.lower() in ['exit', 'quit', 'q']:
                break
            
            # Handle autocomplete
            if user_input.endswith("*"):
                results = self.search_engine.autocomplete(user_input[:-1])
                self.print_autocomplete(results)
                continue
            
            # Process and display results
            self._process_and_display_query(user_input)
    
    def _process_and_display_query(self, user_input):
        """Process query and display results"""
        try:
            sorted_pages, word_set = self._process_query(user_input)
            
            # Check if spelling suggestions needed
            if self._should_suggest_spelling(sorted_pages):
                suggestions = self.search_engine.find_similar_words(word_set)
                if self.prompt_did_you_mean(suggestions):
                    return
            
            # Display results
            self.print_results(word_set, sorted_pages)
        except Exception as e:
            print(f"\n{colorize(f'Search error: {str(e)}', Color.RED)}\n")
    
    def _process_query(self, user_input):
        """Route query to appropriate handler"""
        # Phrase search
        if user_input.startswith('"') and user_input.endswith('"'):
            return self._handle_phrase_search(user_input)
        
        # Boolean search
        if any(op in user_input.upper() for op in ["AND", "OR", "NOT"]):
            return self._handle_boolean_search(user_input)
        
        # Classic search
        return self._handle_classic_search(user_input)
    
    def _handle_phrase_search(self, user_input):
        """Handle phrase search query"""
        search_query = user_input[1:-1].split()
        
        if len(search_query) == 1:
            results = self.search_engine.classic_search(search_query)
        else:
            results = self.search_engine.phrase_search(search_query)
        
        sorted_pages, _ = self.ranker.rank_results(results)
        return sorted_pages, search_query
    
    def _handle_boolean_search(self, user_input):
        """Handle boolean search query"""
        unsorted_pages = self.query_parser.execute_query(user_input)
        
        # Ensure we have a dict
        if not isinstance(unsorted_pages, dict):
            unsorted_pages = {}
        
        sorted_pages = dict(sorted(
            unsorted_pages.items(),
            key=lambda item: item[1][1],
            reverse=True
        ))
        
        word_set = self._extract_words_from_query(user_input)
        return sorted_pages, word_set
    
    def _handle_classic_search(self, user_input):
        """Handle classic multi-word search"""
        search_query = user_input.split()
        results = self.search_engine.classic_search(search_query)
        sorted_pages, _ = self.ranker.rank_results(results)
        return sorted_pages, search_query
    
    def _extract_words_from_query(self, query):
        """Extract search terms from query"""
        tokens = re.findall(r'\w+', query)
        return [t for t in tokens if t.upper() not in ["AND", "OR", "NOT"]]
    
    def _should_suggest_spelling(self, sorted_pages):
        """Check if spelling suggestions should be shown"""
        if not sorted_pages or not isinstance(sorted_pages, dict):
            return True
        
        total_results = sum(
            len(index_rank_pair[0]) if isinstance(index_rank_pair, (list, tuple)) and len(index_rank_pair) > 0 else 0
            for index_rank_pair in sorted_pages.values()
        )
        return total_results < 5
    
    def print_results(self, search_query, sorted_pages):
        """Display search results with context"""
        if not sorted_pages or not isinstance(sorted_pages, dict):
            print(f"\n{colorize('No results found.', Color.RED)}\n")
            return
        
        counter = 1
        for page, index_rank_pair in sorted_pages.items():
            # Pagination
            if counter != 1 and (counter - 1) % 5 == 0:
                if not self._handle_pagination(search_query, sorted_pages):
                    return
            
            self._print_single_result(page, index_rank_pair, search_query, counter)
            counter += 1
    
    def _print_single_result(self, page, index_rank_pair, search_query, counter):
        """Print a single search result"""
        print(f"{'_' * 100}\n")
        print(f"{colorize(f'Result #{counter}', Color.GREEN)} on "
              f"{colorize(f'Page {page}', Color.BLUE)} "
              f"(Rank: {colorize(str(index_rank_pair[1]), Color.YELLOW)}):")
        
        # Merge nearby indices
        index_list = self._merge_nearby_indices(index_rank_pair[0])
        
        # Print context for each occurrence
        for index in index_list:
            self._print_context(page, index, search_query)
        
        print(f"\n{'_' * 100}\n")
    
    def _merge_nearby_indices(self, index_list, threshold=5):
        """Merge indices that are close together"""
        if not index_list:
            return []
        
        merged = []
        i = 0
        while i < len(index_list) - 1:
            if index_list[i + 1] - index_list[i] < threshold:
                merged.append((index_list[i] + index_list[i + 1]) // 2)
                i += 2
            else:
                merged.append(index_list[i])
                i += 1
        
        if i == len(index_list) - 1:
            merged.append(index_list[i])
        
        return merged
    
    def _print_context(self, page, index, search_query):
        """Print context around a search result"""
        if page not in self.pages:
            return
        
        start_index = max(0, index - 5)
        end_index = min(index + 5, len(self.pages[page]))
        
        context = self.pages[page][start_index:end_index]
        
        # Highlight search terms
        colored_context = ' '.join(
            colorize(w, Color.BLUE) 
            if self._is_search_term(w, search_query) 
            else w 
            for w in context
        )
        
        print(f"... {colored_context} ...")
    
    def _is_search_term(self, word, search_query):
        """Check if word matches search query"""
        clean_word = word.rstrip(".,!?;:")
        return word in search_query or clean_word in search_query
    
    def _handle_pagination(self, search_query, sorted_pages):
        """Handle pagination options"""
        while True:
            print(f"\n{colorize('Options:', Color.GREEN)}")
            print("(0) Exit")
            print("(1) Search again")
            print("(2) Show more results")
            print("(3) Save results to PDF")
            
            choice = input(f"{colorize('Your choice:', Color.YELLOW)} ")
            
            if choice == "0":
                return False
            elif choice == "1":
                return False
            elif choice == "2":
                return True
            elif choice == "3":
                from src.data import save_results_to_pdf
                save_results_to_pdf(search_query, 
                                  list(sorted_pages.items())[:10], 
                                  self.file_name)
                return True
            else:
                print(colorize("Invalid input.", Color.RED))
    
    def print_autocomplete(self, results):
        """Print autocomplete suggestions"""
        if not results:
            print(f"\n{colorize('No suggestions found.', Color.RED)}\n")
            return
        
        print(f"\n{colorize('Autocomplete suggestions:', Color.GREEN)}")
        for word, count in results:
            print(f"  {colorize('•', Color.BLUE)} {word} "
                  f"({colorize(f'{count} results', Color.YELLOW)})")
        print()
    
    def prompt_did_you_mean(self, suggestions):
        """Prompt user with spelling suggestions"""
        if not suggestions:
            return False
        
        print(f"\n{colorize('Did you mean:', Color.YELLOW)}")
        for word in suggestions:
            print(f"  {colorize('•', Color.BLUE)} {word}")
        
        while True:
            print(f"\n{colorize('Options:', Color.GREEN)}")
            print("(0) Change search")
            print("(1) Search anyway")
            
            choice = input(f"{colorize('Your choice:', Color.YELLOW)} ")
            
            if choice == "0":
                return True
            elif choice == "1":
                return False
            else:
                print(colorize("Invalid input.", Color.RED))