from django import template

register = template.Library()

CORES = ["#0f7a6d", "#7c3aed", "#b45309", "#db2777", "#0369a1"]


@register.filter
def iniciais(nome):
    partes = [p for p in str(nome or "").split() if p]
    if not partes:
        return "?"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


@register.filter
def cor_avatar(pk):
    try:
        n = int(pk)
    except (TypeError, ValueError):
        n = 1
    return CORES[abs(n - 1) % len(CORES)]
