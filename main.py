import os
import time
import pymysql
import requests
from datetime import datetime

# Credenciais carregadas de variáveis de ambiente do sistema
# Para testar localmente, você pode definir no terminal ou usar um arquivo .env
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'seu-cluster.rds.amazonaws.com'),
    'user': os.getenv('DB_USER', 'usuario_db'),
    'password': os.getenv('DB_PASSWORD', 'senha_secreta'),
    'database': os.getenv('DB_NAME', 'nome_do_banco'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'cursorclass': pymysql.cursors.DictCursor
}

SLACK_WEBHOOK_URL = os.getenv('SLACK_WEBHOOK_URL', 'https://hooks.slack.com/services/TOKEN_AQUI')

# Query para saques acima de R$ 200.000,00 no dia
QUERY_HIGH_WITHDRAWALS = """
SELECT
    c.external_id AS client_id,
    c.doc_number,
    SUM(p.amount) / 100 AS total_sacado
FROM payments p
INNER JOIN clients c ON p.client_id = c.id
WHERE
    p.operation_type = 'WITHDRAWAL'
    AND p.create_time >= CURDATE()
    AND p.create_time < CURDATE() + INTERVAL 1 DAY
    AND p.status = 'COMPLETED'
GROUP BY c.external_id, c.doc_number
HAVING SUM(p.amount) > 20000000
ORDER BY total_sacado DESC;
"""

def send_to_slack(message):
    payload = {"text": message}
    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=payload)
        response.raise_for_status()
    except Exception as e:
        print(f"Erro ao enviar mensagem ao Slack: {e}")

def format_high_withdrawals(results):
    header = f"{'Cliente ID':<15} | {'CPF/CNPJ':<18} | {'Total Sacado (R$)':>18}"
    separator = "-" * len(header)
    rows = [header, separator]

    for row in results:
        client_id = str(row['client_id']).ljust(15)
        doc_number = str(row['doc_number']).ljust(18)
        # Formatação de moeda brasileira
        total = "R$ " + f"{row['total_sacado']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".").rjust(12)
        rows.append(f"{client_id} | {doc_number} | {total}")

    return "```\n" + "\n".join(rows) + "\n```"

alert_thresholds = {}

def check_high_withdrawals():
    global alert_thresholds
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            cursor.execute(QUERY_HIGH_WITHDRAWALS)
            results = cursor.fetchall()

            alert_list = []

            for row in results:
                client_id = row['client_id']
                total_sacado = row['total_sacado']

                if client_id not in alert_thresholds:
                    alert_thresholds[client_id] = 200000

                while total_sacado >= alert_thresholds[client_id]:
                    alert_list.append(row)
                    alert_thresholds[client_id] += 200000

            if alert_list:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                message = f"*🚨 Alerta de Saques diários acima de R$ 200.000,00*\n🕒 `{timestamp}`\n\n"
                message += format_high_withdrawals(alert_list)
                send_to_slack(message)
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Nenhum novo limiar ultrapassado.")

    except Exception as e:
        print(f"Erro no processo: {e}")
    finally:
        if connection:
            connection.close()

if __name__ == "__main__":
    print("🚀 Monitoramento iniciado...")
    while True:
        check_high_withdrawals()
        time.sleep(60)
