from flask import Flask, jsonify, session, redirect, url_for, request
import time
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

DATABASE = {
    "1": {"username": "alice", "nome": "Alice Silva"},
    "2": {"username": "bruno", "nome": "Bruno Costa"},
}

@app.route('/')
def index():
    if 'username' in session:
        return f'Olá, {session["username"]}! <a href="/logout">Sair</a>'
    return 'Você não está logado. <a href="/login">Fazer Login</a>'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        if username in [user['username'] for user in DATABASE.values()]:
            session['username'] = username
            return redirect(url_for('index'))
        return 'Usuário inválido.'
    return '''
        <form method="post">
            <p>Usuário: <input type=text name=username value="alice"></p>
            <p><input type=submit value=Login></p>
        </form>
    '''

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)