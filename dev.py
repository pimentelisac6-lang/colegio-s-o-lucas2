from flask import Flask, render_template, redirect, url_for, request, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app= Flask(__name__) 
app.config['SECRET_KEY']= 'devi180310@76!'
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)
from datetime import datetime

@app.route('/')
def home():
    return render_template('home.html')
@app.route('/colegio')
def colegio():
    return render_template('colegio.html')
@app.route('/ensino')
def ensino():
    return render_template('ensino.html')
@app.route('/ensino_medio')
def ensino_medio():
    return render_template('ensino_medio.html')
@app.route('/fundamental1')
def fundamental():
    return render_template('fundamental.html')
@app.route('/fundamental2')
def fundamental2():
    return render_template('fundamental2.html')
def contato():
    return render_template('contato.html')
@app.route('/saiba')
def saiba():
    return render_template('saiba.html')

def get_db_conection():
    con= sqlite3.connect('tabela.db')

    con.row_factory()
    return con



def conectar():
    con = sqlite3.connect('tabela.db')
    con.row_factory= sqlite3.Row
    return con


def init_tb():
    with conectar() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS tabela(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       nome TEXT NOT NULL,
                       email TEXT NOT NULL UNIQUE,
                       idade INTEGER NOT NULL,
                       senha TEXT NOT NULL

                    )''')
        con.commit()
@app.route('/cadastro')
def ligar_cadastro():
    return render_template('cadastro.html')
@app.route('/cadastrar', methods=['POST'])
def registro():
    nome = request.form.get('nome')
    email = request.form.get('email')
    idade = request.form.get('idade') 
    senha = request.form.get('senha')

    

    if not nome or not email or not idade or not senha:
        flash('Todos os campos são obrigatórios!')
        return redirect(url_for('ligar_cadastro'))

    senha_hash = generate_password_hash(senha)

    try:
        int_idade = int(idade)
        if int_idade <= 3:
            flash('Idade insuficiente para cadastro.')
            return redirect(url_for('ligar_cadastro'))
        
        with conectar() as con:
            con.execute('INSERT INTO tabela(nome,email,idade, senha) VALUES(?,?,?,?)', 
                        (nome, email, int_idade,senha_hash,))
            con.commit()
           
        
        flash(f'Cadastro realizado com sucesso, {nome}!')
        return redirect(url_for('ligar_cadastro'))
        
    except sqlite3.IntegrityError:
        flash('Este email já está cadastrado.')
    except Exception as e:
        flash('Erro ao processar cadastro.')
    
    return redirect(url_for('ligar_cadastro'))
@app.route('/login')
def fazer_login():
    return render_template('login.html')
@app.route('/login2', methods=['POST'])
def login():
    email_digitado = request.form.get('email')
    senha_digitada = request.form.get('senha')

    with conectar() as con:
        user = con.execute('SELECT * FROM tabela WHERE email = ?', (email_digitado,)).fetchone()
        


    if user and check_password_hash(user['senha'], senha_digitada):
        session.clear()
        session['user_id'] = user['id']
        session['user_nome'] = user['nome']
        flash(f'Bem-vindo de volta, {user["nome"]}!')
        return redirect(url_for('fazer_login'))
    else:
        flash('Email ou senha incorretos.')
        return redirect(url_for('fazer_login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


if __name__=='__main__':
    init_tb()
    app.run(debug=True)