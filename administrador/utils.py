import re
import unicodedata


def so_digitos(valor):
    return re.sub(r"\D", "", str(valor or ""))


def formatar_cpf(valor):
    d = so_digitos(valor)[:11]
    if len(d) != 11:
        return d
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def formatar_telefone(valor):
    d = so_digitos(valor)[:11]
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    return d


def cpf_valido(valor):
    d = so_digitos(valor)
    if len(d) != 11 or d == d[0] * 11:
        return False

    def digito(base):
        soma = sum(int(d[i]) * (base + 1 - i) for i in range(base))
        resto = (soma * 10) % 11
        return 0 if resto == 10 else resto

    return digito(9) == int(d[9]) and digito(10) == int(d[10])


def ler_registro(texto):
    m = re.match(r"^\s*(\d{3,10})\s*[-/]\s*([A-Za-z]{2})\s*$", str(texto or ""))
    return (m.group(1), m.group(2).upper()) if m else None


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFD", str(texto or ""))
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn").lower()
