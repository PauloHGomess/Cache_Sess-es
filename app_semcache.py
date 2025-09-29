from flask import Flask, jsonify
import time

app = Flask(__name__)

DATABASE = {
    "1": {"nome": "Maria Silva", "email": "maria@example.com"},
    "2": {"nome": "Pedro Costa", "email": "pedro@example.com"},
    "3": {"nome": "Carla Dias", "email": "carla@example.com"},
}

@app.route('/usuarios/<user_id>')
def get_user_without_cache(user_id):
    start_time = time.time()
    print(f"Buscando usuário {user_id} no 'banco de dados' (sem cache)...")
    time.sleep(2) # Simula a lentidão
    user_data = DATABASE.get(user_id)

    if user_data:
        response_time = time.time() - start_time
        print(f"Requisição concluída em {response_time:.2f} segundos.")
        return jsonify(user_data)
    else:
        return jsonify({"erro": "Usuário não encontrado"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)