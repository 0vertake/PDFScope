"""
Boolean query parsing and execution
"""
import re

class QueryParser:
    def __init__(self, search_engine, ranker):
        self.search_engine = search_engine
        self.ranker = ranker
        self.precedence = {'AND': 1, 'OR': 1, 'NOT': 1}
    
    def execute_query(self, query):
        """Parse and execute boolean query"""
        try:
            parsed = self._parse(query)
            return self._execute(parsed)
        except Exception as e:
            print(f"Query parsing error: {e}")
            return {}
    
    def _parse(self, query):
        """Parse boolean query into postfix notation"""
        tokens = re.findall(r'"[^"]*"|\(|\)|AND|OR|NOT|\w+', query)
        stack = []
        output = []
        
        for token in tokens:
            if token.upper() in self.precedence:
                while (stack and stack[-1] != '(' and
                       self.precedence.get(stack[-1].upper(), 0) >= 
                       self.precedence.get(token.upper(), 0)):
                    output.append(stack.pop())
                stack.append(token.upper())
            elif token == '(':
                stack.append(token)
            elif token == ')':
                while stack and stack[-1] != '(':
                    output.append(stack.pop())
                if stack:
                    stack.pop()
            else:
                output.append(token)
        
        while stack:
            output.append(stack.pop())
        
        return output
    
    def _execute(self, parsed_query):
        """Execute parsed boolean query"""
        if not parsed_query:
            return {}
        
        stack = []
        
        for term in parsed_query:
            if term in {"AND", "OR", "NOT"}:
                if len(stack) < 2:
                    raise ValueError("Invalid query syntax")
                
                operand2 = stack.pop()
                operand1 = stack.pop()
                
                # Convert string operands to search results
                if isinstance(operand1, str):
                    operand1 = self._search_term(operand1)
                
                if isinstance(operand2, str):
                    operand2 = self._search_term(operand2)
                
                result = self._calculate(operand1, operand2, term)
                stack.append(result)
            else:
                stack.append(term)
        
        # If stack has only one string, search for it
        if len(stack) == 1 and isinstance(stack[0], str):
            return self._search_term(stack[0])
        
        return stack.pop() if stack else {}
    
    def _search_term(self, term):
        """Search for a single term and return ranked results"""
        results = self.search_engine.classic_search([term])
        sorted_pages, _ = self.ranker.rank_results(results)
        return sorted_pages if sorted_pages else {}
    
    def _calculate(self, pages1, pages2, operator):
        """Perform boolean operation on page sets"""
        # Ensure both operands are dicts
        if not isinstance(pages1, dict):
            pages1 = {}
        if not isinstance(pages2, dict):
            pages2 = {}
        
        result = {}
        
        if operator in ("OR", "AND"):
            for page in pages2:
                if page in pages1:
                    result[page] = [
                        sorted(set(pages1[page][0]).union(pages2[page][0])),
                        pages1[page][1] + pages2[page][1]
                    ]
                elif operator == "OR":
                    result[page] = pages2[page]
            
            if operator == "OR":
                for page in pages1:
                    if page not in result:
                        result[page] = pages1[page]
        
        elif operator == "NOT":
            for page, data in pages1.items():
                if page not in pages2:
                    result[page] = data
        
        return result