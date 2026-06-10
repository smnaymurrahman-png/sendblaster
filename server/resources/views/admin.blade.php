<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SendBlaster — Admin Home</title>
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
        .toolbar { margin-bottom: 16px; }
        button.primary { background: #4f46e5; color: #fff; border: 0; padding: 9px 16px; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
        button.ghost { background: transparent; color: #94a3b8; border: 1px solid #334155; padding: 9px 16px; border-radius: 8px; font-size: 14px; cursor: pointer; }
        .formCard { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 22px; margin-bottom: 20px; max-width: 460px; }
        .frow { margin-bottom: 14px; }
        .frow label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #cbd5e1; }
        .frow input, .frow select { width: 100%; padding: 10px 12px; border: 1px solid #475569; border-radius: 8px; font-size: 14px; background: #0f172a; color: #e2e8f0; }
        .formActions { display: flex; gap: 10px; margin-top: 18px; }
        .formMsg { margin-top: 16px; font-size: 14px; }
        .pwbox { background: #052e1a; border: 1px solid #166534; border-radius: 8px; padding: 14px; color: #bbf7d0; }
        .pwbox code { display: inline-block; background: #022c22; padding: 4px 10px; border-radius: 6px; font-size: 16px; color: #fff; letter-spacing: 1px; margin-top: 6px; user-select: all; }
        .errbox { background: #450a0a; border: 1px solid #991b1b; border-radius: 8px; padding: 12px 14px; color: #fecaca; }
        .codeBtn { background: #312e81; color: #c7d2fe; border: 0; padding: 6px 11px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer; }
        .codeBtn:disabled { opacity: 0.6; cursor: default; }
        .codechip { display: inline-block; background: #022c22; border: 1px solid #166534; color: #fff; padding: 4px 11px; border-radius: 6px; font-size: 15px; letter-spacing: 2px; font-weight: 700; user-select: all; }
        .codehint { font-size: 11px; color: #64748b; margin-top: 3px; }
        .coderr { color: #fca5a5; font-size: 12px; }
        .stActive { display: inline-block; padding: 3px 9px; border-radius: 20px; font-size: 12px; font-weight: 600; background: #14532d; color: #bbf7d0; }
        .stBlocked { display: inline-block; padding: 3px 9px; border-radius: 20px; font-size: 12px; font-weight: 600; background: #7f1d1d; color: #fecaca; }
        .blockBtn { margin-left: 8px; background: transparent; color: #fca5a5; border: 1px solid #7f1d1d; padding: 4px 10px; border-radius: 6px; font-size: 12px; cursor: pointer; }
        .enableBtn { margin-left: 8px; background: transparent; color: #86efac; border: 1px solid #166534; padding: 4px 10px; border-radius: 6px; font-size: 12px; cursor: pointer; }
        .youtag { margin-left: 8px; color: #64748b; font-size: 12px; }
    </style>
</head>
<body>
    <header>
        <span class="brand">SendBlaster</span>
        <span style="display:flex; align-items:center; gap:14px;">
            <span class="who" id="who"></span>
            <button class="logout" id="logoutBtn">Log out</button>
        </span>
    </header>

    <div class="wrap">
        <h1>Your Team</h1>
        <p class="sub">Everyone with an account in SendBlaster.</p>

        <div class="toolbar">
            <button class="primary" id="addBtn">➕ Add team member</button>
        </div>

        <div class="formCard" id="addForm" style="display:none;">
            <div class="frow">
                <label for="newName">Name</label>
                <input id="newName" type="text" placeholder="Full name">
            </div>
            <div class="frow">
                <label for="newEmail">Email</label>
                <input id="newEmail" type="email" placeholder="name@example.com">
            </div>
            <div class="frow">
                <label for="newRole">Role</label>
                <select id="newRole">
                    <option value="member">Member</option>
                    <option value="manager">Manager</option>
                </select>
            </div>
            <div class="formActions">
                <button class="primary" id="createBtn">Create member</button>
                <button class="ghost" id="cancelBtn">Cancel</button>
            </div>
            <div class="formMsg" id="addMsg"></div>
        </div>

        <div class="count" id="count"></div>
        <div class="panel">
            <div class="msg" id="loading">Loading your team…</div>
            <table id="table" style="display:none;">
                <thead>
                    <tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Joined</th><th>Today's Code</th><th>Status</th></tr>
                </thead>
                <tbody id="rows"></tbody>
            </table>
        </div>
    </div>

    <script>
        const token = localStorage.getItem('sendblaster_token');
        const me = JSON.parse(localStorage.getItem('sendblaster_user') || 'null');

        // No saved login? Go back to the login screen.
        if (!token) { window.location = '/login'; }

        if (me) {
            document.getElementById('who').textContent = me.name + ' · ' + me.role;
        }

        document.getElementById('logoutBtn').addEventListener('click', function () {
            localStorage.removeItem('sendblaster_token');
            localStorage.removeItem('sendblaster_user');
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
                    localStorage.removeItem('sendblaster_token');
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

                    // Status cell: your own row shows "(you)" with no button;
                    // others get a Disable (if active) or Enable (if blocked) button.
                    let statusCell;
                    if (me && me.id === u.id) {
                        statusCell = '<span class="stActive">Active</span><span class="youtag">(you)</span>';
                    } else if (u.is_active) {
                        statusCell = '<span class="stActive">Active</span>' +
                            '<button class="blockBtn" data-id="' + u.id + '" data-name="' + u.name + '">Disable</button>';
                    } else {
                        statusCell = '<span class="stBlocked">Blocked</span>' +
                            '<button class="enableBtn" data-id="' + u.id + '">Enable</button>';
                    }

                    const tr = document.createElement('tr');
                    tr.innerHTML =
                        '<td>' + u.id + '</td>' +
                        '<td>' + u.name + '</td>' +
                        '<td>' + u.email + '</td>' +
                        '<td><span class="role ' + u.role + '">' + u.role + '</span></td>' +
                        '<td>' + joined + '</td>' +
                        '<td class="codecell"><button class="codeBtn" data-id="' + u.id + '">🔑 Generate</button></td>' +
                        '<td>' + statusCell + '</td>';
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

        // ── Generate today's access code (per row) ──────────────────────
        // One listener on the table body handles every row's button, even
        // after the table is refreshed.
        document.getElementById('rows').addEventListener('click', async function (e) {
            const btn = e.target.closest('.codeBtn');
            if (!btn) return;

            const userId = btn.getAttribute('data-id');
            const cell = btn.parentElement;
            btn.disabled = true;
            btn.textContent = '…';

            try {
                const res = await fetch('/api/access-codes', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'Authorization': 'Bearer ' + token
                    },
                    body: JSON.stringify({ user_id: parseInt(userId, 10) })
                });

                const data = await res.json();

                if (res.status === 201) {
                    cell.innerHTML =
                        '<span class="codechip">' + data.code + '</span>' +
                        '<div class="codehint">expires tonight · share with them</div>';
                } else if (res.status === 403) {
                    cell.innerHTML = '<span class="coderr">Not allowed</span>';
                    btn.disabled = false; btn.textContent = '🔑 Generate';
                } else {
                    cell.innerHTML = '<span class="coderr">Could not generate</span>';
                }
            } catch (err) {
                btn.disabled = false;
                btn.textContent = '🔑 Generate';
                cell.querySelector('.coderr') || cell.insertAdjacentHTML('beforeend',
                    '<div class="coderr">No server</div>');
            }
        });

        // ── Disable / re-enable a team member (kill switch) ─────────────
        document.getElementById('rows').addEventListener('click', async function (e) {
            const block = e.target.closest('.blockBtn');
            const enable = e.target.closest('.enableBtn');
            if (!block && !enable) return;

            const btn = block || enable;
            const userId = btn.getAttribute('data-id');
            const makeActive = !!enable; // Enable button => activate; Disable => block

            if (block) {
                const name = btn.getAttribute('data-name') || 'this person';
                if (!confirm('Disable ' + name + '? They will be logged out immediately and cannot log back in until you re-enable them.')) {
                    return;
                }
            }

            btn.disabled = true;
            btn.textContent = '…';

            try {
                const res = await fetch('/api/users/' + userId + '/status', {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'Authorization': 'Bearer ' + token
                    },
                    body: JSON.stringify({ is_active: makeActive })
                });

                if (res.ok) {
                    loadTeam(); // refresh so the badge + button flip
                } else {
                    const data = await res.json();
                    alert(data.message || 'Could not change this user.');
                    btn.disabled = false;
                    btn.textContent = makeActive ? 'Enable' : 'Disable';
                }
            } catch (err) {
                alert('Could not reach the server.');
                btn.disabled = false;
                btn.textContent = makeActive ? 'Enable' : 'Disable';
            }
        });

        // ── Add team member ─────────────────────────────────────────────
        const addBtn = document.getElementById('addBtn');
        const addForm = document.getElementById('addForm');
        const cancelBtn = document.getElementById('cancelBtn');
        const createBtn = document.getElementById('createBtn');
        const addMsg = document.getElementById('addMsg');

        addBtn.addEventListener('click', function () {
            addForm.style.display = 'block';
            addBtn.style.display = 'none';
            addMsg.innerHTML = '';
        });

        cancelBtn.addEventListener('click', function () {
            addForm.style.display = 'none';
            addBtn.style.display = 'inline-block';
            addMsg.innerHTML = '';
        });

        createBtn.addEventListener('click', async function () {
            addMsg.innerHTML = '';
            createBtn.disabled = true;
            createBtn.textContent = 'Creating…';

            try {
                const res = await fetch('/api/users', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'Authorization': 'Bearer ' + token
                    },
                    body: JSON.stringify({
                        name: document.getElementById('newName').value,
                        email: document.getElementById('newEmail').value,
                        role: document.getElementById('newRole').value
                    })
                });

                const data = await res.json();

                if (res.status === 201) {
                    // Success — show the one-time password to copy and share.
                    addMsg.innerHTML =
                        '<div class="pwbox">✅ <strong>' + data.user.name + '</strong> created as ' +
                        data.user.role + '.<br>Their one-time password (copy &amp; share now — shown only once):' +
                        '<br><code>' + data.temporary_password + '</code></div>';
                    document.getElementById('newName').value = '';
                    document.getElementById('newEmail').value = '';
                    loadTeam(); // refresh the table so the new person appears
                } else {
                    const firstError = data.errors
                        ? Object.values(data.errors)[0][0]
                        : (data.message || 'Could not create the member.');
                    addMsg.innerHTML = '<div class="errbox">⛔ ' + firstError + '</div>';
                }
            } catch (err) {
                addMsg.innerHTML = '<div class="errbox">⛔ Could not reach the server.</div>';
            } finally {
                createBtn.disabled = false;
                createBtn.textContent = 'Create member';
            }
        });
    </script>
</body>
</html>
