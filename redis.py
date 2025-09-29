
from flask import Flask, jsonify, session, redirect, url_for, request
from flask.sessions import SessionInterface, SessionMixin
from werkzeug.datastructures import CallbackDict
import time
import redis
import json
import os
from datetime import timedelta

# --- Implementação da Interface de Sessão com Redis ---
class RedisSession(CallbackDict, SessionMixin):
    def __init__(self, initial=None, sid=None, new=False):
        def on_update(self):
            self.modified = True
        super().__init__(initial, on_update)
        self.sid = sid
        self.new = new
        self.modified = False

class RedisSessionInterface(SessionInterface):
    serializer = json
    session_class = RedisSession

    def __init__(self, redis_conn=None, prefix='session:'):
        if redis_conn is None:
            redis_conn = redis.Redis()
        self.redis = redis_conn
        self.prefix = prefix

    def _generate_sid(self):
        return os.urandom(24).hex()

    def get_redis_expiration_time(self, app, session):
        if session.permanent:
            return app.permanent_session_lifetime
        return timedelta(hours=1)

    def open_session(self, app, request):

        cookie_name = app.config.get('SESSION_COOKIE_NAME', 'session')
        sid = request.cookies.get(cookie_name)
        
        if not sid:
            sid = self._generate_sid()
            return self.session_class(sid=sid, new=True)
        val = self.redis.get(self.prefix + sid)
        if val is not None:
            data = self.serializer.loads(val)
            return self.session_class(data, sid=sid)
        return self.session_class(sid=sid, new=True)

    def save_session(self, app, session, response):
        domain = self.get_cookie_domain(app)
        path = self.get_cookie_path(app)
        
        
        cookie_name = app.config.get('SESSION_COOKIE_NAME', 'session')

        if not session:
            if session.modified:
                self.redis.delete(self.prefix + session.sid)
                response.delete_cookie(cookie_name, domain=domain, path=path)
            return

        redis_exp = self.get_redis_expiration_time(app, session)
        val = self.serializer.dumps(dict(session))
        self.redis.setex(name=self.prefix + session.sid, value=val, time=redis_exp)

        cookie_exp = self.get_expiration_time(app, session)
        response.set_cookie(cookie_name, session.sid,
                            expires=cookie_exp, httponly=True,
                            domain=domain, path=path)

# --- Configuração do App Flask ---
app = Flask(__name__)
app.secret_key = os.urandom(24)
app.permanent_session_lifetime = timedelta(minutes=30)

app.config['SESSION_COOKIE_NAME'] = 'minha_sessao_redis'

# Conexões Redis
redis_session_conn = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
redis_cache_conn = redis.Redis(host='localhost', port=6379, db=1)

# Ativa nossa interface de sessão
app.session_interface = RedisSessionInterface(redis_conn=redis_session_conn)

DATABASE = {
    "1": {"username": "alice", "nome": "Alice Silva", "cidade": "Tauá"},
    "2": {"username": "bruno", "nome": "Bruno Costa", "cidade": "Arneiroz"},
}

# --- Rotas (sem alteração) ---
@app.route('/')
def index():
    if 'username' in session:
        return f'Olá, {session["username"]}! <a href="/logout">Sair</a> <br><a href="/dados_demorados/1">Ver Dados (com cache)</a>'
    return 'Você não está logado. <a href="/login">Fazer Login</a>'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        if username in [user['username'] for user in DATABASE.values()]:
            session['username'] = username
            session.permanent = True
            print(f"Usuário {username} logado. Sessão salva no Redis.")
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
    session.clear()
    print("Sessão limpa.")
    return redirect(url_for('index'))

@app.route('/dados_demorados/<item_id>')
def get_demorados_com_cache(item_id):
    start_time = time.time()
    cache_key = f"dados_cache:{item_id}"
    
    cached_data_bytes = redis_cache_conn.get(cache_key)
    if cached_data_bytes:
        data = json.loads(cached_data_bytes.decode('utf-8'))
        response_time = time.time() - start_time
        print(f"Dados do item {item_id} obtidos do CACHE em {response_time:.4f} segundos.")
        return jsonify(data)
    else:
        print(f"Buscando item {item_id} no 'banco de dados' (cache miss)...")
        time.sleep(2)
        data = DATABASE.get(item_id)
        if data:
            redis_cache_conn.setex(cache_key, 60, json.dumps(data))
            response_time = time.time() - start_time
            print(f"Dados do item {item_id} CACHEADOS em {response_time:.2f} segundos.")
            return jsonify(data)
        return jsonify({"erro": "Item não encontrado"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5001)