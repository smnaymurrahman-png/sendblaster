<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SendBlaster — Admin Login</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
            background: #0f172a;
            color: #1e293b;
            margin: 0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .card {
            background: #ffffff;
            width: 100%;
            max-width: 380px;
            padding: 32px;
            border-radius: 14px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.35);
        }
        h1 { font-size: 22px; margin: 0 0 4px; }
        .sub { color: #64748b; font-size: 14px; margin: 0 0 24px; }
        label { display: block; font-size: 13px; font-weight: 600; margin: 14px 0 6px; }
        input {
            width: 100%;
            padding: 11px 12px;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            font-size: 15px;
        }
        input:focus { outline: 2px solid #6366f1; border-color: #6366f1; }
        button {
            width: 100%;
            margin-top: 22px;
            padding: 12px;
            background: #4f46e5;
            color: #fff;
            border: 0;
            border-radius: 8px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
        }
        button:disabled { opacity: 0.6; cursor: default; }
        .result { margin-top: 18px; padding: 12px 14px; border-radius: 8px; font-size: 14px; display: none; }
        .result.ok  { display: block; background: #dcfce7; color: #166534; }
        .result.err { display: block; background: #fee2e2; color: #991b1b; }
        .brand { text-align: center; font-weight: 700; color: #4f46e5; letter-spacing: 1px; margin-bottom: 18px; }
    </style>
</head>
<body>
    <div class="card">
        <div class="brand">SendBlaster</div>
        <h1>Admin Login</h1>
        <p class="sub">Sign in with your email, password, and today's access code.</p>

        <form id="loginForm">
            <label for="email">Email</label>
            <input id="email" type="email" autocomplete="username" placeholder="you@example.com" required>

            <label for="password">Password</label>
            <input id="password" type="password" autocomplete="current-password" placeholder="Your password" required>

            <label for="code">Today's Access Code</label>
            <input id="code" type="text" inputmode="numeric" placeholder="6-digit code" required>

            <button type="submit" id="submitBtn">Log In</button>
        </form>

        <div class="result" id="result"></div>
    </div>

    <script>
        const form = document.getElementById('loginForm');
        const result = document.getElementById('result');
        const btn = document.getElementById('submitBtn');

        form.addEventListener('submit', async function (e) {
            e.preventDefault();
            result.className = 'result';
            result.textContent = '';
            btn.disabled = true;
            btn.textContent = 'Checking...';

            try {
                const response = await fetch('/api/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
                    body: JSON.stringify({
                        email: document.getElementById('email').value,
                        password: document.getElementById('password').value,
                        code: document.getElementById('code').value
                    })
                });

                const data = await response.json();

                if (response.ok) {
                    // Remember the login "pass" and who we are, then go to Admin Home.
                    localStorage.setItem('sendblaster_token', data.token);
                    localStorage.setItem('sendblaster_user', JSON.stringify(data.user));
                    result.className = 'result ok';
                    result.textContent = '✅ ' + (data.message || 'Login successful.') +
                        ' Taking you in...';
                    window.location = '/admin';
                } else {
                    const firstError = data.errors
                        ? Object.values(data.errors)[0][0]
                        : (data.message || 'Login failed.');
                    result.className = 'result err';
                    result.textContent = '⛔ ' + firstError;
                }
            } catch (err) {
                result.className = 'result err';
                result.textContent = '⛔ Could not reach the server. Is it running?';
            } finally {
                btn.disabled = false;
                btn.textContent = 'Log In';
            }
        });
    </script>
</body>
</html>
