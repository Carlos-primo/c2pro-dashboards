"""Lacre dos dados do dashboard de performance da U-TRAX (IDK), que ficam neste repositório PÚBLICO.

Os números da U-TRAX estão sob NDA. Por isso nada do dashboard fica aberto aqui: template, config,
tarefas, jornada e os números do HubSpot ficam em selado/*.enc.

Como funciona (chave pública, X25519 + AES-GCM):
  - A chave privada é derivada da senha da página (secret SENHA_UTRAX_PERFORMANCE), com PBKDF2.
    Não existe secret a mais: quem tem a senha da página abre os dados; quem não tem, não abre.
  - A chave pública fica em chave_publica.txt. Com ela qualquer um LACRA um arquivo (a tarefa da
    nuvem que lê o HubSpot, o Claude no PC do Carlos), mas só a senha ABRE.
  - Trocou a senha do secret? Rode `chave` e `inicial` de novo com a senha nova (os .enc antigos param de abrir).

Uso:
  python selar.py chave   [--senha-arquivo ARQ]           grava chave_publica.txt (senha em SENHA_UTRAX_PERFORMANCE ou no arquivo)
  python selar.py selar   ARQ [ARQ ...]                   lacra cada arquivo em selado/<nome>.enc (não precisa de senha)
  python selar.py abrir   NOME --para ARQ [--senha-arquivo ARQ]   abre selado/NOME.enc num arquivo (para editar no PC)
  python selar.py inicial --fonte PASTA [--senha-arquivo ARQ]     chave + lacra os 5 arquivos da PASTA
"""

import argparse
import base64
import json
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SELADO = AQUI / "selado"
CHAVE_PUB = AQUI / "chave_publica.txt"
ARQUIVOS = ("template.html", "config.json", "tarefas.json", "jornada.json", "dados_hubspot.json")

SAL = b"c2pro-utrax-performance-selo-v1"   # fixo: a mesma senha sempre gera a mesma chave
ITER = 250_000
INFO = b"c2pro-utrax-selo"


def _b64(b):
    return base64.b64encode(b).decode()


def _d64(s):
    return base64.b64decode(s)


def chave_privada(senha):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    semente = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=SAL, iterations=ITER).derive(senha.encode())
    return X25519PrivateKey.from_private_bytes(semente)


def _bytes_publicos(chave):
    from cryptography.hazmat.primitives import serialization
    return chave.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def publica_da_senha(senha):
    return _b64(_bytes_publicos(chave_privada(senha).public_key()))


def _chave_simetrica(compartilhado, epk, pub):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=INFO + epk + pub).derive(compartilhado)


def lacrar(dados: bytes, pub_b64: str) -> dict:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    pub = _d64(pub_b64)
    efemera = X25519PrivateKey.generate()
    epk = _bytes_publicos(efemera.public_key())
    k = _chave_simetrica(efemera.exchange(X25519PublicKey.from_public_bytes(pub)), epk, pub)
    iv = os.urandom(12)
    return {"v": 1, "epk": _b64(epk), "iv": _b64(iv), "ct": _b64(AESGCM(k).encrypt(iv, dados, epk))}


def abrir_bytes(lacre: dict, senha: str) -> bytes:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    priv = chave_privada(senha)
    pub = _bytes_publicos(priv.public_key())
    epk = _d64(lacre["epk"])
    k = _chave_simetrica(priv.exchange(X25519PublicKey.from_public_bytes(epk)), epk, pub)
    return AESGCM(k).decrypt(_d64(lacre["iv"]), _d64(lacre["ct"]), epk)


def abrir_arquivo(nome: str, senha: str) -> bytes:
    """Abre selado/<nome>.enc. Erro claro se a senha não é a que gerou chave_publica.txt."""
    if CHAVE_PUB.exists() and publica_da_senha(senha) != CHAVE_PUB.read_text(encoding="utf-8").strip():
        sys.exit("ERRO: a senha (SENHA_UTRAX_PERFORMANCE) não é a que gerou chave_publica.txt. "
                 "Confira o secret ou rode `selar.py inicial` com a senha nova.")
    arq = SELADO / f"{nome}.enc"
    if not arq.exists():
        sys.exit(f"ERRO: falta {arq.relative_to(AQUI.parent.parent)} (rode `selar.py inicial`).")
    return abrir_bytes(json.loads(arq.read_text(encoding="utf-8")), senha)


def ler_senha(arquivo=None):
    if arquivo:
        return Path(arquivo).read_text(encoding="utf-8").strip()
    s = os.environ.get("SENHA_UTRAX_PERFORMANCE", "").strip()
    if not s:
        sys.exit("ERRO: defina SENHA_UTRAX_PERFORMANCE (ou use --senha-arquivo).")
    return s


def cmd_chave(senha):
    pub = publica_da_senha(senha)
    CHAVE_PUB.write_text(pub + "\n", encoding="utf-8")
    print("chave_publica.txt gravada:", pub)


def cmd_selar(arquivos):
    if not CHAVE_PUB.exists():
        sys.exit("ERRO: falta chave_publica.txt (rode `selar.py chave`).")
    pub = CHAVE_PUB.read_text(encoding="utf-8").strip()
    SELADO.mkdir(exist_ok=True)
    for a in arquivos:
        a = Path(a)
        dados = a.read_bytes()
        if a.suffix == ".json":
            json.loads(dados.decode("utf-8"))  # não lacra JSON quebrado
        destino = SELADO / f"{a.name}.enc"
        destino.write_text(json.dumps(lacrar(dados, pub)), encoding="utf-8")
        print("lacrado:", destino.relative_to(AQUI.parent.parent))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("chave"); p.add_argument("--senha-arquivo")
    p = sub.add_parser("selar"); p.add_argument("arquivos", nargs="+")
    p = sub.add_parser("abrir"); p.add_argument("nome"); p.add_argument("--para", required=True); p.add_argument("--senha-arquivo")
    p = sub.add_parser("inicial"); p.add_argument("--fonte", required=True); p.add_argument("--senha-arquivo")
    a = ap.parse_args()

    if a.cmd == "chave":
        cmd_chave(ler_senha(a.senha_arquivo))
    elif a.cmd == "selar":
        cmd_selar(a.arquivos)
    elif a.cmd == "abrir":
        Path(a.para).write_bytes(abrir_arquivo(a.nome, ler_senha(a.senha_arquivo)))
        print("aberto em", a.para, "(não commitar esse arquivo)")
    elif a.cmd == "inicial":
        cmd_chave(ler_senha(a.senha_arquivo))
        cmd_selar([Path(a.fonte) / n for n in ARQUIVOS])


if __name__ == "__main__":
    main()
