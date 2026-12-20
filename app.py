import os
# Permite ler variáveis do computador.

from dotenv import load_dotenv
# Função que lê o arquivo .env.

import mysql.connector
# Conector que conversa com o MySQL.

from flask import Flask, jsonify, render_template, request, redirect
# render_template preenche um modelo HTML (da pasta templates) com dados.

load_dotenv()
# Lê o .env uma vez, quando o programa começa.

app = Flask(__name__)
# Cria o aplicativo (o "garçom").

app.json.ensure_ascii = False
# Faz o JSON mostrar acentos normalmente.


def conectar():
    # Abre uma conexão com o MySQL.
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        # Endereço do servidor, lido do .env.
        user=os.getenv("DB_USER"),
        # Usuário do banco, lido do .env.
        password=os.getenv("DB_PASSWORD"),
        # Senha, lida do .env (nunca escrita aqui).
        database=os.getenv("DB_NAME"),
        # Nome do banco, lido do .env.
    )
    # Devolve a conexão pronta.


def buscar_transacoes():
    # Função nova: vai ao banco e traz todas as transações.
    conexao = conectar()
    # Abre a conexão.
    cursor = conexao.cursor(dictionary=True)
    # Cada linha vem como dicionário (com o nome das colunas).
    cursor.execute("SELECT * FROM transacoes ORDER BY data DESC")
    # Pede todas as transações, da mais recente para a mais antiga.
    linhas = cursor.fetchall()
    # Pega todas as linhas que o MySQL devolveu.
    cursor.close()
    conexao.close()
    # Fecha tudo ao terminar.
    return linhas
    # Entrega a lista de transações para quem chamou a função.


@app.route("/")
def inicio():
     transacoes = buscar_transacoes()
     total_receitas = 0
    # Caixinha das receitas, começa vazia (zero).
     total_gastos = 0
    # Caixinha dos gastos, começa vazia (zero).

     for t in transacoes:
        # Olha uma linha por vez. Em cada volta, "t" é uma transação.
        if t["tipo"] == "receita":
            # Se esta linha é uma receita...
            total_receitas += t["valor"]
            # ...coloca o valor na caixinha das receitas. (+= quer dizer "some a ela mesma").
        else:
            # Se não é receita (então é gasto)...
            total_gastos += t["valor"]
            # ...coloca o valor na caixinha dos gastos.

     saldo = total_receitas - total_gastos
    # Saldo = o que entrou menos o que saiu.
    # Busca as transações no banco.
     return render_template("index.html", transacoes=transacoes, total_receitas=total_receitas, total_gastos=total_gastos, saldo=saldo)
    # Entrega ao HTML a lista e os três totais, cada um com o seu nome.


@app.route("/transacoes")
def listar_transacoes():
    # Continua existindo: a mesma lista, em formato JSON.
    return jsonify(buscar_transacoes())
    # Vai ser útil mais tarde, para o gráfico.

@app.route("/adicionar", methods=["POST"])
def adicionar():
    # Rota que recebe o formulário. methods=["POST"] = só aceita envio de dados.
    descricao = request.form["descricao"]
    # Pega o que foi digitado no campo "descricao" do formulário.
    valor = request.form["valor"]
    # Pega o valor.
    tipo = request.form["tipo"]
    # Pega o tipo (gasto ou receita).
    categoria = request.form["categoria"]
    # Pega a categoria.
    data = request.form["data"]
    # Pega a data.

    conexao = conectar()
    # Abre a conexão com o banco.
    cursor = conexao.cursor()
    # Cria o cursor (o "mensageiro").
    cursor.execute(
        "INSERT INTO transacoes (descricao, valor, tipo, categoria, data) VALUES (%s, %s, %s, %s, %s)",
        (descricao, valor, tipo, categoria, data),
    )
    # Guarda uma nova linha. Os %s são lacunas; os valores vão separados, na tupla.
    # Isso protege contra SQL injection (alguém digitar um comando malicioso no campo).
    conexao.commit()
    # Salva de verdade. Sem o commit, o INSERT não fica guardado.
    cursor.close()
    conexao.close()
    # Fecha tudo.
    return redirect("/")
    # Volta para a página inicial, que já mostra a transação nova.

@app.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):
    # O <int:id> é uma "lacuna" no endereço: o número da linha chega aqui na variável id.
    # Exemplo: /excluir/3 -> id vale 3. O "int" garante que só aceita números.
    conexao = conectar()
    # Abre a conexão com o banco.
    cursor = conexao.cursor()
    # Cria o cursor (o "mensageiro").
    cursor.execute("DELETE FROM transacoes WHERE id = %s", (id,))
    # Apaga SÓ a linha com este id. O WHERE é o que evita apagar tudo.
    # A vírgula em (id,) é obrigatória: é assim que se cria uma tupla com um item só.
    conexao.commit()
    # Confirma a exclusão (o "carimbo").
    cursor.close()
    conexao.close()
    # Fecha tudo.
    return redirect("/")
    # Volta para a página inicial, com a tabela atualizada.

if __name__ == "__main__":
    # Só executa se o arquivo for rodado diretamente.
    app.run(debug=True)
    # Liga o servidor (modo de desenvolvimento).