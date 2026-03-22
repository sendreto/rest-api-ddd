import requests
import uuid
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000/api/v1"

def simulate_traffic(worker_id):
    username = f"user_{worker_id}_{uuid.uuid4().hex[:6]}"
    password = "password123"
    
    with requests.Session() as session:
        # Register novo utilizador
        res = session.post(f"{BASE_URL}/auth/register", json={"username": username, "password": password})
        
        # Login
        res = session.post(f"{BASE_URL}/auth/login", data={"username": username, "password": password})
        if res.status_code != 200:
            print(f"Worker {worker_id}: Falha no login")
            return
            
        token = res.json()["access_token"]
        session.headers.update({"Authorization": f"Bearer {token}"})
        
        # Faz 1000 iterações de rotas (Total de 10 workers * 1000 = 10000 requests por rota)
        for i in range(1000):
            # Categorias
            cat_name = f"Categoria_{uuid.uuid4().hex[:6]}"
            res_cat = session.post(f"{BASE_URL}/categories/", json={"name": cat_name})
            cat_id = None
            if res_cat.status_code == 200:
                cat_id = res_cat.json().get("id")
            
            session.get(f"{BASE_URL}/categories/")
            
            if cat_id:
                session.get(f"{BASE_URL}/categories/{cat_id}")
                session.put(f"{BASE_URL}/categories/{cat_id}", json={"name": cat_name + "_upd"})
                
            # Filmes
            movie_title = f"Filme_{uuid.uuid4().hex[:6]}"
            res_movie = session.post(f"{BASE_URL}/movies/", json={
                "title": movie_title,
                "description": "Uma excelente obra cinematográfica",
                "release_year": 2024,
                "category_ids": [cat_id] if cat_id else []
            })
            movie_id = None
            if res_movie.status_code == 200:
                movie_id = res_movie.json().get("id")
                
            session.get(f"{BASE_URL}/movies/")
            
            if movie_id:
                session.get(f"{BASE_URL}/movies/{movie_id}")
                session.post(f"{BASE_URL}/movies/watchlist/{movie_id}")
                session.delete(f"{BASE_URL}/movies/{movie_id}")
            
            if cat_id:
                session.delete(f"{BASE_URL}/categories/{cat_id}")
                
        # Remove a conta
        session.delete(f"{BASE_URL}/auth/me")
    
    print(f"Worker {worker_id} finalizou suas 1000 iterações.")

def main():
    start_time = datetime.now().strftime("%d/%m/%Y - %H:%M")
    print(f"Timestamp inicial: {start_time}")
    print("Iniciando a geração de tráfego para o Grafana...")
    print("Isso fará 10.000 requisições para cada tipo de rota divididas em 10 workers (threads).")
    
    try:
        # Testa se a API está no ar
        requests.get(BASE_URL.replace("/api/v1", "/docs"))
    except requests.exceptions.ConnectionError:
        print(f"ERRO: A API em {BASE_URL} não está acessível. Verifique se o docker-compose up foi iniciado.")
        return

    with ThreadPoolExecutor(max_workers=10) as executor:
        for i in range(1, 11):
            executor.submit(simulate_traffic, i)
            
    print("Geração de tráfego concluída com sucesso! Verifique os dashboards no Grafana.")
    end_time = datetime.now().strftime("%d/%m/%Y - %H:%M")
    print(f"Timestamp final: {end_time}")

if __name__ == "__main__":
    main()
