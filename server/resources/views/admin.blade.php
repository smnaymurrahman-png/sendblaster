<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>TECMS — Admin Home</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            margin: 0;
            min-height: 100vh;
        }
        header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 18px 28px;
            background: #1e293b;
            border-bottom: 1px solid #334155;
        }
        .brand { font-weight: 700; color: #818cf8; letter-spacing: 1px; }
        .who { font-size: 13px; color: #94a3b8; }
        .logout {
            background: #334155; color: #e2e8f0; border: 0;
            padding: 8px 14px; border-radius: 7px; font-size: 13px; cursor: pointer;
        }
        .wrap { max-width: 880px; margin: 32px auto; padding: 0 20px; }
        h1 { font-size: 22px; margin: 0 0 4px; }
        .sub { color: #94a3b8; font-size: 14px; margin: 0 0 22px; }
        .panel { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 6px; overflow: hidden; }
        table { width: 100%; border-collapse: collapse; }
        th, td { text-align: left; padding: 13px 16px; font-size: 14px; }
        th { color: #94a3b8; font-weight: 600; border-bottom: 1px solid #334155; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
        tr + tr td { border-top: 1px solid #273449; }
        .role { display: inline-block; padding: 3px 9px; border-radius: 20px; font-size: 12px; font-weight: 600; }
        .role.admin   { background: #4c1d95; color: #ddd6fe; }
        .role.manager { background: #1e3a8a; color: #bfdbfe; }
        .role.member  { background: #334155; color: #cbd5e1; }
        .msg { padding: 20px; color: #94a3b8; font-size: 14px; }
        .count { color: #94a3b8; font-size: 13px; margin-bottom: 10px; }
    </style>
</head>
<body>
    <header>
        <span class="brand">TECMS</span>
        <span style="display:flex; align-items:center; gap:14px;">
            <span class="who" id="who"></span>
            <button class="logout" id="logoutBtn">Log out</button>
        </span>
    </header>

    <div class="wrap">
        <h1>Your Team</h1>
        <p class="sub">Everyone with an account in TECMS.</p>
        <div class="count" id="count"></div>
        <div class="panel">
            <div class="msg" id="loading">Loading your team…</div>
            <table id="table" style="display:none;">
                <thead>
                    <tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Joined</th></tr>
                </thead>
                <tbody id="rows"></tbody>
            </table>
        </div>
    </div>

    <script>
        const token = localStorage.getItem('tecms_token');
        const me = JSON.parse(localStorage.getItem('tecms_user') || 'null');

        // No saved login? Go back to the login screen.
        if (!token) { window.location = '/login'; }

        if (me) {
            document.getElementById('who').textContent = me.name + ' · ' + me.role;
        }

        document.getElementById('logoutBtn').addEventListener('click', function () {
            localStorage.removeItem('tecms_token');
            localStorage.removeItem('tecms_user');
            window.location = '/login';
        });

        async function loadTeam() {
            const loading = document.getElementById('loading');
            try {
                const res = await fetch('/api/users', {
                    headers: { 'Accept': 'application/json', 'Authorization': 'Bearer ' + token }
                });

                if (res.status === 401) {
                    // Pass expired or invalid — send back to login.
                    localStorage.removeItem('tecms_token');
                    window.location = '/login';
                    return;
                }
                if (res.status === 403) {
                    loading.textContent = 'Your account is not allowed to view the team (admins only).';
                    return;
                }

                const data = await res.json();
                const rows = document.getElementById('rows');
                rows.innerHTML = '';

                data.users.forEach(function (u) {
                    const joined = u.created_at ? String(u.created_at).slice(0, 10) : '—';
                    const tr = document.createElement('tr');
                    tr.innerHTML =
                        '<td>' + u.id + '</td>' +
                        '<td>' + u.name + '</td>' +
                        '<td>' + u.email + '</td>' +
                        '<td><span class="role ' + u.role + '">' + u.role + '</span></td>' +
                        '<td>' + joined + '</td>';
                    rows.appendChild(tr);
                });

                document.getElementById('count').textContent =
                    data.count + (data.count === 1 ? ' person' : ' people') + ' on your team';
                loading.style.display = 'none';
                document.getElementById('table').style.display = 'table';
            } catch (err) {
                loading.textContent = 'Could not load your team. Is the server running?';
            }
        }

        loadTeam();
    </script>
</body>
</html>
