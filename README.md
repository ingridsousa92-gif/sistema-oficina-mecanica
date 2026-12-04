# Sistema de Oficina Mecânica — Equipe 07

Projeto de Lógica de Programação usando Python, Streamlit e Pandas.

## Requisitos
- Python 3.9 ou superior
- Streamlit
- Pandas

## Instalação
No terminal, dentro da pasta do projeto:

```bash
pip install -r requirements.txt
```

## Execução

```bash
streamlit run app.py
```

## Funcionalidades
- Cadastro de proprietários e veículos com validação de placa duplicada.
- Cadastro de serviços/mão de obra e peças com preço e estoque.
- Abertura e acompanhamento de ordens de serviço.
- Estados: Aguardando, Em Manutenção e Concluída.
- Cálculo automático de mão de obra + peças.
- Desconto de 8% para pagamento à vista na conclusão da OS.
- Baixa das peças no estoque ao abrir a ordem.
- Histórico de manutenções pesquisável por placa.
- Relatório de OS por status e faturamento líquido acumulado.

## Persistência
Os dados são salvos automaticamente na pasta `dados/` em arquivos CSV. A pasta e os arquivos são criados na primeira execução.

## Observação para apresentação
Demonstre o cadastro de um veículo, o cadastro de pelo menos um serviço e uma peça, a abertura de uma OS, a mudança de status para Em Manutenção e depois Concluída, o desconto à vista e a pesquisa do histórico pela placa.
