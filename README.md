# 🏍️ Sistema de Análise de Estoque e compra

## 💡 A Ideia do Projeto
Um sistema para automatizar a análise de estoque e pedidos de peças para uma concessionaria (que possui 4 lojas físicas). 

O objetivo é substituir um processo manual de planilhas complexas por um motor de regras inteligente que:
- Lê o arquivo bruto do ERP.
- Calcula o que precisa ser encomendado na fábrica.
- Identifica peças que podem ser realocadas entre as lojas (evitando compras desnecessárias).
- Bloqueia a compra automática de peças muito caras com baixa saída.

## 🛠️ Stack Tecnológica (Arquitetura Híbrida)
- **Node.js + TypeScript:** Para receber as requisições e orquestrar o sistema.
- **Python + Pandas:** Atuando como o "motor de dados" em segundo plano para processar milhares de linhas instantaneamente.
