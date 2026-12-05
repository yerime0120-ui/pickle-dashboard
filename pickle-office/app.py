import json
import os
import sqlite3
import time
import urllib.request
from flask import Flask, jsonify, request, send_file

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("DATA_DIR") or BASE_DIR
DB_PATH = os.path.join(DATA_DIR, "office.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    return conn


def now_str():
    return time.strftime("%m-%d %H:%M", time.localtime())


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS board_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            decision TEXT NOT NULL,
            status TEXT NOT NULL,
            correction TEXT NOT NULL,
            firebase_url TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bots (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            color TEXT NOT NULL,
            zone TEXT NOT NULL,
            status TEXT NOT NULL,
            last_task TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS rooms (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            zone TEXT NOT NULL,
            description TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_type TEXT NOT NULL,
            sender TEXT NOT NULL,
            role_badge TEXT NOT NULL,
            color TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS invites_stamps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            friend_name TEXT NOT NULL,
            invite_code TEXT NOT NULL,
            stamps INTEGER NOT NULL DEFAULT 0,
            max_stamps INTEGER NOT NULL DEFAULT 5,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );
        """
    )

    cur.execute("SELECT COUNT(*) FROM board_state")
    if cur.fetchone()[0] == 0:
        cur.execute(
            """
            INSERT INTO board_state (id, decision, status, correction, firebase_url, updated_at)
            VALUES (1, ?, ?, ?, '', ?)
            """,
            (
                "워크스페이스 가동 · 4초 폴링 활성",
                "총괄 1명 + 봇 4명 대기 중",
                "외부 발송·결제·배포는 사전 승인 후 진행",
                "초기 세팅",
            ),
        )

    cur.execute("SELECT COUNT(*) FROM bots")
    if cur.fetchone()[0] == 0:
        seed_bots = [
            ("guhaejwo", "총괄", "일정·판단", "#e11d48", "회의실", "근무 중", "전체 일정과 3줄 보드 관리"),
            ("research", "리서치봇", "조사·검증", "#2563eb", "자료실", "대기", "자료 조사와 사실 확인"),
            ("sweepstakes", "운영봇", "예약 작업", "#16a34a", "운영석", "대기", "정기 실행과 결과 정리"),
            ("builder", "제작봇", "웹·영상 제작", "#9333ea", "제작실", "대기", "웹툴과 영상 산출물 제작"),
            ("mailbot", "메일봇", "외부 연락", "#d97706", "통신실", "대기", "외부 문의·회신 초안"),
        ]
        cur.executemany(
            "INSERT INTO bots (id, name, role, color, zone, status, last_task) VALUES (?, ?, ?, ?, ?, ?, ?)",
            seed_bots,
        )

    cur.execute("SELECT COUNT(*) FROM rooms")
    if cur.fetchone()[0] == 0:
        seed_rooms = [
            ("meeting", "중앙 회의실", "회의실", "안건 프리셋과 4초 실시간 폴링이 도는 메인 방"),
            ("debate", "아이디어 토론방", "토론방", "계획과 아이디어를 찬반으로 정리하는 방"),
            ("research", "시세·자료실", "자료실", "조사 자료·시세·검증 리포트 보관"),
            ("comms", "외부 통신실", "통신실", "메일 봇 호출과 게스트 도장판 관리"),
            ("ops", "운영석", "운영석", "예약 작업과 결과 정리를 맡는 자리"),
            ("build", "제작실", "제작실", "웹툴과 영상 산출물을 만드는 자리"),
        ]
        cur.executemany(
            "INSERT INTO rooms (id, name, zone, description) VALUES (?, ?, ?, ?)",
            seed_rooms,
        )

    cur.execute("SELECT COUNT(*) FROM messages")
    if cur.fetchone()[0] == 0:
        seed_msgs = [
            ("meeting", "총괄", "일정·판단", "#e11d48", "워크스페이스가 열렸습니다. 상단 3줄 보드와 안건 프리셋으로 회의를 시작해 보세요.", "시작"),
            ("meeting", "운영봇", "예약 작업", "#16a34a", "예약 작업 2건이 대기 중입니다. 실행 전 승인 규칙을 확인합니다.", "대기"),
            ("debate", "리서치봇", "조사·검증", "#2563eb", "안건: 이번 달 신규 프로젝트의 우선순위를 어떻게 정할까요?", "토론"),
            ("debate", "제작봇", "웹·영상 제작", "#9333ea", "산출물 초안은 준비되어 있습니다. 검토 의견만 정해지면 다음 단계로 넘어갈 수 있습니다.", "의견"),
        ]
        cur.executemany(
            "INSERT INTO messages (room_type, sender, role_badge, color, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            seed_msgs,
        )

    cur.execute("SELECT COUNT(*) FROM invites_stamps")
    if cur.fetchone()[0] == 0:
        cur.execute(
            """
            INSERT INTO invites_stamps (friend_name, invite_code, stamps, max_stamps, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("게스트 패스 #1", "OFFICE-01", 2, 5, "사무실 출석 도장판 샘플", "초기"),
        )

    conn.commit()
    conn.close()


def fetch_snapshot():
    init_db()
    conn = get_conn()
    board = dict(conn.execute("SELECT * FROM board_state WHERE id = 1").fetchone())
    bots = [dict(r) for r in conn.execute("SELECT * FROM bots ORDER BY rowid").fetchall()]
    rooms = [dict(r) for r in conn.execute("SELECT * FROM rooms ORDER BY rowid").fetchall()]
    meeting_msgs = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM messages WHERE room_type = 'meeting' ORDER BY id DESC LIMIT 40"
        ).fetchall()
    ][::-1]
    debate_msgs = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM messages WHERE room_type = 'debate' ORDER BY id DESC LIMIT 40"
        ).fetchall()
    ][::-1]
    invites = [
        dict(r) for r in conn.execute("SELECT * FROM invites_stamps ORDER BY id DESC").fetchall()
    ]
    conn.close()
    return {
        "board": board,
        "bots": bots,
        "rooms": rooms,
        "meeting_messages": meeting_msgs,
        "debate_messages": debate_msgs,
        "invites": invites,
    }


def sync_firebase_if_configured(firebase_url, payload):
    url = (firebase_url or "").strip().rstrip("/")
    if not url or not url.startswith("https://"):
        return None
    try:
        target = f"{url}/pickle_office.json"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            target,
            data=data,
            headers={"Content-Type": "application/json"},
            method="PATCH",
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status
    except Exception as exc:
        return f"sync_error: {exc}"


@app.get("/")
def index():
    return send_file(os.path.join(BASE_DIR, "index.html"))


@app.get("/api/load")
def load():
    return jsonify(fetch_snapshot())


@app.get("/api/state")
def state():
    return jsonify(fetch_snapshot())


@app.post("/api/board")
def update_board():
    init_db()
    body = request.get_json(silent=True) or {}
    conn = get_conn()
    cur_row = dict(conn.execute("SELECT * FROM board_state WHERE id = 1").fetchone())
    decision = str(body.get("decision", cur_row["decision"]))[:200]
    status = str(body.get("status", cur_row["status"]))[:200]
    correction = str(body.get("correction", cur_row["correction"]))[:200]
    firebase_url = str(body.get("firebase_url", cur_row["firebase_url"]))[:300]
    ts = now_str()
    conn.execute(
        """
        UPDATE board_state
        SET decision = ?, status = ?, correction = ?, firebase_url = ?, updated_at = ?
        WHERE id = 1
        """,
        (decision, status, correction, firebase_url, ts),
    )
    conn.commit()
    conn.close()

    sync_result = sync_firebase_if_configured(
        firebase_url,
        {"board": {"decision": decision, "status": status, "correction": correction, "updated_at": ts}},
    )
    snap = fetch_snapshot()
    snap["firebase_sync"] = sync_result
    return jsonify(snap)


@app.post("/api/messages")
def post_message():
    init_db()
    body = request.get_json(silent=True) or {}
    room_type = body.get("room_type", "meeting")
    if room_type not in ("meeting", "debate"):
        room_type = "meeting"
    content = str(body.get("content", "")).strip()[:600]
    if not content:
        return jsonify({"error": "empty_content"}), 400
    sender = str(body.get("sender", "운영자"))[:40]
    role_badge = str(body.get("role_badge", "운영자"))[:30]
    color = str(body.get("color", "#0f172a"))[:20]
    ts = now_str()

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO messages (room_type, sender, role_badge, color, content, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (room_type, sender, role_badge, color, content, ts),
    )
    fb_row = conn.execute("SELECT firebase_url FROM board_state WHERE id = 1").fetchone()
    fb_url = fb_row["firebase_url"] if fb_row else ""
    conn.commit()
    conn.close()

    sync_firebase_if_configured(
        fb_url,
        {"last_message": {"room_type": room_type, "sender": sender, "content": content, "created_at": ts}},
    )
    return jsonify(fetch_snapshot())


@app.post("/api/bots/call")
def call_bot():
    init_db()
    body = request.get_json(silent=True) or {}
    bot_id = str(body.get("bot_id", "")).strip()
    task = str(body.get("task", "")).strip()[:200] or "요청 대기 확인"
    conn = get_conn()
    bot = conn.execute("SELECT * FROM bots WHERE id = ?", (bot_id,)).fetchone()
    if not bot:
        conn.close()
        return jsonify({"error": "bot_not_found"}), 404
    ts = now_str()
    conn.execute(
        "UPDATE bots SET status = ?, last_task = ? WHERE id = ?",
        ("호출됨", f"{task} ({ts})", bot_id),
    )
    conn.execute(
        """
        INSERT INTO messages (room_type, sender, role_badge, color, content, created_at)
        VALUES ('meeting', ?, ?, ?, ?, ?)
        """,
        (bot["name"], bot["role"], bot["color"], f"[호출 접수] {task}", ts),
    )
    conn.commit()
    conn.close()
    return jsonify(fetch_snapshot())


@app.post("/api/invites")
def create_invite():
    init_db()
    body = request.get_json(silent=True) or {}
    friend_name = str(body.get("friend_name", "")).strip()[:40]
    if not friend_name:
        return jsonify({"error": "empty_name"}), 400
    note = str(body.get("note", "")).strip()[:120]
    max_stamps = int(body.get("max_stamps", 5) or 5)
    max_stamps = max(1, min(max_stamps, 20))
    code = f"PK-{int(time.time()) % 10000:04d}"
    ts = now_str()

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO invites_stamps (friend_name, invite_code, stamps, max_stamps, note, created_at)
        VALUES (?, ?, 0, ?, ?, ?)
        """,
        (friend_name, code, max_stamps, note, ts),
    )
    conn.commit()
    conn.close()
    return jsonify(fetch_snapshot())


@app.post("/api/invites/<int:invite_id>/stamp")
def stamp_invite(invite_id):
    init_db()
    body = request.get_json(silent=True) or {}
    delta = int(body.get("delta", 1))
    conn = get_conn()
    row = conn.execute("SELECT * FROM invites_stamps WHERE id = ?", (invite_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not_found"}), 404
    new_val = max(0, min(row["max_stamps"], row["stamps"] + delta))
    conn.execute("UPDATE invites_stamps SET stamps = ? WHERE id = ?", (new_val, invite_id))
    conn.commit()
    conn.close()
    return jsonify(fetch_snapshot())


@app.delete("/api/invites/<int:invite_id>")
def delete_invite(invite_id):
    init_db()
    conn = get_conn()
    conn.execute("DELETE FROM invites_stamps WHERE id = ?", (invite_id,))
    conn.commit()
    conn.close()
    return jsonify(fetch_snapshot())
