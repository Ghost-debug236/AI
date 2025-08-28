import json
import requests
from bs4 import BeautifulSoup
from transformers import pipeline
import transformers
transformers.logging.set_verbosity_error()

def search_query(q):
    with open ("config.json") as f:
        config = json.load(f)
        API_KEY = config["api_key"]
        SEARCH_ENGINE_ID = config["search_engine_id"]
        
    url = f"https://www.googleapis.com/customsearch/v1?q={q}&key={API_KEY}&cx={SEARCH_ENGINE_ID}"
    try:
        res = requests.get(url)
        res.raise_for_status()
        results = res.json().get('items', [])
        if not results:
            print("Nenhum resultado encontrado.")
        return results
    except requests.RequestException as e:
        print(f"Erro no motor de busca: {e}")
        return []

def extract_content(url):
    try:
        res = requests.get(url)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')
        paragraphs = soup.find_all('p')
        text = ' '.join([p.get_text() for p in paragraphs])
        return text#[:2000]
    except requests.RequestException as e:
        print(f"Erro ao acessar {url}: {e}")
        return ""

def answer_question(context, question):
    qa_pipeline = pipeline("question-answering", model="bert-large-uncased-whole-word-masking-finetuned-squad")
    return qa_pipeline(question=question, context=context)

query = input("P: ")
results = search_query(query)

context = ""
valid_sources = 0
for result in results:
    if valid_sources >= 3:
        break
    content = extract_content(result['link'])
    if content:
        context += content
        valid_sources += 1

question = query

answer = answer_question(context, question)
if answer:
    print(f"R: {answer['answer']}" if answer else "Desculpe, não consegui encontrar uma resposta.")
else:
    print("Nenhum conteúdo válido foi encontrado nas fontes disponíveis.")