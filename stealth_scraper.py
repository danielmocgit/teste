import requests
from bs4 import BeautifulSoup
import json

BASE_API = "https://stealth.od.ua/api/"
BASE_MANUALS = "https://stealth.od.ua/manuals/"

def extract_functions():
    print("Extraindo funções do API...")
    resp = requests.get(BASE_API)
    soup = BeautifulSoup(resp.content, "html.parser")
    nav_links = [a['href'] for a in soup.select('a') if a['href'].startswith('/api/') and len(a.text.strip()) > 0]
    api_data = {}
    for link in nav_links:
        url = "https://stealth.od.ua" + link
        r = requests.get(url)
        s = BeautifulSoup(r.content, "html.parser")
        titulo = s.find("h1") or s.find("h2")
        descricao = s.find("p") or s.find("div", class_="desc") or ""
        params = []
        ex_psc = ex_py = ""
        code_blocks = s.find_all("code")
        for block in code_blocks:
            if "procedure" in block.text or "def " in block.text:
                if "procedure" in block.text:
                    ex_psc = block.text.strip()
                if "def " in block.text:
                    ex_py = block.text.strip()
        # Ajuste de parâmetros pode ser necessário dependendo do HTML exato
        api_data[titulo.text.strip() if titulo else link] = {
            "descricao": descricao.text.strip() if descricao else "",
            "exemplo_pascal": ex_psc,
            "exemplo_python": ex_py,
            "url": url
        }
    return api_data

def extract_manuals():
    print("Extraindo manuais...")
    resp = requests.get(BASE_MANUALS)
    soup = BeautifulSoup(resp.content, "html.parser")
    manual_links = [a['href'] for a in soup.select('a') if a['href'].startswith('/manuals/') and a['href'].endswith('/')]
    manuals_data = {}
    for link in manual_links:
        url = "https://stealth.od.ua" + link
        r = requests.get(url)
        s = BeautifulSoup(r.content, "html.parser")
        titulo = s.find("h1") or s.find("h2")
        conteudo = s.get_text(separator="\n")
        manuals_data[titulo.text.strip() if titulo else link] = {
            "conteudo": conteudo.strip(),
            "url": url
        }
    return manuals_data

if __name__ == "__main__":
    api = extract_functions()
    manuals = extract_manuals()
    with open("stealth_api.json", "w", encoding="utf-8") as f:
        json.dump({"api": api, "manuals": manuals}, f, ensure_ascii=False, indent=2)
    print("Extração concluída! Dados salvos em stealth_api.json.")