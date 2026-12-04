import os
import json
from datetime import datetime
import pandas as pd
import streamlit as st

# =========================================================
# SISTEMA DE OFICINA MECÂNICA - EQUIPE 07
# Python + Streamlit + Pandas + arquivos CSV
# =========================================================

st.set_page_config(
    page_title="Oficina Mecânica | Equipe 07",
    page_icon="🔧",
    layout="wide"
)

PASTA_DADOS = "dados"
ARQ_VEICULOS = os.path.join(PASTA_DADOS, "veiculos.csv")
ARQ_SERVICOS = os.path.join(PASTA_DADOS, "servicos.csv")
ARQ_PECAS = os.path.join(PASTA_DADOS, "pecas.csv")
ARQ_OS = os.path.join(PASTA_DADOS, "ordens_servico.csv")

COLUNAS = {
    ARQ_VEICULOS: ["proprietario", "placa", "modelo"],
    ARQ_SERVICOS: ["nome", "descricao", "valor"],
    ARQ_PECAS: ["nome", "descricao", "valor", "estoque"],
    ARQ_OS: [
        "numero", "data_abertura", "proprietario", "placa", "modelo",
        "servicos", "pecas", "mao_de_obra", "valor_pecas", "subtotal",
        "desconto", "total", "forma_pagamento", "status", "data_conclusao"
    ],
}

os.makedirs(PASTA_DADOS, exist_ok=True)


# --------------------- PERSISTÊNCIA -----------------------
def carregar_csv(caminho):
    """Carrega um arquivo CSV. Se não existir, cria uma tabela vazia."""
    if os.path.exists(caminho):
        try:
            df = pd.read_csv(caminho)
            return df.to_dict(orient="records")
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            return []
    return []


def salvar_csv(caminho, registros):
    """Salva uma lista de dicionários em CSV."""
    colunas = COLUNAS[caminho]
    df = pd.DataFrame(registros, columns=colunas)
    df.to_csv(caminho, index=False, encoding="utf-8-sig")


def inicializar_dados():
    """Inicializa os dados da sessão e garante os arquivos CSV."""
    chaves = {
        "veiculos": (ARQ_VEICULOS, []),
        "servicos": (ARQ_SERVICOS, []),
        "pecas": (ARQ_PECAS, []),
        "ordens": (ARQ_OS, []),
    }
    for chave, (arquivo, vazio) in chaves.items():
        if chave not in st.session_state:
            st.session_state[chave] = carregar_csv(arquivo)
        if not os.path.exists(arquivo):
            salvar_csv(arquivo, vazio)


def persistir(chave):
    arquivos = {
        "veiculos": ARQ_VEICULOS,
        "servicos": ARQ_SERVICOS,
        "pecas": ARQ_PECAS,
        "ordens": ARQ_OS,
    }
    salvar_csv(arquivos[chave], st.session_state[chave])


# --------------------- FUNÇÕES AUXILIARES ----------------
def moeda(valor):
    return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def normalizar_placa(placa):
    return placa.strip().upper().replace("-", "").replace(" ", "")


def proximo_numero_os():
    numeros = [int(os_item["numero"]) for os_item in st.session_state.ordens]
    return max(numeros, default=0) + 1


def calcular_total(mao_de_obra, valor_pecas, pagamento=""):
    """Aplica 8% de desconto somente para pagamento à vista."""
    subtotal = float(mao_de_obra) + float(valor_pecas)
    desconto = subtotal * 0.08 if pagamento == "À vista" else 0.0
    return round(subtotal, 2), round(desconto, 2), round(subtotal - desconto, 2)


def formatar_tabela(registros):
    if registros:
        st.dataframe(pd.DataFrame(registros), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum registro encontrado.")


def encontrar_veiculo(placa):
    placa = normalizar_placa(placa)
    for veiculo in st.session_state.veiculos:
        if normalizar_placa(veiculo["placa"]) == placa:
            return veiculo
    return None


def encontrar_os(numero):
    for ordem in st.session_state.ordens:
        if int(ordem["numero"]) == int(numero):
            return ordem
    return None


inicializar_dados()

# --------------------- CABEÇALHO E MENU ------------------
st.sidebar.title("🔧 Oficina Mecânica")
st.sidebar.caption("Sistema de Ordens de Serviço")
pagina = st.sidebar.radio(
    "Navegação",
    [
        "Painel inicial",
        "Cadastro de clientes e veículos",
        "Cadastro de serviços e peças",
        "Ordens de serviço",
        "Histórico por placa",
        "Relatórios",
    ],
)
st.sidebar.divider()
st.sidebar.caption("Projeto acadêmico — Equipe 07")


# =========================================================
# PAINEL INICIAL
# =========================================================
if pagina == "Painel inicial":
    st.title("🔧 Sistema de Oficina Mecânica")
    st.write("Gerencie clientes, veículos, serviços, peças e ordens de serviço em um só lugar.")
    total_os = len(st.session_state.ordens)
    aguardando = sum(1 for o in st.session_state.ordens if o["status"] == "Aguardando")
    manutencao = sum(1 for o in st.session_state.ordens if o["status"] == "Em Manutenção")
    concluidas = [o for o in st.session_state.ordens if o["status"] == "Concluída"]
    faturamento = sum(float(o["total"]) for o in concluidas)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de OS", total_os)
    c2.metric("Aguardando", aguardando)
    c3.metric("Em manutenção", manutencao)
    c4.metric("Faturamento líquido", moeda(faturamento))

    st.subheader("Acompanhamento das ordens recentes")
    recentes = sorted(st.session_state.ordens, key=lambda x: int(x["numero"]), reverse=True)[:5]
    if recentes:
        resumo = [
            {
                "OS": o["numero"],
                "Placa": o["placa"],
                "Proprietário": o["proprietario"],
                "Total": moeda(o["total"]),
                "Status": o["status"],
            }
            for o in recentes
        ]
        formatar_tabela(resumo)
    else:
        st.info("Ainda não há ordens de serviço. Comece cadastrando um veículo e abrindo uma OS.")

    st.subheader("Como usar")
    st.markdown(
        """
        1. Cadastre o proprietário e o veículo.
        2. Cadastre os serviços oferecidos e as peças disponíveis.
        3. Abra uma ordem de serviço e selecione os serviços e componentes.
        4. Atualize o andamento da OS e, ao concluir, informe a forma de pagamento.
        5. Consulte o histórico pela placa e acompanhe os indicadores no relatório.
        """
    )


# =========================================================
# CADASTRO DE CLIENTES E VEÍCULOS
# =========================================================
elif pagina == "Cadastro de clientes e veículos":
    st.title("Cadastro de clientes e veículos")
    st.write("Registre o nome do proprietário, a placa e o modelo do veículo.")

    with st.form("form_veiculo", clear_on_submit=True):
        proprietario = st.text_input("Nome do proprietário")
        placa = st.text_input("Placa do veículo", placeholder="Ex.: ABC1D23")
        modelo = st.text_input("Modelo do veículo", placeholder="Ex.: Fiat Uno")
        enviar = st.form_submit_button("Cadastrar veículo")

    if enviar:
        placa_limpa = normalizar_placa(placa)
        if not proprietario.strip() or not placa_limpa or not modelo.strip():
            st.error("Preencha todos os campos. Nenhum campo pode ficar vazio.")
        elif len(placa_limpa) not in (7,):
            st.error("Informe uma placa válida com 7 caracteres.")
        elif encontrar_veiculo(placa_limpa):
            st.error("Já existe um veículo cadastrado com essa placa.")
        else:
            st.session_state.veiculos.append({
                "proprietario": proprietario.strip(),
                "placa": placa_limpa,
                "modelo": modelo.strip(),
            })
            persistir("veiculos")
            st.success("Veículo cadastrado com sucesso!")

    st.subheader("Veículos cadastrados")
    busca = st.text_input("Buscar por proprietário, placa ou modelo", key="busca_veiculos")
    lista = st.session_state.veiculos
    if busca.strip():
        termo = busca.strip().lower()
        lista = [
            v for v in lista
            if termo in v["proprietario"].lower()
            or termo in v["placa"].lower()
            or termo in v["modelo"].lower()
        ]
    formatar_tabela(lista)


# =========================================================
# CADASTRO DE SERVIÇOS E PEÇAS
# =========================================================
elif pagina == "Cadastro de serviços e peças":
    st.title("Tabela de serviços e peças")
    aba_servicos, aba_pecas = st.tabs(["Serviços / mão de obra", "Peças / componentes"])

    with aba_servicos:
        st.subheader("Cadastrar serviço")
        with st.form("form_servico", clear_on_submit=True):
            nome_servico = st.text_input("Nome do serviço")
            descricao_servico = st.text_input("Descrição")
            valor_servico = st.number_input("Valor da mão de obra (R$)", min_value=0.0, step=5.0)
            salvar_servico = st.form_submit_button("Salvar serviço")
        if salvar_servico:
            if not nome_servico.strip():
                st.error("Informe o nome do serviço.")
            elif valor_servico <= 0:
                st.error("O valor do serviço deve ser maior que zero.")
            elif any(s["nome"].lower() == nome_servico.strip().lower() for s in st.session_state.servicos):
                st.error("Já existe um serviço com esse nome.")
            else:
                st.session_state.servicos.append({
                    "nome": nome_servico.strip(),
                    "descricao": descricao_servico.strip(),
                    "valor": round(float(valor_servico), 2),
                })
                persistir("servicos")
                st.success("Serviço cadastrado!")
        st.subheader("Serviços disponíveis")
        formatar_tabela(st.session_state.servicos)

    with aba_pecas:
        st.subheader("Cadastrar peça")
        with st.form("form_peca", clear_on_submit=True):
            nome_peca = st.text_input("Nome da peça")
            descricao_peca = st.text_input("Descrição da peça")
            valor_peca = st.number_input("Preço unitário (R$)", min_value=0.0, step=1.0)
            estoque_peca = st.number_input("Quantidade em estoque", min_value=0, step=1)
            salvar_peca = st.form_submit_button("Salvar peça")
        if salvar_peca:
            if not nome_peca.strip():
                st.error("Informe o nome da peça.")
            elif valor_peca <= 0:
                st.error("O preço da peça deve ser maior que zero.")
            elif any(p["nome"].lower() == nome_peca.strip().lower() for p in st.session_state.pecas):
                st.error("Já existe uma peça com esse nome.")
            else:
                st.session_state.pecas.append({
                    "nome": nome_peca.strip(),
                    "descricao": descricao_peca.strip(),
                    "valor": round(float(valor_peca), 2),
                    "estoque": int(estoque_peca),
                })
                persistir("pecas")
                st.success("Peça cadastrada!")
        st.subheader("Peças disponíveis")
        formatar_tabela(st.session_state.pecas)


# =========================================================
# ORDENS DE SERVIÇO
# =========================================================
elif pagina == "Ordens de serviço":
    st.title("Ordens de serviço")
    aba_abrir, aba_atualizar, aba_consultar = st.tabs(
        ["Abrir nova OS", "Atualizar andamento / concluir", "Consultar ordens"]
    )

    with aba_abrir:
        st.subheader("Abertura de ordem de serviço")
        if not st.session_state.veiculos:
            st.warning("Cadastre pelo menos um veículo antes de abrir uma ordem de serviço.")
        elif not st.session_state.servicos and not st.session_state.pecas:
            st.warning("Cadastre serviços ou peças antes de abrir uma ordem de serviço.")
        else:
            opcoes_veiculos = {
                f'{v["placa"]} — {v["modelo"]} ({v["proprietario"]})': v
                for v in st.session_state.veiculos
            }
            escolha_veiculo = st.selectbox("Selecione o veículo", list(opcoes_veiculos.keys()))
            veiculo = opcoes_veiculos[escolha_veiculo]

            servicos_escolhidos = st.multiselect(
                "Serviços / mão de obra",
                [s["nome"] for s in st.session_state.servicos],
            )
            pecas_escolhidas = st.multiselect(
                "Peças que serão utilizadas",
                [p["nome"] for p in st.session_state.pecas],
            )

            quantidades = {}
            if pecas_escolhidas:
                st.markdown("**Quantidade de cada peça**")
                colunas_qtd = st.columns(min(3, len(pecas_escolhidas)))
                for i, nome in enumerate(pecas_escolhidas):
                    peca = next(p for p in st.session_state.pecas if p["nome"] == nome)
                    with colunas_qtd[i % len(colunas_qtd)]:
                        quantidades[nome] = st.number_input(
                            f"{nome} (estoque: {int(peca['estoque'])})",
                            min_value=1,
                            max_value=max(1, int(peca["estoque"])),
                            value=1,
                            step=1,
                            key=f"qtd_{nome}",
                            disabled=int(peca["estoque"]) <= 0,
                        )

            mao_de_obra = sum(
                float(s["valor"]) for s in st.session_state.servicos
                if s["nome"] in servicos_escolhidos
            )
            valor_componentes = 0.0
            pecas_os = []
            estoque_ok = True
            for nome in pecas_escolhidas:
                peca = next(p for p in st.session_state.pecas if p["nome"] == nome)
                qtd = int(quantidades.get(nome, 1))
                if qtd > int(peca["estoque"]) or int(peca["estoque"]) <= 0:
                    estoque_ok = False
                valor_item = float(peca["valor"]) * qtd
                valor_componentes += valor_item
                pecas_os.append({
                    "nome": nome,
                    "quantidade": qtd,
                    "valor_unitario": float(peca["valor"]),
                    "total": round(valor_item, 2),
                })

            subtotal = mao_de_obra + valor_componentes
            st.divider()
            c1, c2, c3 = st.columns(3)
            c1.metric("Mão de obra", moeda(mao_de_obra))
            c2.metric("Peças / componentes", moeda(valor_componentes))
            c3.metric("Subtotal estimado", moeda(subtotal))

            if st.button("Abrir ordem de serviço", type="primary"):
                if not servicos_escolhidos and not pecas_escolhidas:
                    st.error("Selecione pelo menos um serviço ou uma peça.")
                elif not estoque_ok:
                    st.error("Estoque insuficiente para uma ou mais peças selecionadas.")
                else:
                    servicos_os = []
                    for s in st.session_state.servicos:
                        if s["nome"] in servicos_escolhidos:
                            servicos_os.append({
                                "nome": s["nome"],
                                "valor": float(s["valor"]),
                            })
                    # A OS reserva/baixa as peças do estoque no momento da abertura.
                    for item in pecas_os:
                        peca = next(p for p in st.session_state.pecas if p["nome"] == item["nome"])
                        peca["estoque"] = int(peca["estoque"]) - int(item["quantidade"])
                    numero = proximo_numero_os()
                    ordem = {
                        "numero": numero,
                        "data_abertura": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "proprietario": veiculo["proprietario"],
                        "placa": veiculo["placa"],
                        "modelo": veiculo["modelo"],
                        "servicos": json.dumps(servicos_os, ensure_ascii=False),
                        "pecas": json.dumps(pecas_os, ensure_ascii=False),
                        "mao_de_obra": round(mao_de_obra, 2),
                        "valor_pecas": round(valor_componentes, 2),
                        "subtotal": round(subtotal, 2),
                        "desconto": 0.0,
                        "total": round(subtotal, 2),
                        "forma_pagamento": "Não informado",
                        "status": "Aguardando",
                        "data_conclusao": "",
                    }
                    st.session_state.ordens.append(ordem)
                    persistir("ordens")
                    persistir("pecas")
                    st.success(f"Ordem de Serviço nº {numero} aberta com sucesso!")

    with aba_atualizar:
        st.subheader("Atualizar status da OS")
        ordens_abertas = [o for o in st.session_state.ordens if o["status"] != "Concluída"]
        if not ordens_abertas:
            st.info("Não existem ordens aguardando ou em manutenção.")
        else:
            mapa_os = {
                f'OS {o["numero"]} — {o["placa"]} — {o["proprietario"]} ({o["status"]})': o
                for o in ordens_abertas
            }
            escolha_os = st.selectbox("Selecione a ordem", list(mapa_os.keys()))
            ordem = mapa_os[escolha_os]
            st.write(f"**Veículo:** {ordem['modelo']} | **Placa:** {ordem['placa']}")
            st.write(f"**Subtotal:** {moeda(ordem['subtotal'])}")
            novo_status = st.selectbox(
                "Novo status",
                ["Aguardando", "Em Manutenção", "Concluída"],
                index=["Aguardando", "Em Manutenção", "Concluída"].index(ordem["status"]),
            )
            pagamento = "Não informado"
            if novo_status == "Concluída":
                pagamento = st.radio("Forma de pagamento", ["À vista", "A prazo"], horizontal=True)
                subtotal_calc, desconto_calc, total_calc = calcular_total(
                    ordem["mao_de_obra"], ordem["valor_pecas"], pagamento
                )
                st.info(
                    f"Subtotal: {moeda(subtotal_calc)} | Desconto: {moeda(desconto_calc)} "
                    f"| Total líquido: {moeda(total_calc)}"
                )
            if st.button("Salvar atualização", type="primary"):
                ordem["status"] = novo_status
                if novo_status == "Concluída":
                    _, desconto, total = calcular_total(
                        ordem["mao_de_obra"], ordem["valor_pecas"], pagamento
                    )
                    ordem["desconto"] = desconto
                    ordem["total"] = total
                    ordem["forma_pagamento"] = pagamento
                    ordem["data_conclusao"] = datetime.now().strftime("%d/%m/%Y %H:%M")
                persistir("ordens")
                st.success("Ordem de serviço atualizada!")

    with aba_consultar:
        st.subheader("Todas as ordens de serviço")
        filtro_status = st.selectbox(
            "Filtrar por status",
            ["Todos", "Aguardando", "Em Manutenção", "Concluída"],
            key="filtro_status_os",
        )
        ordens_exibir = st.session_state.ordens
        if filtro_status != "Todos":
            ordens_exibir = [o for o in ordens_exibir if o["status"] == filtro_status]
        tabela_os = [
            {
                "OS": o["numero"],
                "Abertura": o["data_abertura"],
                "Proprietário": o["proprietario"],
                "Placa": o["placa"],
                "Subtotal": moeda(o["subtotal"]),
                "Desconto": moeda(o["desconto"]),
                "Total": moeda(o["total"]),
                "Pagamento": o["forma_pagamento"],
                "Status": o["status"],
            }
            for o in ordens_exibir
        ]
        formatar_tabela(tabela_os)


# =========================================================
# HISTÓRICO DE MANUTENÇÕES POR PLACA
# =========================================================
elif pagina == "Histórico por placa":
    st.title("Histórico de manutenções")
    st.write("Pesquise todas as ordens de serviço associadas a uma placa.")
    placa_busca = st.text_input("Digite a placa do veículo", placeholder="Ex.: ABC1D23")
    if st.button("Pesquisar histórico"):
        placa_limpa = normalizar_placa(placa_busca)
        if not placa_limpa:
            st.error("Digite uma placa para realizar a pesquisa.")
        else:
            historico = [
                o for o in st.session_state.ordens
                if normalizar_placa(o["placa"]) == placa_limpa
            ]
            if historico:
                st.success(f"Foram encontradas {len(historico)} ordem(ns) para a placa {placa_limpa}.")
                for o in sorted(historico, key=lambda x: int(x["numero"]), reverse=True):
                    with st.expander(f'OS {o["numero"]} — {o["data_abertura"]} — {o["status"]}'):
                        st.write(f'**Proprietário:** {o["proprietario"]}')
                        st.write(f'**Veículo:** {o["modelo"]}')
                        st.write(f'**Serviços:** {", ".join(x["nome"] for x in json.loads(o["servicos"])) or "Nenhum"}')
                        itens_pecas = json.loads(o["pecas"])
                        st.write("**Peças:**")
                        if itens_pecas:
                            st.dataframe(pd.DataFrame(itens_pecas), use_container_width=True, hide_index=True)
                        else:
                            st.write("Nenhuma peça utilizada.")
                        st.write(f'**Mão de obra:** {moeda(o["mao_de_obra"])}')
                        st.write(f'**Peças:** {moeda(o["valor_pecas"])}')
                        st.write(f'**Desconto:** {moeda(o["desconto"])}')
                        st.write(f'**Total:** {moeda(o["total"])}')
                        st.write(f'**Pagamento:** {o["forma_pagamento"]}')
            else:
                st.warning("Nenhuma manutenção encontrada para essa placa.")


# =========================================================
# RELATÓRIOS
# =========================================================
elif pagina == "Relatórios":
    st.title("Relatórios gerenciais")
    ordens = st.session_state.ordens
    aguardando = [o for o in ordens if o["status"] == "Aguardando"]
    manutencao = [o for o in ordens if o["status"] == "Em Manutenção"]
    concluidas = [o for o in ordens if o["status"] == "Concluída"]
    faturamento_liquido = sum(float(o["total"]) for o in concluidas)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Aguardando", len(aguardando))
    c2.metric("Em manutenção", len(manutencao))
    c3.metric("Concluídas", len(concluidas))
    c4.metric("Faturamento líquido", moeda(faturamento_liquido))

    st.subheader("Volume de ordens por status")
    dados_status = pd.DataFrame({
        "Status": ["Aguardando", "Em Manutenção", "Concluída"],
        "Quantidade": [len(aguardando), len(manutencao), len(concluidas)],
    })
    st.bar_chart(dados_status.set_index("Status"))

    st.subheader("Faturamento das ordens concluídas")
    if concluidas:
        dados_faturamento = [
            {
                "OS": o["numero"],
                "Placa": o["placa"],
                "Proprietário": o["proprietario"],
                "Subtotal": moeda(o["subtotal"]),
                "Desconto": moeda(o["desconto"]),
                "Faturamento líquido": moeda(o["total"]),
                "Pagamento": o["forma_pagamento"],
                "Conclusão": o["data_conclusao"],
            }
            for o in concluidas
        ]
        formatar_tabela(dados_faturamento)
    else:
        st.info("Ainda não existem ordens concluídas para compor o faturamento.")

    st.caption("O faturamento líquido considera somente OS concluídas e já inclui o desconto aplicado no pagamento à vista.")
