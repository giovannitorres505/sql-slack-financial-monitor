# Financial Alert Service

Este projeto consiste em um serviço de automação desenvolvido em Python para o monitoramento contínuo de transações financeiras em bancos de dados relacionais. O sistema identifica movimentações que atingem determinados critérios de valor e encaminha notificações estruturadas para canais do Slack.

## Funcionalidades

* **Monitoramento Transacional**: Execução de consultas periódicas em bancos de dados MySQL/Aurora para detecção de saques de alto valor.
* **Gestão de Alertas**: Implementação de lógica de controle de limiares (*thresholds*) por cliente, garantindo que alertas sejam disparados apenas em novos patamares de acumulação diária, evitando redundância de notificações.
* **Formatação de Dados**: Geração de relatórios em formato tabular diretamente no corpo da mensagem de alerta para facilitar a leitura técnica.
* **Segurança de Credenciais**: Estrutura adaptada para o uso de variáveis de ambiente, impossibilitando a exposição de dados sensíveis de infraestrutura no código-fonte.

## Requisitos de Sistema

* Python 3.x
* Acesso a servidor MySQL ou instâncias Amazon RDS/Aurora
* Webhook configurado no Slack

## Instalação e Dependências

Para instalar as bibliotecas necessárias, execute o comando abaixo:

```bash
pip install pymysql requests python-dotenv
