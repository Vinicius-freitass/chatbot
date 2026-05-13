from flask import Flask, render_template, request, jsonify
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import sqlite3

app = Flask(__name__)

frases = [
    "quero saber o limite do meu cartão",
    "qual é o meu limite disponível",
    "quanto ainda tenho de limite",
    "me informe o limite do cartão",

    "quero ver minha fatura",
    "qual o valor da minha fatura",
    "minha fatura já fechou",
    "desejo consultar a fatura",

    "quero bloquear meu cartão",
    "perdi meu cartão",
    "meu cartão foi roubado",

    "quero desbloquear meu cartão",
    "como faço para desbloquear o cartão",
    "meu cartão está bloqueado",

    "quero parcelar a fatura",
    "posso dividir o valor da fatura",
    "como parcelar minha dívida",

    "qual a data de vencimento da fatura",
    "quando vence minha fatura",

    "quero cancelar meu cartão",
    "preciso cancelar o cartão",

    "quero alterar minha senha",
    "esqueci minha senha"
]

categorias = [
    'limite', 'limite', 'limite', 'limite',
    'fatura', 'fatura', 'fatura', 'fatura',
    'bloqueio', 'bloqueio', 'bloqueio',
    'desbloqueio', 'desbloqueio', 'desbloqueio',
    'parcelamento', 'parcelamento', 'parcelamento',
    'vencimento', 'vencimento',
    'cancelamento', 'cancelamento',
    'senha', 'senha'
]

respostas = {
    "limite": "Você pode consultar o limite disponível diretamente no aplicativo ou na área do cliente.",
    "fatura": "Sua fatura pode ser consultada no aplicativo, no site oficial ou pela central de atendimento.",
    "bloqueio": "Por segurança, bloqueie seu cartão imediatamente pelo aplicativo ou entre em contato com a central.",
    "desbloqueio": "O desbloqueio do cartão pode ser realizado no aplicativo após a validação dos seus dados.",
    "parcelamento": "O parcelamento da fatura pode ser solicitado pelo aplicativo ou pela central de atendimento.",
    "vencimento": "A data de vencimento da fatura pode ser consultada no aplicativo, no boleto ou na área do cliente.",
    "cancelamento": "O cancelamento do cartão pode ser realizado com segurança pelo aplicativo ou pela central.",
    "senha": "Para redefinir ou alterar sua senha, acesse o aplicativo e siga as instruções de segurança."
}

vectorizer = CountVectorizer()
X = vectorizer.fit_transform(frases)

modelo = MultinomialNB()
modelo.fit(X, categorias)

def conectar():
    return sqlite3.connect('clientes.db')

def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clientes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        cpf TEXT,
        limite_cartao REAL
    )
    ''')

    conexao.commit()

    clientes = [
        ('Rita', '11111111111', 2500),
        ('Carlos', '22222222222', 4000),
        ('Ana', '33333333333', 3200),
        ('João', '44444444444', 1800),
        ('Maria', '55555555555', 5200),
        ('Pedro', '66666666666', 7000),
        ('Fernanda', '77777777777', 2100),
        ('Lucas', '88888888888', 3500),
        ('Bianca', '99999999999', 6000),
        ('Marcos', '10101010101', 4500)
    ]

    try:
        cursor.executemany(
            'INSERT INTO clientes(nome, cpf, limite_cartao) VALUES (?, ?, ?)',
            clientes
        )
        conexao.commit()
    except:
        pass

    conexao.close()

criar_tabela()

cliente_logado = None

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/entrar', methods=['POST'])
def entrar():
    global cliente_logado

    cpf = request.form['cpf']

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute('SELECT * FROM clientes WHERE cpf = ?', (cpf,))

    cliente_logado = cursor.fetchone()

    conexao.close()

    if cliente_logado:
        return render_template('index.html', nome=cliente_logado[1])

    return 'CPF não encontrado'

@app.route('/perguntar', methods=['POST'])
def perguntar():
    pergunta = request.json['mensagem']

    transformado = vectorizer.transform([pergunta])

    categoria = modelo.predict(transformado)[0]

    resposta = respostas[categoria]

    if categoria == 'limite':
        resposta += f' Seu limite atual é R$ {cliente_logado[3]}'

    return jsonify({'resposta': resposta})

if __name__ == '__main__':
    app.run(debug=True)
