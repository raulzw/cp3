import urllib.request
import json
import time
from datetime import datetime

sites = [
    {"nome": "Google",      "url": "https://www.google.com"},
    {"nome": "GitHub",      "url": "https://api.github.com"},
    {"nome": "HTTPBin",     "url": "https://httpbin.org/get"},
    {"nome": "Inexistente", "url": "https://site-que-nao-existe-xyz.com"},
    {"nome": "Lento",       "url": "https://httpbin.org/delay/5"},
]

HISTORICO_FILE = "historico_sites.json"
INTERVALO      = 30
TIMEOUT        = 3 

def carregar_historico():
    try:
        with open(HISTORICO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def salvar_historico(historico):
    with open(HISTORICO_FILE, "w", encoding="utf-8") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

def verificar_site(site):
    nome = site["nome"]
    url  = site["url"]
    hora = datetime.now().strftime("%H:%M:%S")
    inicio = time.time()

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            status   = resp.getcode()
            elapsed  = int((time.time() - inicio) * 1000)
            online   = True
            motivo   = ""
    except urllib.error.HTTPError as e:
        status   = e.code
        elapsed  = int((time.time() - inicio) * 1000)
        online   = False
        motivo   = f"HTTPError {e.code}"
    except urllib.error.URLError as e:
        status   = None
        elapsed  = None
        online   = False
        motivo   = f"ConnectionError" if "Name or service" in str(e.reason) or "nodename" in str(e.reason).lower() else str(e.reason)
    except Exception as e:
        elapsed_raw = time.time() - inicio
        status   = None
        elapsed  = int(elapsed_raw * 1000)
        online   = False
        motivo   = f"Timeout: {TIMEOUT}s" if elapsed_raw >= TIMEOUT else str(e)

    status_str  = str(status)  if status  is not None else "---"
    elapsed_str = f"{elapsed}ms" if elapsed is not None else "---"
    estado      = "ONLINE" if online else f"OFFLINE ({motivo})"

    print(f"[{hora}] {nome:<12} {status_str:<5} {elapsed_str:<8} {estado}")

    return {
        "nome":    nome,
        "url":     url,
        "horario": hora,
        "status":  status,
        "tempo_ms": elapsed,
        "online":  online,
        "motivo":  motivo,
    }

def monitorar(rodadas=1):
    """
    rodadas=None → loop infinito
    rodadas=N    → executa N rodadas
    """
    historico = carregar_historico()
    rodada = 0

    print(f"Monitorando {len(sites)} sites a cada {INTERVALO}s  (Ctrl+C para parar)\n")

    try:
        while rodadas is None or rodada < rodadas:
            rodada += 1
            print(f"--- Verificação #{rodada} ---")
            for site in sites:
                resultado = verificar_site(site)
                historico.append(resultado)

                # Alerta quando site fica offline
                if not resultado["online"]:
                    print(f"  ⚠️  ALERTA: {resultado['nome']} está OFFLINE!")

            salvar_historico(historico)
            print(f"Histórico salvo em '{HISTORICO_FILE}'\n")

            if rodadas is None or rodada < rodadas:
                time.sleep(INTERVALO)

    except KeyboardInterrupt:
        print("\nMonitoramento encerrado pelo usuário.")

if __name__ == "__main__":
    monitorar(rodadas=None)