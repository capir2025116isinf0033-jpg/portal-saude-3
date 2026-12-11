def imc(peso, altura):
    return peso / (altura ** 2)


def classificar_imc(valor):
    if valor < 18.5:
        return "Magreza", "azul"
    if valor < 25:
        return "Normal", "verde"
    if valor < 30:
        return "Sobrepeso", "amarelo"
    return "Obesidade", "vermelho"


def percentual_gordura(valor_imc, idade, sexo):
    pct = max(0, 1.20 * valor_imc + 0.23 * idade - 10.8 * (1 if sexo == "m" else 0) - 5.4)
    return pct


def classificar_gordura(pct, sexo):
    limites = [(5, "Essencial"), (13, "Atlético"), (17, "Fitness"), (24, "Aceitável")] if sexo == "m" else [(13, "Essencial"), (20, "Atlético"), (24, "Fitness"), (31, "Aceitável")]
    for limite, nome in limites:
        if pct <= limite:
            return nome
    return "Obesidade"


def metricas(peso, altura, idade, sexo):
    valor_imc = imc(peso, altura)
    pct = percentual_gordura(valor_imc, idade, sexo)
    classe, cor = classificar_imc(valor_imc)
    return {"imc": round(valor_imc, 1), "classe_imc": classe, "cor_imc": cor,
            "gordura": round(pct, 1), "classe_gordura": classificar_gordura(pct, sexo)}
