const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

// Tabs
$$('.tab-btn').forEach(btn => btn.addEventListener('click', () => {
  $$('.tab').forEach(t => t.classList.remove('active'));
  $('#tab-' + btn.dataset.tab).classList.add('active');
}));

// API helpers
async function api(path, opts = {}, which = 'DATA_API') {
  const base = CONFIG[which];
  const res = await fetch(base + path, { 
    credentials: 'include', 
    headers: { 'Content-Type': 'application/json' },
    ...opts 
  });
  if (!res.ok) throw new Error((await res.json()).error || res.statusText);
  return res.json();
}

function toast(msg) { alert(msg); }

// Auth
async function refreshSession() {
  try {
    const s = await api('/auth/session', { method: 'GET' });
    $('#session-status').textContent = s.logged_in ? `Stato sessione: attiva (user_id=${s.user_id})` : 'Stato sessione: non autenticato';
  } catch(e) { $('#session-status').textContent = 'Stato sessione: errore'; }
}

$('#login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  try {
    await api('/auth/login', { method: 'POST', body: JSON.stringify(data) });
    toast('Login effettuato!');
    await refreshSession();
    await loadAll();
  } catch (err) { toast('Errore login: ' + err.message); }
});

$('#register-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  try {
    await api('/auth/register', { method: 'POST', body: JSON.stringify(data) });
    toast('Registrazione effettuata. Ora esegui il login.');
  } catch (err) { toast('Errore registrazione: ' + err.message); }
});

$('#logout-btn').addEventListener('click', async () => {
  try {
    await api('/auth/logout', { method: 'POST' });
    toast('Logout effettuato');
    await refreshSession();
  } catch (err) { toast('Errore logout: ' + err.message); }
});

// Users
async function loadUsers() {
  try {
    const users = await api('/users');
    const tbody = $('#users-table tbody');
    tbody.innerHTML = '';
    users.forEach(u => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${u.id}</td><td>${u.email}</td><td>${u.first_name||''}</td><td>${u.last_name||''}</td>
        <td><button data-id="${u.id}" class="del-user">Elimina</button></td>`;
      tbody.appendChild(tr);
    });
    $$('.del-user').forEach(b => b.addEventListener('click', async () => {
      if (!confirm('Eliminare utente?')) return;
      try { await api('/users/' + b.dataset.id, { method: 'DELETE' }); loadUsers(); } catch(e){ toast(e.message); }
    }));
  } catch(e) { /* not logged */ }
}

$('#user-create').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const payload = { email: form.get('email'), first_name: form.get('first_name'), last_name: form.get('last_name') };
  try { await api('/users', { method: 'POST', body: JSON.stringify(payload) }); await loadUsers(); e.target.reset(); }
  catch (err) { toast('Errore: ' + err.message); }
});

// Workouts
async function loadWorkouts() {
  try {
    const w = await api('/workouts');
    const tbody = $('#workouts-table tbody');
    tbody.innerHTML = '';
    w.forEach(x => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${x.id}</td><td>${x.user_id}</td><td>${new Date(x.date).toLocaleString()}</td>
        <td>${x.duration_min}</td><td>${x.avg_heart_rate}</td><td>${x.calories_burned}</td><td>${x.vo2max_estimate}</td>`;
      tbody.appendChild(tr);
    });
  } catch(e) {}
}

$('#workout-create').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  data.user_id = +data.user_id;
  ['duration_min','avg_heart_rate','calories_burned','vo2max_estimate'].forEach(k => data[k] = +data[k] || 0);
  try { await api('/workouts', { method: 'POST', body: JSON.stringify(data) }); await loadWorkouts(); e.target.reset(); }
  catch (err) { toast('Errore: ' + err.message); }
});

// Performances
async function loadPerformances() {
  try {
    const p = await api('/performances');
    const tbody = $('#performances-table tbody');
    tbody.innerHTML = '';
    p.forEach(x => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${x.id}</td><td>${x.workout_id}</td><td>${x.metric}</td><td>${x.value}</td><td>${x.unit}</td>`;
      tbody.appendChild(tr);
    });
  } catch(e) {}
}

$('#performance-create').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  data.workout_id = +data.workout_id; data.value = +data.value;
  try { await api('/performances', { method: 'POST', body: JSON.stringify(data) }); await loadPerformances(); e.target.reset(); }
  catch (err) { toast('Errore: ' + err.message); }
});

// Predict
$('#predict-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  ['avg_duration','avg_hr','avg_cals','avg_vo2'].forEach(k => data[k] = +data[k]);
  try {
    const res = await api('/predict', { method: 'POST', body: JSON.stringify(data) }, 'ML_API');
    $('#predict-result').textContent = JSON.stringify(res, null, 2);
  } catch (err) { toast('Errore: ' + err.message); }
});

$('#train-btn').addEventListener('click', async () => {
  try {
    const res = await api('/train', { method: 'POST' }, 'ML_API');
    toast('Modello addestrato con successo');
    console.log(res);
  } catch (err) { toast('Errore addestramento: ' + err.message); }
});

async function loadAll() {
  await Promise.all([loadUsers(), loadWorkouts(), loadPerformances()]);
}

refreshSession();
loadAll();
