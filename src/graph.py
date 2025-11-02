class Graph:
    def __init__(self):
        self.graph = {}

    def add_edge(self, node, neighbor):
        if node not in self.graph:
            self.graph[node] = [neighbor]
        else:
            self.graph[node].append(neighbor)


def load_text_to_graph(pages):
    graph = Graph()
    for page_num, page in pages.items():
        for i in range(len(page)):
            word = page[i]
            if word.lower() == "page" and page[i + 1].isdigit():
                graph.add_edge(page_num, int(page[i + 1]) + 22)
            elif word.lower() == "pages" and page[i + 1].isdigit() and page[i + 3].isdigit():
                graph.add_edge(page_num, int(page[i + 1]) + 22)
                graph.add_edge(page_num, int(page[i + 3]) + 22)

    return graph
