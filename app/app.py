import os
from flask import Flask, request, jsonify, render_template_string
import pymysql

app = Flask(__name__)

def get_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER", "app_user"),
        password=os.getenv("DB_PASS", "CHANGE_ME"),
        database=os.getenv("DB_NAME", "app_db"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )

HTML_PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>Notepad App</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, sans-serif; }
    body { margin: 0; background: #0f172a; color: #f8fafc; display: flex; height: 100vh; }
    .sidebar { width: 280px; background: #1e293b; border-left: 1px solid #334155; display: flex; flex-direction: column; }
    .sidebar-header { padding: 16px; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; align-items: center; }
    .btn { background: #3b82f6; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; }
    .btn:hover { background: #2563eb; }
    .btn-danger { background: #ef4444; }
    .btn-danger:hover { background: #dc2626; }
    .notes-list { flex: 1; overflow-y: auto; }
    .note-item { padding: 14px 16px; border-bottom: 1px solid #334155; cursor: pointer; }
    .note-item:hover, .note-item.active { background: #334155; }
    .note-item h4 { margin: 0 0 4px; font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .note-item small { color: #94a3b8; font-size: 12px; }
    .editor { flex: 1; display: flex; flex-direction: column; padding: 20px; gap: 12px; }
    .editor-top { display: flex; gap: 10px; }
    input[type="text"] { flex: 1; background: #1e293b; border: 1px solid #334155; color: #f8fafc; padding: 10px 14px; border-radius: 6px; font-size: 16px; }
    textarea { flex: 1; background: #1e293b; border: 1px solid #334155; color: #f8fafc; padding: 14px; border-radius: 6px; font-size: 15px; resize: none; line-height: 1.6; }
    .status { font-size: 12px; color: #94a3b8; }
  </style>
</head>
<body>
  <div class="sidebar">
    <div class="sidebar-header">
      <strong>📝 ملاحظاتي</strong>
      <button class="btn" onclick="newNote()">+ جديد</button>
    </div>
    <div class="notes-list" id="notesList"></div>
  </div>
  <div class="editor">
    <div class="editor-top">
      <input type="text" id="noteTitle" placeholder="عنوان الملاحظة..." />
      <button class="btn" onclick="saveNote()">حفظ</button>
      <button class="btn btn-danger" onclick="deleteNote()">حذف</button>
    </div>
    <textarea id="noteContent" placeholder="اكتب ملاحظتك هنا..."></textarea>
    <div class="status" id="status">جاهز</div>
  </div>

  <script>
    let notes = [];
    let currentId = null;

    async function loadNotes() {
      const res = await fetch('/api/notes');
      notes = await res.json();
      const list = document.getElementById('notesList');
      list.innerHTML = '';
      notes.forEach(n => {
        const div = document.createElement('div');
        div.className = 'note-item' + (n.id === currentId ? ' active' : '');
        div.onclick = () => selectNote(n);
        div.innerHTML = `<h4>${n.title || 'بدون عنوان'}</h4><small>${n.updated_at}</small>`;
        list.appendChild(div);
      });
    }

    function selectNote(n) {
      currentId = n.id;
      document.getElementById('noteTitle').value = n.title;
      document.getElementById('noteContent').value = n.content;
      document.getElementById('status').innerText = 'تم التحميل';
      loadNotes();
    }

    function newNote() {
      currentId = null;
      document.getElementById('noteTitle').value = '';
      document.getElementById('noteContent').value = '';
      document.getElementById('noteTitle').focus();
      document.getElementById('status').innerText = 'ملاحظة جديدة';
      loadNotes();
    }

    async function saveNote() {
      const title = document.getElementById('noteTitle').value.trim();
      const content = document.getElementById('noteContent').value;
      if (!title && !content.trim()) return;

      const method = currentId ? 'PUT' : 'POST';
      const url = currentId ? `/api/notes/${currentId}` : '/api/notes';
      const res = await fetch(url, {
        method,
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ title: title || 'بدون عنوان', content })
      });
      const data = await res.json();
      currentId = data.id;
      document.getElementById('status').innerText = 'تم الحفظ في قاعدة البيانات ✓';
      await loadNotes();
    }

    async function deleteNote() {
      if (!currentId) return;
      if (!confirm('متأكد من حذف الملاحظة؟')) return;
      await fetch(`/api/notes/${currentId}`, { method: 'DELETE' });
      newNote();
      document.getElementById('status').innerText = 'تم الحذف';
    }

    loadNotes();
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/api/notes", methods=["GET"])
def list_notes():
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, title, content, DATE_FORMAT(updated_at, '%Y-%m-%d %H:%i') AS updated_at FROM notes ORDER BY updated_at DESC")
        return jsonify(cur.fetchall())

@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.get_json() or {}
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO notes (title, content) VALUES (%s, %s)", (data.get("title", "بدون عنوان"), data.get("content", "")))
        return jsonify({"id": cur.lastrowid}), 201

@app.route("/api/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json() or {}
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("UPDATE notes SET title=%s, content=%s WHERE id=%s", (data.get("title", "بدون عنوان"), data.get("content", ""), note_id))
        return jsonify({"id": note_id})

@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM notes WHERE id=%s", (note_id,))
        return jsonify({"deleted": note_id})
