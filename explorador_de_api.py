import urllib.request
import urllib.error
import json
import time

BASE_URL = "https://api.github.com"
TOKEN = "Token"
usuarios_teste = ["octocat", "torvalds", "guido"]
RESULTADOS_FILE = "resultados_github.json"

def requisicao(endpoint, tentativas=3):
    url = f"{BASE_URL}{endpoint}"
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {TOKEN}",
    }
    for tentativa in range(1, tentativas + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read().decode()), None
        except urllib.error.HTTPError as e:
            if e.code == 403:
                return None, "Limite de requisições atingido (403). Aguarde alguns minutos."
            if e.code == 404:
                return None, "Recurso não encontrado (404)."
            return None, f"HTTPError: {e.code}"
        except urllib.error.URLError as e:
            if tentativa < tentativas:
                print(f"  Tentativa {tentativa} falhou, tentando novamente...")
                time.sleep(2)
            else:
                return None, f"Erro de conexão: {e.reason}"
        except Exception as e:
            return None, f"Timeout ou erro inesperado: {e}"
    return None, "Todas as tentativas falharam."

def salvar_resultado(chave, dados):
    try:
        with open(RESULTADOS_FILE, "r", encoding="utf-8") as f:
            resultados = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        resultados = {}
    resultados[chave] = dados
    with open(RESULTADOS_FILE, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    print(f"  ✅ Salvo em '{RESULTADOS_FILE}' (chave: {chave})")

# ── Opção 1 ──────────────────────────────────────────────────────────────────
def buscar_usuario(username=None):
    if username is None:
        username = input("  Username: ").strip()
    print(f"\nBuscando perfil de '{username}'...")
    dados, erro = requisicao(f"/users/{username}")
    if erro:
        print(f"  ❌ Erro: {erro}")
        return
    print(f"\n=== Perfil: {dados.get('login')} ===")
    print(f"Nome:          {dados.get('name')}")
    print(f"Bio:           {dados.get('bio')}")
    print(f"Repos públicos:{dados.get('public_repos')}")
    print(f"Seguidores:    {dados.get('followers')}")
    print(f"Seguindo:      {dados.get('following')}")
    print(f"Localização:   {dados.get('location')}")
    print(f"Blog:          {dados.get('blog')}")
    salvar_resultado(f"usuario_{username}", dados)

# ── Opção 2 ──────────────────────────────────────────────────────────────────
def listar_repos(username=None):
    if username is None:
        username = input("  Username: ").strip()
    print(f"\nBuscando repositórios de '{username}'...")
    dados, erro = requisicao(f"/users/{username}/repos?per_page=10&sort=stars")
    if erro:
        print(f"  ❌ Erro: {erro}")
        return
    print(f"\n=== Repositórios de {username} ===")
    for i, repo in enumerate(dados, 1):
        lang  = repo.get("language") or "N/A"
        stars = repo.get("stargazers_count", 0)
        print(f"{i:2}. {repo['name']:<30} ★ {stars:<8} ({lang})")
    salvar_resultado(f"repos_{username}", dados)

# ── Opção 3 ──────────────────────────────────────────────────────────────────
def detalhes_repo(owner=None, repo=None):
    if owner is None:
        owner = input("  Owner (ex: torvalds): ").strip()
    if repo is None:
        repo = input("  Repo  (ex: linux):    ").strip()
    print(f"\nBuscando detalhes de '{owner}/{repo}'...")
    dados, erro = requisicao(f"/repos/{owner}/{repo}")
    if erro:
        print(f"  ❌ Erro: {erro}")
        return
    print(f"\n=== Repositório: {dados['full_name']} ===")
    print(f"Descrição:  {dados.get('description')}")
    print(f"Linguagem:  {dados.get('language')}")
    print(f"Stars:      {dados.get('stargazers_count')}")
    print(f"Forks:      {dados.get('forks_count')}")
    print(f"Watchers:   {dados.get('watchers_count')}")
    print(f"Issues:     {dados.get('open_issues_count')}")
    print(f"Licença:    {dados.get('license', {}).get('name') if dados.get('license') else 'N/A'}")
    print(f"URL:        {dados.get('html_url')}")
    salvar_resultado(f"repo_{owner}_{repo}", dados)

# ── Opção 4 ──────────────────────────────────────────────────────────────────
def buscar_todos_teste():
    print("\n=== Buscando todos os usuários de teste ===")
    for u in usuarios_teste:
        print(f"\n{'─'*40}")
        buscar_usuario(u)
        listar_repos(u)

# ── Menu ──────────────────────────────────────────────────────────────────────
def menu():
    opcoes = {
        "1": ("Buscar informações de um usuário",     buscar_usuario),
        "2": ("Listar repositórios públicos",          listar_repos),
        "3": ("Detalhes de um repositório",            detalhes_repo),
        "4": ("Buscar todos os usuários de teste",     buscar_todos_teste),
        "0": ("Sair", None),
    }

    while True:
        print("\n" + "="*45)
        print("   🐙  Explorador da API do GitHub")
        print("="*45)
        for k, (desc, _) in opcoes.items():
            print(f"  [{k}] {desc}")
        print("="*45)

        escolha = input("Opção: ").strip()

        if escolha == "0":
            print("Até logo!")
            break
        elif escolha in opcoes:
            _, funcao = opcoes[escolha]
            funcao()
        else:
            print("  ⚠️  Opção inválida.")

if __name__ == "__main__":
    menu()