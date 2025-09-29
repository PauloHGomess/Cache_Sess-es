
from flask import Flask, jsonify
import time
import redis
import json

app = Flask(__name__)
cache = redis.Redis(host='localhost', port=6379, db=0)

DATABASE = {
    "1": {"nome": "Alice Silva", "email": "alice@example.com"},
    "2": {"nome": "Bruno Costa", "email": "bruno@example.com"},
    "3": {"nome": "Carla Dias", "email": "carla@example.com"},
}

@app.route('/usuarios_cache/<user_id>')
def get_user_with_cache(user_id):
    start_time = time.time()
    cache_key = f"user:{user_id}"

    cached_data = cache.get(cache_key) # Tenta pegar do cache

    if cached_data:
        #(Achou no cache)
        user_data = json.loads(cached_data)
        response_time = time.time() - start_time
        print(f"Dados obtidos do CACHE em {response_time:.4f} segundos.")
        return jsonify(user_data)
    else:
        #(Não achou, busca no 'banco')
        print(f"Buscando no 'banco de dados' (cache miss)...")
        time.sleep(2)
        user_data = DATABASE.get(user_id)

        if user_data:
            # Armazena no cache para a próxima vez
            cache.setex(cache_key, 60, json.dumps(user_data))
            response_time = time.time() - start_time
            print(f"Dados obtidos do 'banco' e CACHEADOS em {response_time:.2f} segundos.")
            return jsonify(user_data)
        else:
            return jsonify({"erro": "Usuário não encontrado"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5001) # Usando a porta 5001