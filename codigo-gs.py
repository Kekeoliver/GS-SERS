import random
import time
import os
from datetime import datetime

# ── Cores ANSI para o terminal ─────────────────────────
# ─────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
VERDE  = "\033[92m"
AMARELO= "\033[93m"
VERMELHO="\033[91m"
CIANO  = "\033[96m"
DIM    = "\033[2m"
AZUL   = "\033[94m"

def cor_valor(val, ok, warn):
    """Retorna a cor ANSI conforme o limiar do parâmetro."""
    if val <= ok:
        return VERDE
    elif val <= warn:
        return AMARELO
    return VERMELHO

def clamp(v, minv, maxv):
    return max(minv, min(maxv, v))

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

# ── Estado inicial da missão ────────────────────────────────────
estado = {
    "solar": {
        "geracao": 4.2,       # kW
        "eficiencia": 87.0,   # %
        "angulo": 34.0,       # graus
        "irradiancia": 1360.0 # W/m²
    },
    "bateria": {
        "carga": 78.0,        # %
        "tensao": 48.3,       # V
        "temperatura": 22.0,  # °C
        "ciclos": 482
    },
    "temperatura": {
        "modulo_principal": 24.0,  # °C
        "reator": 68.0,            # °C
        "resfriamento": -12.0      # °C
    },
    "consumo": 3.3,               # kW
    "modulos": {
        "MOD-01 PROPULSÃO":   "NOMINAL",
        "MOD-02 COMUNICAÇÃO": "ATIVO",
        "MOD-03 CICLO VIDA":  "ATENÇÃO",
        "MOD-04 LABORATÓRIO": "NOMINAL",
        "MOD-05 SOLAR ARR.":  "OPERANDO",
        "MOD-06 EMERGÊNCIA":  "STANDBY"
    },
    "alertas": [],
    "status_geral": "OPERACIONAL",
    "tick": 0
}

# ── Log de alertas ──────────────────────────────────────────────
def adicionar_alerta(tipo, mensagem):
    hora = datetime.now().strftime("%H:%M:%S")
    tags = {"ok": "[OK]  ", "warn": "[WARN]", "crit": "[CRIT]", "info": "[INFO]"}
    tag = tags.get(tipo, "[INFO]")
    estado["alertas"].append((hora, tipo, tag, mensagem))
    if len(estado["alertas"]) > 12:
        estado["alertas"].pop(0)

# ── Barra de progresso ASCII ────────────────────────────────────
def barra(valor, maximo=100, largura=20, cor=VERDE):
    preenchido = int((valor / maximo) * largura)
    preenchido = clamp(preenchido, 0, largura)
    b = "█" * preenchido + "░" * (largura - preenchido)
    return f"{cor}{b}{RESET}"

# ── Cor do status do módulo ─────────────────────────────────────
def cor_modulo(status):
    return {
        "NOMINAL":   VERDE,
        "ATIVO":     VERDE,
        "OPERANDO":  VERDE,
        "ATENÇÃO":   AMARELO,
        "FALHA":     VERMELHO,
        "CRÍTICO":   VERMELHO,
        "DESATIVADO":VERMELHO,
        "STANDBY":   DIM
    }.get(status, RESET)

# ── Tomada de decisão automática (IA) ───────────────────────────
def analise_ia():
    s = estado
    bat = s["bateria"]["carga"]
    rea = s["temperatura"]["reator"]
    gen = s["solar"]["geracao"]
    con = s["consumo"]
    eff = s["solar"]["eficiencia"]

    # Situação crítica
    if rea > 90:
        s["status_geral"] = "CRÍTICO"
        return (VERMELHO,
            f"ALERTA CRÍTICO: Reator em {rea:.0f}°C. Ativando PROTOCOLO\n"
            f"  COOL-DOWN: resfriamento forçado + redução de carga 40%.\n"
            f"  Shutdown automático se ultrapassar 105°C.")
    if bat < 15:
        s["status_geral"] = "CRÍTICO"
        return (VERMELHO,
            f"EMERGÊNCIA ENERGÉTICA: Bateria em {bat:.0f}%. Ativando\n"
            f"  PROTOCOLO BLACKOUT-PREVENTION: MOD-04 suspenso,\n"
            f"  comunicação reduzida a 20%. Autonomia: ~{bat/2:.0f}min.")
    if gen < 1.0:
        s["status_geral"] = "CRÍTICO"
        return (VERMELHO,
            f"FALHA SOLAR: Geração caiu para {gen:.1f}kW. Ativando\n"
            f"  PROTOCOLO ECO: consumo reduzido, bateria assume carga.\n"
            f"  Autonomia estimada: {bat*0.5:.0f}h.")

    # Situação de atenção
    if rea > 70 or bat < 30 or gen < 2.0:
        s["status_geral"] = "ATENÇÃO"
        return (AMARELO,
            f"Parâmetros em zona de atenção. Geração: {gen:.1f}kW,\n"
            f"  Bateria: {bat:.0f}%, Reator: {rea:.0f}°C.\n"
            f"  Monitoramento intensificado. Aguardando normalização.")

    # Situação nominal
    excedente = max(0, gen - con)
    s["status_geral"] = "OPERACIONAL"
    return (VERDE,
        f"Sistema nominal. Eficiência: {eff:.0f}%, Geração: {gen:.1f}kW.\n"
        f"  Excedente: {excedente:.1f}kW sendo armazenado na bateria.\n"
        f"  Missão dentro dos parâmetros esperados.")

# ── Renderização do dashboard ───────────────────────────────────
def exibir_dashboard():
    limpar_tela()
    s = estado
    sol = s["solar"]
    bat = s["bateria"]
    tmp = s["temperatura"]
    con = s["consumo"]

    hora_atual = datetime.now().strftime("%H:%M:%S")
    cor_status = VERDE if s["status_geral"] == "OPERACIONAL" else AMARELO if s["status_geral"] == "ATENÇÃO" else VERMELHO

    # ── Cabeçalho ──
    print(f"{CIANO}{BOLD}{'='*65}{RESET}")
    print(f"{CIANO}{BOLD}  ⬡  HELIOS-7 — MONITORAMENTO ENERGÉTICO ESPACIAL{RESET}")
    print(f"{DIM}     Dados simulados | Atualização: {hora_atual} | Tick #{s['tick']}{RESET}")
    print(f"     Status: {cor_status}{BOLD}{s['status_geral']}{RESET}")
    print(f"{CIANO}{'='*65}{RESET}")

    # ── Painel Solar ──
    print(f"\n{AZUL}{BOLD}  ☀  PAINEL SOLAR FOTOVOLTAICO{RESET}")
    c = cor_valor(sol["geracao"], 5, 7)
    print(f"  Geração Atual    {barra(sol['geracao'], 6, 18, c)} {c}{sol['geracao']:.1f} kW{RESET}")
    c2 = cor_valor(100 - sol["eficiencia"], 20, 40)
    print(f"  Eficiência       {barra(sol['eficiencia'], 100, 18, c2)} {c2}{sol['eficiencia']:.0f}%{RESET}")
    print(f"  Irradiância      {CIANO}{sol['irradiancia']:.0f} W/m²{RESET}   Ângulo: {CIANO}{sol['angulo']:.1f}°{RESET}")

    # ── Bateria ──
    print(f"\n{AZUL}{BOLD}  ⚡  ARMAZENAMENTO DE ENERGIA{RESET}")
    bc = VERDE if bat["carga"] > 40 else AMARELO if bat["carga"] > 20 else VERMELHO
    print(f"  Carga            {barra(bat['carga'], 100, 18, bc)} {bc}{bat['carga']:.0f}%{RESET}")
    tc = cor_valor(bat["temperatura"], 40, 60)
    print(f"  Temperatura      {barra(bat['temperatura'], 80, 18, tc)} {tc}{bat['temperatura']:.0f}°C{RESET}")
    print(f"  Tensão           {CIANO}{bat['tensao']:.1f} V{RESET}   Ciclos: {CIANO}{bat['ciclos']}{RESET}/2000")

    # ── Temperatura ──
    print(f"\n{AZUL}{BOLD}  🌡  TEMPERATURA DOS MÓDULOS{RESET}")
    c = cor_valor(tmp["modulo_principal"], 50, 75)
    print(f"  Módulo Principal {barra(tmp['modulo_principal'], 100, 18, c)} {c}{tmp['modulo_principal']:.0f}°C{RESET}")
    c = cor_valor(tmp["reator"], 65, 85)
    print(f"  Reator Térmico   {barra(tmp['reator'], 105, 18, c)} {c}{tmp['reator']:.0f}°C{RESET}")
    print(f"  Resfriamento     {CIANO}{tmp['resfriamento']:.0f}°C{RESET}")

    # ── Balanço Energético ──
    excedente = max(0, sol["geracao"] - con)
    deficit   = max(0, con - sol["geracao"])
    autonomia = int((bat["carga"] / 100 * 50) / deficit) if deficit > 0 else 99
    print(f"\n{AZUL}{BOLD}  ⚖  BALANÇO ENERGÉTICO{RESET}")
    print(f"  Gerado:   {VERDE}{sol['geracao']:.1f} kW{RESET}   Consumo: {CIANO}{con:.1f} kW{RESET}")
    if excedente > 0:
        print(f"  Excedente:{VERDE} +{excedente:.1f} kW{RESET} → carregando bateria")
    else:
        print(f"  Déficit:  {VERMELHO} -{deficit:.1f} kW{RESET} → bateria supre o restante")
    print(f"  Autonomia estimada: {CIANO}{min(autonomia,99)}h{RESET}   Efic. geral: {CIANO}{sol['eficiencia']:.0f}%{RESET}")

    # ── Módulos Operacionais ──
    print(f"\n{AZUL}{BOLD}  📡  MÓDULOS OPERACIONAIS{RESET}")
    mods = list(s["modulos"].items())
    for i in range(0, len(mods), 2):
        esq = mods[i]
        dir_ = mods[i+1] if i+1 < len(mods) else None
        linha = f"  {cor_modulo(esq[1])}●{RESET} {esq[0]:<22} {cor_modulo(esq[1])}{esq[1]:<10}{RESET}"
        if dir_:
            linha += f"  {cor_modulo(dir_[1])}●{RESET} {dir_[0]:<22} {cor_modulo(dir_[1])}{dir_[1]}{RESET}"
        print(linha)

    # ── IA de Decisão ──
    ia_cor, ia_texto = analise_ia()
    print(f"\n{AZUL}{BOLD}  🤖  IA DE DECISÃO AUTOMÁTICA{RESET}")
    print(f"{DIM}  ┌{'─'*61}┐{RESET}")
    for linha in ia_texto.split("\n"):
        print(f"{DIM}  │{RESET} {ia_cor}{linha:<60}{RESET}{DIM}│{RESET}")
    print(f"{DIM}  └{'─'*61}┘{RESET}")

    # ── Log de Alertas ──
    print(f"\n{AZUL}{BOLD}  🔔  LOG DE ALERTAS{RESET}")
    cores_alert = {"ok": VERDE, "warn": AMARELO, "crit": VERMELHO, "info": CIANO}
    for hora, tipo, tag, msg in estado["alertas"][-6:]:
        c = cores_alert.get(tipo, RESET)
        print(f"  {DIM}{hora}{RESET} {c}{tag}{RESET} {msg}")

    print(f"\n{CIANO}{'='*65}{RESET}")
    print(f"{DIM}  [Q] Sair  [1] Falha Solar  [2] Superaquec.  [3] Bat. Crítica  [R] Reset{RESET}")
    print(f"{CIANO}{'='*65}{RESET}")

# ── Atualização física simulada ─────────────────────────────────
def atualizar_estado():
    s = estado
    sol = s["solar"]
    bat = s["bateria"]
    tmp = s["temperatura"]

    # Variações físicas realistas
    sol["angulo"]     = (sol["angulo"] + 0.3) % 90
    sol["irradiancia"]= clamp(sol["irradiancia"] + random.uniform(-20, 15), 800, 1414)
    sol["eficiencia"] = clamp(sol["eficiencia"] + random.uniform(-1.5, 1.0), 40, 98)
    sol["geracao"]    = clamp(sol["irradiancia"] * sol["eficiencia"] / 100 * 0.004, 0.2, 6.0)

    carregando = sol["geracao"] > s["consumo"]
    bat["carga"]      = clamp(bat["carga"] + (0.6 if carregando else -0.5) * random.uniform(0.5, 1.5), 0, 100)
    bat["tensao"]     = clamp(bat["tensao"] + (0.05 if carregando else -0.08), 36, 54)
    bat["temperatura"]= clamp(bat["temperatura"] + random.uniform(-0.3, 0.3), 15, 45)

    tmp["modulo_principal"] = clamp(tmp["modulo_principal"] + random.uniform(-0.5, 0.8), 10, 90)
    tmp["reator"]           = clamp(tmp["reator"] + random.uniform(-1.0, 1.5), 30, 105)

    s["consumo"] = clamp(s["consumo"] + random.uniform(-0.2, 0.2), 1.0, 5.5)
    s["tick"] += 1

    # Alertas automáticos por limiar
    if tmp["reator"] > 85:
        adicionar_alerta("crit", f"Reator em {tmp['reator']:.0f}°C — limite crítico excedido!")
    elif tmp["reator"] > 70 and s["tick"] % 4 == 0:
        adicionar_alerta("warn", f"Reator aquecendo: {tmp['reator']:.0f}°C — monitorar")

    if bat["carga"] < 15:
        adicionar_alerta("crit", f"Bateria crítica: {bat['carga']:.0f}% — risco de blackout!")
    elif bat["carga"] < 30 and s["tick"] % 3 == 0:
        adicionar_alerta("warn", f"Bateria baixa: {bat['carga']:.0f}%")

    if sol["geracao"] < 1.0:
        adicionar_alerta("warn", f"Geração solar reduzida: {sol['geracao']:.1f}kW")
    if bat["carga"] > 95 and s["tick"] % 5 == 0:
        adicionar_alerta("ok", "Bateria plenamente carregada — excedente gerenciado")
    if s["tick"] % 8 == 0:
        adicionar_alerta("info", "Telemetria sincronizada com a base em Terra")

# ── Eventos críticos manuais ────────────────────────────────────
def falha_solar():
    estado["solar"]["geracao"]   = 0.3
    estado["solar"]["eficiencia"]= 12.0
    estado["modulos"]["MOD-05 SOLAR ARR."] = "FALHA"
    adicionar_alerta("crit", "Falha catastrófica no array solar — geração: 0.3kW")
    adicionar_alerta("warn", "Protocolo ECO ativado — reduzindo consumo")
    adicionar_alerta("info", "Bateria assumindo suprimento da missão")

def superaquecimento():
    estado["temperatura"]["reator"] = 97.0
    estado["temperatura"]["modulo_principal"] = 58.0
    estado["modulos"]["MOD-03 CICLO VIDA"] = "CRÍTICO"
    adicionar_alerta("crit", "SUPERAQUECIMENTO: Reator em 97°C — ação imediata!")
    adicionar_alerta("warn", "Protocolo COOL-DOWN ativado — resfriamento forçado")
    adicionar_alerta("info", "Carga do reator reduzida em 40%")

def bateria_critica():
    estado["bateria"]["carga"]  = 8.0
    estado["bateria"]["tensao"] = 39.1
    estado["modulos"]["MOD-04 LABORATÓRIO"] = "DESATIVADO"
    adicionar_alerta("crit", "BATERIA CRÍTICA: 8% — risco de blackout total!")
    adicionar_alerta("warn", "Protocolo BLACKOUT-PREVENTION ativado")
    adicionar_alerta("info", "MOD-04 suspenso — priorizando suporte de vida")

def resetar():
    estado["solar"]       = {"geracao":4.2,"eficiencia":87.0,"angulo":34.0,"irradiancia":1360.0}
    estado["bateria"]     = {"carga":78.0,"tensao":48.3,"temperatura":22.0,"ciclos":482}
    estado["temperatura"] = {"modulo_principal":24.0,"reator":68.0,"resfriamento":-12.0}
    estado["consumo"]     = 3.3
    estado["modulos"]     = {
        "MOD-01 PROPULSÃO":   "NOMINAL",
        "MOD-02 COMUNICAÇÃO": "ATIVO",
        "MOD-03 CICLO VIDA":  "ATENÇÃO",
        "MOD-04 LABORATÓRIO": "NOMINAL",
        "MOD-05 SOLAR ARR.":  "OPERANDO",
        "MOD-06 EMERGÊNCIA":  "STANDBY"
    }
    adicionar_alerta("ok", "Sistema restaurado — todos os parâmetros nominais")

# ── Loop principal ──────────────────────────────────────────────
def main():
    # Alertas iniciais
    adicionar_alerta("info", "Sistema HELIOS-7 iniciado com sucesso")
    adicionar_alerta("ok",   "Painéis solares — geração estável em 4.2kW")
    adicionar_alerta("warn", "MOD-03 temperatura elevada — em monitoramento")
    adicionar_alerta("ok",   "Bateria em carga — 78% disponível")
    adicionar_alerta("info", "Comunicação com Terra — sinal nominal")

    # Verificar suporte a input não-bloqueante
    try:
        import select, sys
        suporta_select = hasattr(select, 'select') and os.name != 'nt'
    except ImportError:
        suporta_select = False

    print(f"{CIANO}{BOLD}")
    print("  ╔══════════════════════════════════════════════╗")
    print("  ║   HELIOS-7 — Monitoramento Energético        ║")
    print("  ║   Pressione ENTER para iniciar a simulação   ║")
    print("  ╚══════════════════════════════════════════════╝")
    print(f"{RESET}")
    input()

    while True:
        exibir_dashboard()

        # Input não-bloqueante
        if suporta_select:
            import sys
            rlist, _, _ = select.select([sys.stdin], [], [], 2.5)
            if rlist:
                cmd = sys.stdin.readline().strip().upper()
                if cmd == 'Q':
                    break
                elif cmd == '1':
                    falha_solar()
                elif cmd == '2':
                    superaquecimento()
                elif cmd == '3':
                    bateria_critica()
                elif cmd == 'R':
                    resetar()
        else:
            # Windows / fallback: atualiza automaticamente sem input
            time.sleep(2.5)

        atualizar_estado()

    limpar_tela()
    print(f"\n{CIANO}{BOLD}  Missão HELIOS-7 encerrada. Até a próxima! 🚀{RESET}\n")

if __name__ == "__main__":
    main()