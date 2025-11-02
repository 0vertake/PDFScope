import fitz
import pickle
import os
import io
from src.trie import *
from src.graph import *
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


def load_structures(file_name):
    pages = load_pages(file_name)
    trie = load_trie(pages, file_name)
    graph = load_graph(pages, file_name)
    return pages, trie, graph


def save_structures(pages, trie, graph, file_name):
    os.makedirs(f"resources/{file_name}", exist_ok=True)
    save_trie(trie, file_name)
    save_graph(graph, file_name)
    save_pages(pages, file_name)


def load_pdf_text(file_path):
    pdf_document = fitz.open(file_path)
    pages = {}

    for page_num in range(len(pdf_document)):
        page = pdf_document.load_page(page_num)
        text = page.get_text("text").split()
        pages[page_num + 1] = text
    return pages


def load_trie(pages, file_name):
    try:
        with open(f"resources/{file_name}/trie", "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return load_text_to_trie(pages)


def save_trie(trie, file_name):
    with open(f"resources/{file_name}/trie", "wb") as file:
        pickle.dump(trie, file)


def load_graph(pages, file_name):
    try:
        with open(f"resources/{file_name}/graph", "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return load_text_to_graph(pages)


def save_graph(graph, file_name):
    with open(f"resources/{file_name}/graph", "wb") as file:
        pickle.dump(graph, file)


def load_pages(file_name):
    try:
        with open(f"resources/{file_name}/pages", "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return load_pdf_text(f"resources/{file_name}.pdf")


def save_pages(pages, file_name):
    with open(f"resources/{file_name}/pages", "wb") as file:
        pickle.dump(pages, file)


def save_results_to_pdf(search_query, sorted_pages, file_name):
    input_pdf_path = f"resources/{file_name}.pdf"
    output_pdf_path = f"resources/{file_name}_results.pdf"
    output = PdfWriter()

    with open(input_pdf_path, "rb") as input_file:
        input_pdf = PdfReader(input_file)

        for page in sorted_pages:
            page_num = page[0]
            page = input_pdf.pages[page_num - 1]
            content = page.extract_text()

            found = False
            for word in search_query:
                if word.lower() in content.lower():
                    found = True
                    break

            if found:
                packet = io.BytesIO()
                can = canvas.Canvas(packet, pagesize=letter)

                can.save()
                packet.seek(0)
                output.add_page(page)

    with open(output_pdf_path, "wb") as output_file:
        output.write(output_file)

    highlight_text_in_pdf(search_query, file_name)

    print(f"\nResults saved to {output_pdf_path}\n")


def highlight_text_in_pdf(search_query, file_name):
    doc = fitz.open(f"resources/{file_name}_results.pdf")

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text_instances = []

        for word in search_query:
            text_instances.extend(page.search_for(word))

        for instance in text_instances:
            page.add_highlight_annot(instance)

    doc.save(f"resources/{file_name}_highlighted_results.pdf")
    doc.close()
