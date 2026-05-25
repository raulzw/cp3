import urllib.request
import json

ips = [
    "8.8.8.8",        # Google DNS
    "1.1.1.1",        # Cloudflare
    "185.220.101.1",  # Nó Tor (suspeito)
    "208.67.222.222", # OpenDNS
    "91.240.118.172", # IP malicioso conhecido
]

PRIVATE_RANGES = [
    ("10.0.0.0",     "10.255.255.255"),
    ("172.16.0.0",   "172.31.255.255"),
    ("192.168.0.0",  "192.168.255.255"),
    ("127.0.0.0",    "127.255.255.255"),
]

def ip_to_int(ip):
    parts = list(map(int, ip.split(".")))
    return (parts[0] << 24) | (parts[1] << 16) | (parts[2] << 8) | parts[3]

def is_private(ip):
    ip_int = ip_to_int(ip)
    for start, end in PRIVATE_RANGES:
        if ip_to_int(start) <= ip_int <= ip_to_int(end):
            return True
    return False

def consultar_ip(ip):
    try:
        url = f"https://ipinfo.io/{ip}/json"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode()), None
    except Exception as e:
        return None, str(e)

def gerar_relatorio(ips):
    print("=== Relatório de IPs ===\n")
    total = len(ips)
    externos = internos = erros = 0

    for ip in ips:
        if is_private(ip):
            tipo = "INTERNO"
            internos += 1
            print(f"IP: {ip}")
            print(f"   Cidade: N/A (IP privado)")
            print(f"   Região: N/A")
            print(f"   País: N/A")
            print(f"   Org: N/A")
            print(f"   Tipo: {tipo}")
            print()
            continue

        dados, erro = consultar_ip(ip)

        if erro:
            erros += 1
            print(f"IP: {ip}")
            print(f"   Erro ao consultar: {erro}")
            print()
            continue

        externos += 1
        cidade  = dados.get("city", "N/A")
        regiao  = dados.get("region", "N/A")
        pais    = dados.get("country", "N/A")
        org     = dados.get("org", "N/A")
        privacy = dados.get("privacy", {})
        vpn     = privacy.get("vpn", False) if isinstance(privacy, dict) else False
        proxy   = privacy.get("proxy", False) if isinstance(privacy, dict) else False
        tor     = privacy.get("tor", False) if isinstance(privacy, dict) else False

        flags = []
        if vpn:   flags.append("VPN")
        if proxy: flags.append("Proxy")
        if tor:   flags.append("Tor")
        tipo_extra = f" [{', '.join(flags)}]" if flags else ""

        print(f"IP: {ip}")
        print(f"   Cidade: {cidade}")
        print(f"   Região: {regiao}")
        print(f"   País: {pais}")
        print(f"   Org: {org}")
        print(f"   Tipo: EXTERNO{tipo_extra}")
        print()

    print("=== Resumo ===")
    print(f"Total de IPs consultados: {total}")
    print(f"Externos: {externos}")
    print(f"Internos: {internos}")
    print(f"Erros de consulta: {erros}")

if __name__ == "__main__":
    gerar_relatorio(ips)