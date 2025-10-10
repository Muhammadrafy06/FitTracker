# FitTrack (Demo didattica)

Single Page Application (HTML/CSS/JS) + Flask:
- **Web server** (ritorna l'HTML della SPA): `fittrack_web/web_server.py`
- **Server API dati** (CRUD + sessioni e login/logout): `fittrack_data_api/app.py`
- **Server API ML** (addestramento + previsioni): `fittrack_ml_api/app.py`
- **Database**: MySQL (via SQLAlchemy + PyMySQL) con modelli in `fittrack_common/models.py`

## Avvio (sviluppo)

1. Crea e attiva un virtualenv, poi installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```

2. Copia `.env.example` in `.env` e compila i parametri di connessione MySQL. Assicurati che il DB esista; puoi usare `sql/bootstrap.sql` come base.

3. Avvia i tre processi (in tre terminal diversi):
   ```bash
   # Web (serve la SPA) – porta 5000
   python fittrack_web/web_server.py

   # API dati – porta 5001 (gestisce sessioni/login)
   python fittrack_data_api/app.py

   # API ML – porta 5002
   python fittrack_ml_api/app.py
   ```

4. Apri il browser su `http://localhost:5000`.

> Nota: la SPA fa richieste a `http://localhost:5001` (API dati, con `credentials: include` per le sessioni) 
> e a `http://localhost:5002` (API ML). Assicurati che le porte nel file `.env` corrispondano.

## Struttura DB (principale)
- `users(id, email, password_hash, first_name, last_name, role, created_at)`
- `workout_sessions(id, user_id, date, duration_min, avg_heart_rate, calories_burned, vo2max_estimate, notes)`
- `performances(id, workout_id, metric, value, unit, created_at)`
- `fitness_labels(user_id, label)` (opzionale, per addestramento)

## Sicurezza & Sessioni
- Le sessioni sono gestite dal **server API dati** con cookie di sessione Flask (stesso `SECRET_KEY`).
- CORS è configurato per permettere alla SPA (porta 5000) di inviare cookie (`supports_credentials=True`).

## ML
- Endpoint `/train` su API ML addestra un modello `RandomForest` sui dati aggregati dal DB (se presenti etichette in `fitness_labels`).
- Endpoint `/predict` accetta feature (`avg_duration`, `avg_hr`, `avg_cals`, `avg_vo2`) e restituisce la classe (`scarso|medio|buono|eccellente`).
- Se il modello non esiste, applica regole semplici basate su VO₂max.

## Avvertenze
- Questo è un progetto dimostrativo. Proteggi endpoint e ruoli per ambiente reale (rate limit, HTTPS, CSRF, validazioni più robuste, ruoli admin).
