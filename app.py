from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify
import requests
import json
import os

app = Flask(__name__)
app.secret_key = 'ksars_role_system_2026'

USERS_FILE = 'users.json'

DEFAULT_USERS = {
    "admin": {
        "password": "12345",
        "role": "admin",
        "name": "Super Admin",
        "permissions": ["upload", "export", "add_missing", "view_files"]
    },
    "user1": {
        "password": "user123",
        "role": "user",
        "name": "Data Entry Staff",
        "permissions": ["upload", "view_files"]
    }
}

def load_users():
    if not os.path.exists(USERS_FILE):
        save_users(DEFAULT_USERS)
        return DEFAULT_USERS
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading users.json: {e}")
        return DEFAULT_USERS

def save_users(users_data):
    try:
        with open(USERS_FILE, 'w') as f:
            json.dump(users_data, f, indent=4)
    except Exception as e:
        print(f"Error saving users.json: {e}")

WHATSAPP_PHONE_NUMBER = "923147064495"
GREEN_API_INSTANCE_ID = "710722708836"
GREEN_API_TOKEN = "a6a02b0aeee74e71b3ff27af5c11fdff72034b68e71b462abf"

def send_whatsapp_message(msg_text):
    if not GREEN_API_INSTANCE_ID or not GREEN_API_TOKEN:
        print(f"[LOG WhatsApp]: {msg_text}")
        return

    url = f"https://api.green-api.com/waInstance{GREEN_API_INSTANCE_ID}/sendMessage/{GREEN_API_TOKEN}"
    payload = {"chatId": f"{WHATSAPP_PHONE_NUMBER}@c.us", "message": msg_text}
    headers = {'Content-Type': 'application/json'}
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        print(f"[WhatsApp Status]: {response.status_code}")
    except Exception as e:
        print(f"WhatsApp Error: {e}")

LOGIN_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>KSARS Login System</title>
    <style>
        @keyframes colorGlow {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .animated-color-text {
            background: linear-gradient(270deg, #4ade80, #3b82f6, #a855f7, #ec4899, #f59e0b, #4ade80);
            background-size: 400% 400%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: colorGlow 5s ease infinite;
            font-weight: 800;
        }

        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
            display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; color: white;
            background: linear-gradient(rgba(0, 0, 0, 0.45), rgba(0, 0, 0, 0.65)), 
                        url('/static/bg.jpg') no-repeat center center fixed;
            background-size: cover;
        }
        .login-box { 
            background: rgba(15, 23, 42, 0.55); 
            backdrop-filter: blur(20px); 
            -webkit-backdrop-filter: blur(20px);
            padding: 35px 30px; border-radius: 24px; 
            border: 1px solid rgba(74, 222, 128, 0.3); 
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            width: 340px; text-align: center; 
        }
        h2 { margin-bottom: 20px; font-size: 1.6rem; }
        input { 
            width: 100%; padding: 12px 16px; margin: 10px 0; 
            border: 1px solid rgba(255, 255, 255, 0.2); border-radius: 20px; 
            background: rgba(0, 0, 0, 0.4); color: white; box-sizing: border-box; outline: none; 
            font-size: 0.95rem; backdrop-filter: blur(10px);
        }
        button { 
            width: 100%; padding: 12px; 
            background: rgba(34, 197, 94, 0.35); 
            color: white; border: 1px solid rgba(74, 222, 128, 0.6); 
            border-radius: 20px; cursor: pointer; font-size: 16px; font-weight: bold; margin-top: 10px; 
        }
        .forgot-link { display: inline-block; margin-top: 15px; color: #60a5fa; text-decoration: none; font-size: 0.85rem; cursor: pointer; }
        .error { color: #fca5a5; margin-top: 15px; font-weight: bold; }
        .modal { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); display: none; justify-content: center; align-items: center; }
        .modal-box { background: rgba(15, 23, 42, 0.85); padding: 2rem; border-radius: 20px; border: 1px solid rgba(255,255,255,0.2); width: 320px; text-align: center; }
    </style>
</head>
<body>
    <div class="login-box">
        <h2 class="animated-color-text">KSARS Portal Login</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Log In</button>
        </form>
        <a onclick="openForgotModal()" class="forgot-link">❓ Forgot Password?</a>
        {% if error %}<p class="error">{{ error }}</p>{% endif %}
    </div>

    <div class="modal" id="forgotModal">
        <div class="modal-box">
            <h3 style="color:#60a5fa; margin-bottom:10px;">Forgot Password</h3>
            <input type="text" id="forgotUsername" placeholder="Enter Username">
            <button onclick="submitForgotRequest()" style="background:rgba(59, 130, 246, 0.4);">Request Reset</button>
            <button onclick="closeForgotModal()" style="background:rgba(100, 116, 139, 0.4); margin-top:5px;">Cancel</button>
        </div>
    </div>

    <script>
        function openForgotModal() { document.getElementById('forgotModal').style.display = 'flex'; }
        function closeForgotModal() { document.getElementById('forgotModal').style.display = 'none'; }
        async function submitForgotRequest() {
            const username = document.getElementById('forgotUsername').value;
            if(!username) { alert("Username likhna zaroori hai!"); return; }
            const res = await fetch('/forgot-password', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: username })
            });
            const data = await res.json();
            alert(data.message);
            closeForgotModal();
        }
    </script>
</body>
</html>
'''

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html lang="ur">
<head>
  <meta charset="UTF-8">
  <title>KSARS Universal Portal</title>
  <script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js"></script>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    @keyframes colorGlow {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    .animated-color-text {
      background: linear-gradient(270deg, #4ade80, #3b82f6, #a855f7, #ec4899, #f59e0b, #4ade80);
      background-size: 400% 400%;
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: colorGlow 5s ease infinite;
      font-weight: 800;
    }
    body { 
      color: #f3f4f6; 
      background: linear-gradient(rgba(0, 0, 0, 0.45), rgba(0, 0, 0, 0.65)), 
                  url('/static/bg.jpg') no-repeat center center fixed;
      background-size: cover;
      min-height: 100vh; 
    }
    header { 
      background: rgba(15, 23, 42, 0.5); backdrop-filter: blur(20px);
      padding: 1rem 2rem; border-bottom: 1px solid rgba(255, 255, 255, 0.15); 
      display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 100;
    }
    .logo { font-size: 1.5rem; }
    .glass-btn { 
      padding: 0.65rem 1.3rem; border-radius: 30px; color: #ffffff; 
      background: rgba(255, 255, 255, 0.12); backdrop-filter: blur(16px);
      border: 1px solid rgba(255, 255, 255, 0.28); cursor: pointer; 
      text-decoration: none; margin-left: 6px; font-weight: 600; font-size: 0.88rem;
      display: inline-flex; align-items: center; gap: 6px;
    }
    .glass-btn-green { background: rgba(34, 197, 94, 0.25); border: 1px solid rgba(74, 222, 128, 0.5); }
    .glass-btn-amber { background: rgba(245, 158, 11, 0.25); border: 1px solid rgba(251, 191, 36, 0.5); }
    .glass-btn-purple { background: rgba(168, 85, 247, 0.25); border: 1px solid rgba(192, 132, 252, 0.5); }
    .glass-btn-blue { background: rgba(59, 130, 246, 0.25); border: 1px solid rgba(96, 165, 250, 0.5); }
    .glass-btn-red { background: rgba(239, 68, 68, 0.25); border: 1px solid rgba(248, 113, 113, 0.5); }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1rem; }
    .card { 
      background: rgba(15, 23, 42, 0.45); backdrop-filter: blur(22px);
      border: 1px solid rgba(255, 255, 255, 0.15); padding: 1.8rem; border-radius: 20px; margin-bottom: 1.5rem; 
    }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.1); text-align: left; }
    th { color: #4ade80; font-weight: 600; }
    .modal { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); display: none; justify-content: center; align-items: center; z-index: 200; }
    .modal-box { background: rgba(15, 23, 42, 0.9); border: 1px solid rgba(255,255,255,0.2); padding: 2rem; border-radius: 20px; width: 380px; }
    .modal-box input { width: 100%; padding: 10px; margin: 8px 0; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.2); color: white; border-radius: 12px; }
    .checkbox-group label { display: block; font-size: 0.9rem; margin: 5px 0; color: #cbd5e1; }
  </style>
</head>
<body>

  <header>
    <div class="logo animated-color-text">KSARS Portal</div>
    <div>
      <span style="margin-right: 10px; font-weight: 500;">👤 {{ user_name }} ({{ role.upper() }})</span>
      <button onclick="openPassModal()" class="glass-btn">🔑 Change Pass</button>
      {% if role == 'admin' %}
      <button onclick="openAdminModal()" class="glass-btn glass-btn-blue">⚙️ User Management</button>
      {% endif %}
      <a href="/logout" class="glass-btn glass-btn-red">Logout</a>
    </div>
  </header>

  <div class="container">
    <div class="card">
      <h2 class="animated-color-text" style="margin-bottom:5px; font-size: 1.8rem;">Welcome, {{ user_name }}</h2>
      <p style="color:#cbd5e1; font-size:0.95rem;">System Dashboard Controls:</p>
      
      <div style="margin-top: 1.5rem; display:flex; gap:12px; flex-wrap:wrap;">
        {% if 'upload' in permissions %}
        <input type="file" id="fileUploadInput" style="display:none;" onchange="handleFileUpload(this)">
        <button class="glass-btn glass-btn-green" onclick="document.getElementById('fileUploadInput').click()">📂 Upload File</button>
        {% endif %}

        {% if 'export' in permissions %}
        <button class="glass-btn glass-btn-amber" onclick="exportReport()">📊 Export Excel Report</button>
        {% endif %}

        {% if 'add_missing' in permissions %}
        <button class="glass-btn glass-btn-purple" onclick="openMissingModal()">➕ Add Missing Item Track</button>
        {% endif %}
      </div>
    </div>

    {% if 'view_files' in permissions %}
    <div class="card">
      <h3 style="color:#4ade80; font-size:1.1rem; margin-bottom:10px;">System Documents View</h3>
      <table id="docTable">
        <thead>
          <tr>
            <th>Format</th>
            <th>Document Name</th>
            <th>Status</th>
            <th>Date</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody id="tableBody">
          <tr>
            <td><span style="color:#60a5fa; font-weight:bold;">PDF</span></td>
            <td>KSARS_Official_Book_Page.pdf</td>
            <td><span style="color:#4ade80; font-weight:bold;">Active</span></td>
            <td>2026-08-13</td>
            <td><button class="glass-btn glass-btn-amber" style="padding: 0.3rem 0.8rem; font-size:0.75rem;" onclick="openEditModal(this)">✏️ Edit</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    {% endif %}
  </div>

  <!-- Add Missing Modal -->
  <div class="modal" id="missingModal">
    <div class="modal-box">
      <h3 style="color:#a855f7; margin-bottom:10px;">➕ Add Missing Item Track</h3>
      <input type="text" id="missingFormat" placeholder="Format (e.g. PDF, DOCX)">
      <input type="text" id="missingDocName" placeholder="Document / Track Name">
      <input type="text" id="missingStatus" placeholder="Status (e.g. Missing)">
      <button class="glass-btn glass-btn-purple" onclick="submitMissingItem()" style="width:100%; justify-content:center; margin-top:10px;">Add Record</button>
      <button class="glass-btn" onclick="closeMissingModal()" style="width:100%; justify-content:center; margin-top:8px; background:rgba(255,255,255,0.08);">Cancel</button>
    </div>
  </div>

  <!-- Edit Record Modal -->
  <div class="modal" id="editModal">
    <div class="modal-box">
      <h3 style="color:#f59e0b; margin-bottom:10px;">✏️ Update Record</h3>
      <input type="text" id="editFormat" placeholder="Format">
      <input type="text" id="editDocName" placeholder="Document Name">
      <input type="text" id="editStatus" placeholder="Status (e.g. Active, Found)">
      <button class="glass-btn glass-btn-amber" onclick="saveEditedItem()" style="width:100%; justify-content:center; margin-top:10px;">Save Changes</button>
      <button class="glass-btn" onclick="closeEditModal()" style="width:100%; justify-content:center; margin-top:8px; background:rgba(255,255,255,0.08);">Cancel</button>
    </div>
  </div>

  {% if role == 'admin' %}
  <div class="modal" id="adminModal">
    <div class="modal-box">
      <h3 class="animated-color-text">User Management</h3>
      <input type="text" id="newUsername" placeholder="Username">
      <input type="password" id="newUserPass" placeholder="Password">
      <input type="text" id="newFullName" placeholder="Full Name">
      <div class="checkbox-group">
        <label><input type="checkbox" id="permUpload"> Upload Files</label>
        <label><input type="checkbox" id="permExport"> Export Excel Reports</label>
        <label><input type="checkbox" id="permMissing"> Add Missing Track</label>
        <label><input type="checkbox" id="permView" checked> View Files Table</label>
      </div>
      <button class="glass-btn glass-btn-green" onclick="createUser()" style="width:100%; justify-content:center; margin-top:5px;">Create User</button>
      <button class="glass-btn" onclick="closeAdminModal()" style="width:100%; justify-content:center; margin-top:15px; background:rgba(255,255,255,0.08);">Close</button>
    </div>
  </div>
  {% endif %}

  <div class="modal" id="passModal">
    <div class="modal-box">
      <h3>Change Password</h3>
      <input type="password" id="oldPass" placeholder="Current Password">
      <input type="password" id="newPass" placeholder="New Password">
      <button class="glass-btn glass-btn-green" onclick="submitPassChange()" style="width:100%; justify-content:center; margin-top:10px;">Update Password</button>
      <button class="glass-btn" onclick="closePassModal()" style="width:100%; justify-content:center; margin-top:8px; background:rgba(255,255,255,0.08);">Cancel</button>
    </div>
  </div>

  <script>
    let currentRowToEdit = null;

    function exportReport() {
      const table = document.getElementById('docTable');
      if(!table) return;
      const wb = XLSX.utils.table_to_book(table, {sheet: "KSARS Report"});
      XLSX.writeFile(wb, "KSARS_Document_Report.xlsx");
    }

    function openMissingModal() { document.getElementById('missingModal').style.display = 'flex'; }
    function closeMissingModal() { document.getElementById('missingModal').style.display = 'none'; }

    function submitMissingItem() {
      const fmt = document.getElementById('missingFormat').value || 'DOC';
      const name = document.getElementById('missingDocName').value;
      const status = document.getElementById('missingStatus').value || 'Missing';
      const date = new Date().toISOString().split('T')[0];

      if(!name) { alert("Kripya Document Name likhein!"); return; }

      const tbody = document.getElementById('tableBody');
      const newRow = document.createElement('tr');
      newRow.innerHTML = '<td><span style="color:#ec4899; font-weight:bold;">' + fmt.toUpperCase() + '</span></td>' +
                         '<td>' + name + '</td>' +
                         '<td><span style="color:#f59e0b; font-weight:bold;">' + status + '</span></td>' +
                         '<td>' + date + '</td>' +
                         '<td><button class="glass-btn glass-btn-amber" style="padding: 0.3rem 0.8rem; font-size:0.75rem;" onclick="openEditModal(this)">✏️ Edit</button></td>';
      tbody.appendChild(newRow);

      alert('Success: "' + name + '" table mein add ho gaya hai!');
      document.getElementById('missingFormat').value = '';
      document.getElementById('missingDocName').value = '';
      document.getElementById('missingStatus').value = '';
      closeMissingModal();
    }

    function openEditModal(btn) {
      currentRowToEdit = btn.closest('tr');
      const cells = currentRowToEdit.getElementsByTagName('td');
      
      const formatText = cells[0].innerText.trim();
      const nameText = cells[1].innerText.trim();
      const statusText = cells[2].innerText.trim();

      document.getElementById('editFormat').value = formatText;
      document.getElementById('editDocName').value = nameText;
      document.getElementById('editStatus').value = statusText;

      document.getElementById('editModal').style.display = 'flex';
    }

    function closeEditModal() {
      document.getElementById('editModal').style.display = 'none';
      currentRowToEdit = null;
    }

    function saveEditedItem() {
      if(!currentRowToEdit) return;

      const fmt = document.getElementById('editFormat').value || 'DOC';
      const name = document.getElementById('editDocName').value;
      const status = document.getElementById('editStatus').value || 'Updated';
      
      const cells = currentRowToEdit.getElementsByTagName('td');

      cells[0].innerHTML = '<span style="color:#3b82f6; font-weight:bold;">' + fmt.toUpperCase() + '</span>';
      cells[1].innerText = name;
      cells[2].innerHTML = '<span style="color:#4ade80; font-weight:bold;">' + status + '</span>';

      alert('Record successfully update ho gaya hai!');
      closeEditModal();
    }

    function handleFileUpload(input) {
      if (input.files && input.files[0]) {
        const file = input.files[0];
        const date = new Date().toISOString().split('T')[0];
        const ext = file.name.split('.').pop().toUpperCase();

        const tbody = document.getElementById('tableBody');
        const newRow = document.createElement('tr');
        newRow.innerHTML = '<td><span style="color:#3b82f6; font-weight:bold;">' + ext + '</span></td>' +
                           '<td>' + file.name + '</td>' +
                           '<td><span style="color:#4ade80; font-weight:bold;">Uploaded</span></td>' +
                           '<td>' + date + '</td>' +
                           '<td><button class="glass-btn glass-btn-amber" style="padding: 0.3rem 0.8rem; font-size:0.75rem;" onclick="openEditModal(this)">✏️ Edit</button></td>';
        tbody.appendChild(newRow);

        alert("File select aur Upload ho gayi: " + file.name);
      }
    }

    function openPassModal() { document.getElementById('passModal').style.display = 'flex'; }
    function closePassModal() { document.getElementById('passModal').style.display = 'none'; }
    function openAdminModal() { document.getElementById('adminModal').style.display = 'flex'; }
    function closeAdminModal() { document.getElementById('adminModal').style.display = 'none'; }

    async function submitPassChange() {
      const oldPass = document.getElementById('oldPass').value;
      const newPass = document.getElementById('newPass').value;
      const res = await fetch('/change-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ old_password: oldPass, new_password: newPass })
      });
      const data = await res.json();
      alert(data.message);
      if(data.status === 'success') closePassModal();
    }

    async function createUser() {
      const u = document.getElementById('newUsername').value;
      const p = document.getElementById('newUserPass').value;
      const n = document.getElementById('newFullName').value;
      const perms = [];
      if(document.getElementById('permUpload').checked) perms.push('upload');
      if(document.getElementById('permExport').checked) perms.push('export');
      if(document.getElementById('permMissing').checked) perms.push('add_missing');
      if(document.getElementById('permView').checked) perms.push('view_files');

      const res = await fetch('/admin/add-user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: u, password: p, name: n, permissions: perms })
      });
      const data = await res.json();
      alert(data.message);
      if(data.status === 'success') closeAdminModal();
    }
  </script>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    users = load_users()
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['role'] = users[username]['role']
            session['name'] = users[username]['name']
            session['permissions'] = users[username]['permissions']
            send_whatsapp_message(f"🚨 *KSARS Login Alert*\n\nUser *{username}* ({session['role'].upper()}) ne abhi portal par login kiya hai.")
            return redirect(url_for('dashboard'))
        else:
            error = "Aap ka Username ya Password galat hai!"
    return render_template_string(LOGIN_HTML, error=error)

@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    users = load_users()
    data = request.json
    username = data.get('username')
    if username in users:
        send_whatsapp_message(f"⚠️ *KSARS Password Reset Request*\n\nUser *{username}* apna password bhool gaya hai aur reset request bheji hai.")
        return jsonify({"status": "success", "message": "Password reset request Admin ko WhatsApp par bhej di gayi hai."})
    else:
        return jsonify({"status": "error", "message": "Yeh username system mein majood nahi hai!"})

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template_string(
        DASHBOARD_HTML, 
        username=session['username'], 
        role=session['role'], 
        user_name=session['name'],
        permissions=session['permissions']
    )

@app.route('/admin/add-user', methods=['POST'])
def add_user():
    if session.get('role') != 'admin':
        return jsonify({"status": "error", "message": "Access Denied!"}), 403
    users = load_users()
    data = request.json
    u = data.get('username')
    if u in users:
        return jsonify({"status": "error", "message": "Yeh username pehle se majood hai!"})
    users[u] = {
        "password": data.get('password'),
        "role": "user",
        "name": data.get('name'),
        "permissions": data.get('permissions', [])
    }
    save_users(users)
    return jsonify({"status": "success", "message": f"User '{u}' permissions ke sath create ho gaya hai!"})

@app.route('/change-password', methods=['POST'])
def change_password():
    if 'username' not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    users = load_users()
    data = request.json
    username = session['username']
    if users[username]['password'] == data.get('old_password'):
        users[username]['password'] = data.get('new_password')
        save_users(users)
        return jsonify({"status": "success", "message": "Aap ka password update ho gaya!"})
    else:
        return jsonify({"status": "error", "message": "Purana password galat hai!"})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)