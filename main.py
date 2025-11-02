"""
PDFScope - Intelligent PDF Search Engine
Entry point for the application
"""
from src.data import load_structures, save_structures
from src.search import SearchEngine
from src.query_parser import QueryParser
from src.ranking import Ranker
from src.ui import SearchUI, colorize, Color

# Configuration
FILE_NAME = "sample"

def main():
    """Main application entry point"""
    # Initialize
    pages, trie, graph = initialize_app()
    
    # Create application components
    search_engine = SearchEngine(pages, trie, graph)
    ranker = Ranker(pages, graph)
    query_parser = QueryParser(search_engine, ranker)
    ui = SearchUI(pages, search_engine, ranker, query_parser, FILE_NAME)
    
    # Run application
    try:
        ui.run()
    except KeyboardInterrupt:
        cleanup(pages, trie, graph)
    except Exception as e:
        print(f"\n{colorize(f'Error: {str(e)}', Color.RED)}")
        import traceback
        traceback.print_exc()
        cleanup(pages, trie, graph)

def initialize_app():
    """Initialize application and load data structures"""
    print(colorize("=" * 100, Color.BLUE))
    print(colorize("PDFScope - Intelligent PDF Search Engine", Color.GREEN))
    print(colorize("=" * 100, Color.BLUE))
    print()
    
    print("Loading data structures...")
    pages, trie, graph = load_structures(FILE_NAME)
    print(colorize("Ready to search!\n", Color.GREEN))
    
    return pages, trie, graph

def cleanup(pages, trie, graph):
    """Save data structures before exit"""
    print(f"\n\n{colorize('Saving data structures...', Color.YELLOW)}")
    save_structures(pages, trie, graph, FILE_NAME)
    print(colorize("Exiting...", Color.GREEN))

if __name__ == "__main__":
    main()