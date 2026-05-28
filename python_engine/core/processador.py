# python_engine/core/processador.py
import pandas as pd
import sys
import json

def processar_arquivo(caminho_arquivo):
    try:
        # sep=';' -> Avisa que as colunas são separadas por ponto e vírgula
        # decimal=',' -> Avisa que R$ 250,50 é um número e não um texto
        # encoding='utf-8' ou 'latin1' -> Ajuda a ler acentos sem bugar
        df = pd.read_csv(caminho_arquivo, sep=';', decimal=',', encoding='utf-8')
        
        # 2. MAPEAMENTO DE COLUNAS OBRIGATÓRIAS: Sku, Produto, Pontos, Qtd Estoque, Qtd em Trânsito, Custo Médio
        colunas_importantes = [
            'Empresa', 'Sku', 'Produto', 'Pontos', 
            'Qtd Estoque', 'Qtd Pend.', 'Custo Médio'
        ]
        
        # Validação de segurança: Verifica se as colunas realmente existem no arquivo
        # Se alguém mudar o nome da coluna no ERP, o script avisa em vez de quebrar em silêncio
        colunas_ausentes = [col for col in colunas_importantes if col not in df.columns]
        if colunas_ausentes:
            raise ValueError(f"Colunas obrigatórias ausentes no arquivo: {colunas_ausentes}")

        df_limpo = df[colunas_importantes].copy()

        # 3. TRATAMENTO DE DADOS
        # No mundo real, células vazias no Excel viram "NaN" (Not a Number) no Pandas.
        # Se tentarmos fazer contas com NaN, o resultado será NaN. Por isso, preenchemos com 0.
        df_limpo['Pontos'] = df_limpo['Pontos'].fillna(0)
        df_limpo['Custo Médio'] = df_limpo['Custo Médio'].fillna(0)
        df_limpo['Qtd Pend.'] = df_limpo['Qtd Pend.'].fillna(0)

        # 4. O PIVOT (TRANSFORMAÇÃO VETORIAL)
        # index: Informações que pertencem ao produto (não mudam de loja pra loja)
        # columns: O que vai virar coluna (as Lojas)
        df_pivot = df_limpo.pivot_table(
            index=['Sku', 'Produto', 'Pontos', 'Custo Médio'], 
            columns='Empresa',
            values=['Qtd Estoque', 'Qtd Pend.'],
            fill_value=0,
            aggfunc='sum' # SEGURANÇA: Se houver 2 linhas do mesmo SKU na mesma loja, ele soma em vez de dar erro!
        )

        # 5. ACHATAMENTO (Flattening)
        # Junta o nome do valor com a loja (Ex: "Qtd Estoque_PN", "Qtd Pend._JM")
        df_pivot.columns = [f'{col[0]}_{col[1]}' for col in df_pivot.columns]
        df_pivot = df_pivot.reset_index()

        # 6. SAÍDA (Comunicação com o Node.js)
        resultado_json = df_pivot.to_json(orient='records')
        print(resultado_json)

    except Exception as e:
        # Contrato de comunicação: sempre devolver JSON
        erro = {"status": "erro", "mensagem": str(e)}
        print(json.dumps(erro))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        caminho = sys.argv[1] 
        processar_arquivo(caminho)
    else:
        # Tratamento caso o script seja chamado sem o caminho do arquivo
        print(json.dumps({"status": "erro", "mensagem": "Caminho do arquivo não fornecido."}))