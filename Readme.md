# Projeto: Cache e Sessões com Python, Flask e Redis  

Este projeto demonstra o uso de **cache** e **sessões** em aplicações Flask, utilizando o Redis para melhorar performance e persistência.  


## 🛠️ Tecnologias  
- Python 3  
- Flask  
- Redis (via WSL2 no Windows)  


## 📋 Pré-requisitos  
- Python 3 instalado  
- Git instalado  
- Windows 10/11 com suporte a **WSL2**  

## ⚙️ Configuração do Ambiente  

1. **Clonar o repositório**  
   =
   git clone https://github.com/Netin0007/Teste_Redis_Flask.git
   cd Teste_Redis_Flask


2. **Instalar Redis no WSL2**

wsl --install
sudo apt update
sudo apt install redis-server
sudo service redis-server start
redis-cli ping   


3. **Configurar ambiente Python**

python -m venv venv
.\venv\Scripts\activate
pip install Flask redis Flask-Session

## 🚀 Executando os Exemplos
 -- Teste 1: Cache

**Sem cache**

python app_semcache.py
# http://localhost:5000/usuarios/1


**Com cache (Redis)**

python cache.py
# http://localhost:5001/usuarios_cache/1

 -- Teste 2: Sessões

**Sessão padrão (volátil)**

python app.py
# http://localhost:5000/


**Sessão persistente (Redis)**

python redis.py
# http://localhost:5001/

📂 Estrutura

app_semcache.py → Rota lenta, sem cache.

cache.py → Rota otimizada com Redis.

app.py → Sessão padrão do Flask.

redis.py → Sessão persistente com Redis.
