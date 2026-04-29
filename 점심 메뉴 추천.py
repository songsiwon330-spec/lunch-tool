"""
나만의 컴퓨터 활용 도구 (올인원)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
탭 1: 🍱 점심 메뉴 추천 AI Agent
탭 2: 📂 확장자 일괄 변경
탭 3: 💻 설치 프로그램 목록 출력
탭 4: ⚙️  실행 중인 프로세스 목록
탭 5: 🔒 Office 파일 비밀번호 부여
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
import json
import subprocess
import platform
import urllib.request
import urllib.error
import urllib.parse

# ── 의존성 자동 설치 ──────────────────────────────
def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "-q"])

try:
    import psutil
except ImportError:
    install("psutil"); import psutil

try:
    import requests
except ImportError:
    install("requests"); import requests

try:
    import msoffcrypto
except ImportError:
    install("msoffcrypto-tool"); import msoffcrypto

# ══════════════════════════════════════════════════
#  메인 앱
# ══════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🛠 나만의 컴퓨터 활용 도구")
        self.geometry("860x640")
        self.resizable(True, True)
        self.configure(bg="#1a1a2e")
        self._style()
        self._build()

    # ── 스타일 ────────────────────────────────────
    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        BG   = "#1a1a2e"
        CARD = "#16213e"
        ACC  = "#e94560"
        FG   = "#eaeaea"
        s.configure("TNotebook",          background=BG,   borderwidth=0)
        s.configure("TNotebook.Tab",      background=CARD, foreground=FG,
                    padding=[14,8], font=("맑은 고딕",10,"bold"))
        s.map("TNotebook.Tab",
              background=[("selected", ACC)],
              foreground=[("selected", "white")])
        s.configure("TFrame",     background=BG)
        s.configure("TLabel",     background=BG,   foreground=FG, font=("맑은 고딕",10))
        s.configure("TButton",    background=ACC,  foreground="white",
                    font=("맑은 고딕",10,"bold"), borderwidth=0, padding=8)
        s.map("TButton",
              background=[("active","#c73652"),("disabled","#555")])
        s.configure("TEntry",     fieldbackground="#0f3460", foreground=FG,
                    insertcolor=FG, font=("맑은 고딕",10), borderwidth=0)
        s.configure("TCombobox",  fieldbackground="#0f3460", foreground=FG,
                    font=("맑은 고딕",10))
        s.configure("Treeview",   background="#0f3460", fieldbackground="#0f3460",
                    foreground=FG, rowheight=24, font=("맑은 고딕",9))
        s.configure("Treeview.Heading", background=CARD, foreground=ACC,
                    font=("맑은 고딕",10,"bold"))

    # ── 탭 빌드 ──────────────────────────────────
    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)
        tabs = [
            ("🍱 점심 추천 AI", LunchTab),
            ("📂 확장자 변경",  ExtTab),
            ("💻 설치 프로그램", InstalledTab),
            ("⚙️  프로세스 목록", ProcessTab),
            ("🔒 Office 비밀번호", PasswordTab),
        ]
        for label, cls in tabs:
            frame = cls(nb)
            nb.add(frame, text=label)


# ══════════════════════════════════════════════════
#  공통 위젯 헬퍼
# ══════════════════════════════════════════════════
BG   = "#1a1a2e"
CARD = "#16213e"
ACC  = "#e94560"
ACC2 = "#f5a623"
FG   = "#eaeaea"
MUT  = "#888"

def card_frame(parent, **kw):
    f = tk.Frame(parent, bg=CARD, bd=0, **kw)
    return f

def h_label(parent, text, size=13, color=ACC):
    return tk.Label(parent, text=text, bg=CARD, fg=color,
                    font=("맑은 고딕", size, "bold"))

def body_label(parent, text, color=FG):
    return tk.Label(parent, text=text, bg=CARD, fg=color,
                    font=("맑은 고딕", 10))

def entry(parent, width=40, show=None):
    e = tk.Entry(parent, bg="#0f3460", fg=FG, insertbackground=FG,
                 font=("맑은 고딕", 10), relief="flat", bd=4,
                 width=width, show=show)
    return e

def btn(parent, text, cmd, color=ACC):
    return tk.Button(parent, text=text, command=cmd,
                     bg=color, fg="white", relief="flat",
                     font=("맑은 고딕", 10, "bold"),
                     activebackground="#c73652", activeforeground="white",
                     padx=12, pady=6, cursor="hand2")

def scrollbox(parent, h=16):
    st = scrolledtext.ScrolledText(parent, bg="#0f3460", fg=FG,
                                   font=("Consolas",9), relief="flat",
                                   insertbackground=FG, height=h, bd=0)
    return st

def sep(parent):
    tk.Frame(parent, bg="#2a2a4a", height=1).pack(fill="x", pady=8)


# ══════════════════════════════════════════════════
#  탭 1 – 점심 추천 AI Agent
# ══════════════════════════════════════════════════
class LunchTab(tk.Frame):
    MOODS = ["혼밥","여럿이 함께","⚡ 빠르게","💪 든든하게","🌿 가볍게",
             "🌶 매운 거","🍚 한식","🍣 일식","🥡 중식","🍝 양식","💰 1만원 이하","💊 건강식"]

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.active = set()
        self._build()

    def _build(self):
        top = card_frame(self)
        top.pack(fill="x", padx=16, pady=(16,6))

        h_label(top, "🍱 점심 메뉴 추천 AI Agent").pack(anchor="w", padx=12, pady=(12,4))
        body_label(top, "Anthropic API 키를 입력하고 조건을 선택한 뒤 추천받으세요.").pack(anchor="w", padx=12)

        # API Key
        row = tk.Frame(top, bg=CARD)
        row.pack(fill="x", padx=12, pady=8)
        body_label(row, "API Key:").pack(side="left")
        self.api_var = tk.StringVar()
        e = entry(row, width=48, show="*")
        e["textvariable"] = self.api_var
        e.pack(side="left", padx=8)
        self.show_var = tk.BooleanVar()
        def toggle():
            e.config(show="" if self.show_var.get() else "*")
        tk.Checkbutton(row, text="보기", variable=self.show_var, command=toggle,
                       bg=CARD, fg=MUT, selectcolor=CARD, activebackground=CARD,
                       font=("맑은 고딕",9)).pack(side="left")
        top.pack_configure()

        # 계절 자동 감지
        import datetime
        m = datetime.date.today().month
        season = ("봄🌸" if m in (3,4,5) else "여름☀️" if m in (6,7,8)
                  else "가을🍂" if m in (9,10,11) else "겨울❄️")
        body_label(top, f"현재 계절: {season}  |  이 정보가 AI 추천에 반영됩니다.").pack(anchor="w", padx=12, pady=(0,8))
        self._season = season

        sep(self)

        # 기분 칩
        mid = card_frame(self)
        mid.pack(fill="x", padx=16, pady=4)
        h_label(mid, "기분 & 조건 선택", size=11, color=ACC2).pack(anchor="w", padx=12, pady=(10,6))
        chip_frame = tk.Frame(mid, bg=CARD)
        chip_frame.pack(fill="x", padx=12, pady=(0,10))
        self.chip_btns = {}
        for i, mood in enumerate(self.MOODS):
            b = tk.Button(chip_frame, text=mood, bg="#0f3460", fg=MUT,
                          relief="flat", font=("맑은 고딕",9),
                          padx=8, pady=4, cursor="hand2",
                          command=lambda m=mood: self._toggle(m))
            b.grid(row=i//6, column=i%6, padx=4, pady=3, sticky="w")
            self.chip_btns[mood] = b

        # 추가 요청
        extra_row = tk.Frame(mid, bg=CARD)
        extra_row.pack(fill="x", padx=12, pady=(0,10))
        body_label(extra_row, "기타 요청:").pack(side="left")
        self.extra_var = tk.StringVar()
        ex = entry(extra_row, width=45)
        ex["textvariable"] = self.extra_var
        ex.pack(side="left", padx=8)
        ex.bind("<Return>", lambda e: self._recommend())
        btn(extra_row, "추천 받기 🍴", self._recommend).pack(side="left")

        sep(self)

        # 결과
        res = card_frame(self)
        res.pack(fill="both", expand=True, padx=16, pady=(0,12))
        h_label(res, "AI 추천 결과", size=11, color=ACC2).pack(anchor="w", padx=12, pady=(10,6))
        self.result_box = scrollbox(res, h=12)
        self.result_box.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _toggle(self, mood):
        b = self.chip_btns[mood]
        if mood in self.active:
            self.active.discard(mood)
            b.config(bg="#0f3460", fg=MUT)
        else:
            self.active.add(mood)
            b.config(bg=ACC, fg="white")

    def _recommend(self):
        key = self.api_var.get().strip()
        if not key.startswith("sk-ant"):
            messagebox.showerror("오류", "올바른 Anthropic API 키를 입력하세요\n(sk-ant-... 로 시작)")
            return
        cond = ", ".join(self.active)
        extra = self.extra_var.get().strip()
        all_cond = " / ".join(filter(None, [cond, extra])) or "특별한 조건 없음"
        self.result_box.delete("1.0", "end")
        self.result_box.insert("end", "AI가 분석 중입니다... 잠시만 기다려 주세요 ⏳\n")
        threading.Thread(target=self._call_api, args=(key, all_cond), daemon=True).start()

    def _call_api(self, key, conditions):
        import json, urllib.request, urllib.error
        system = (
            "당신은 친근하고 유쾌한 점심 메뉴 추천 AI 에이전트입니다. "
            "날씨/계절과 사용자 조건을 반영해 TOP 3 메뉴를 추천하세요.\n"
            "형식:\n🍽 오늘의 추천 TOP 3\n\n1순위: [메뉴]\n• 이유: ...\n• 팁: ...\n\n"
            "2순위/3순위도 동일하게. 마지막에 💬 한마디를 추가하세요. 한국어로, 이모지 활용."
        )
        user = f"현재 계절: {self._season}\n조건: {conditions}\n점심 추천해줘!"
        body = json.dumps({
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "system": system,
            "messages": [{"role":"user","content":user}]
        }).encode()
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-api-key": key,
                "anthropic-version": "2023-06-01"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read())
            text = data["content"][0]["text"]
        except urllib.error.HTTPError as e:
            err = json.loads(e.read())
            text = f"❌ API 오류: {err.get('error',{}).get('message','알 수 없는 오류')}"
        except Exception as e:
            text = f"❌ 오류: {e}"
        self.result_box.after(0, lambda: (
            self.result_box.delete("1.0","end"),
            self.result_box.insert("end", text)
        ))


# ══════════════════════════════════════════════════
#  탭 2 – 확장자 일괄 변경
# ══════════════════════════════════════════════════
class ExtTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        top = card_frame(self)
        top.pack(fill="x", padx=16, pady=(16,6))
        h_label(top, "📂 확장자 일괄 변경").pack(anchor="w", padx=12, pady=(12,4))
        body_label(top, "선택한 폴더 안의 파일 확장자를 한 번에 바꿉니다.").pack(anchor="w", padx=12, pady=(0,10))

        # 폴더 선택
        r1 = tk.Frame(top, bg=CARD); r1.pack(fill="x", padx=12, pady=4)
        body_label(r1, "폴더:").pack(side="left")
        self.folder_var = tk.StringVar()
        entry_f = entry(r1, width=42); entry_f["textvariable"] = self.folder_var
        entry_f.pack(side="left", padx=8)
        btn(r1, "찾아보기", self._browse, color="#0f3460").pack(side="left")

        # 확장자 입력
        r2 = tk.Frame(top, bg=CARD); r2.pack(fill="x", padx=12, pady=4)
        body_label(r2, "기존 확장자:").pack(side="left")
        self.src_var = tk.StringVar()
        entry(r2, width=8)["textvariable"] = self.src_var
        e_src = entry(r2, width=8); e_src["textvariable"] = self.src_var; e_src.pack(side="left", padx=6)
        body_label(r2, "→  변경할 확장자:").pack(side="left")
        self.dst_var = tk.StringVar()
        e_dst = entry(r2, width=8); e_dst["textvariable"] = self.dst_var; e_dst.pack(side="left", padx=6)

        # 하위 폴더 포함
        self.sub_var = tk.BooleanVar(value=True)
        tk.Checkbutton(top, text="하위 폴더 포함", variable=self.sub_var,
                       bg=CARD, fg=FG, selectcolor=CARD, activebackground=CARD,
                       font=("맑은 고딕",10)).pack(anchor="w", padx=12, pady=4)

        btn(top, "확장자 변경 실행 ▶", self._run, color=ACC).pack(anchor="w", padx=12, pady=(6,12))
        sep(self)

        # 로그
        log = card_frame(self)
        log.pack(fill="both", expand=True, padx=16, pady=(0,12))
        h_label(log, "실행 로그", size=11, color=ACC2).pack(anchor="w", padx=12, pady=(10,4))
        self.log_box = scrollbox(log, h=14)
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _browse(self):
        d = filedialog.askdirectory()
        if d: self.folder_var.set(d)

    def _log(self, msg):
        self.log_box.insert("end", msg+"\n")
        self.log_box.see("end")

    def _run(self):
        folder = self.folder_var.get().strip()
        src = self.src_var.get().strip().lstrip(".")
        dst = self.dst_var.get().strip().lstrip(".")
        if not folder or not os.path.isdir(folder):
            messagebox.showerror("오류", "유효한 폴더를 선택하세요."); return
        if not src or not dst:
            messagebox.showerror("오류", "기존/변경 확장자를 모두 입력하세요."); return
        self.log_box.delete("1.0","end")
        self._log(f"📂 폴더: {folder}")
        self._log(f"🔄 .{src} → .{dst}\n{'─'*40}")
        count = 0
        walk = os.walk(folder) if self.sub_var.get() else [(folder, [], os.listdir(folder))]
        for root, _, files in walk:
            for f in files:
                if f.lower().endswith(f".{src.lower()}"):
                    old = os.path.join(root, f)
                    new = os.path.join(root, f[:-len(src)] + dst)
                    try:
                        os.rename(old, new)
                        self._log(f"✅ {f}  →  {os.path.basename(new)}")
                        count += 1
                    except Exception as e:
                        self._log(f"❌ {f} 실패: {e}")
        self._log(f"\n{'─'*40}\n총 {count}개 파일 변경 완료!")


# ══════════════════════════════════════════════════
#  탭 3 – 설치 프로그램 목록
# ══════════════════════════════════════════════════
class InstalledTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        top = card_frame(self)
        top.pack(fill="x", padx=16, pady=(16,6))
        h_label(top, "💻 설치 프로그램 목록").pack(anchor="w", padx=12, pady=(12,4))
        body_label(top, "현재 컴퓨터에 설치된 프로그램 목록을 불러옵니다.").pack(anchor="w", padx=12, pady=(0,8))

        r = tk.Frame(top, bg=CARD); r.pack(fill="x", padx=12, pady=(0,8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._filter())
        se = entry(r, width=30); se["textvariable"] = self.search_var
        se.pack(side="left", padx=(0,8))
        body_label(r, "← 이름으로 검색").pack(side="left")
        btn(r, "목록 불러오기 🔄", self._load).pack(side="right")
        btn(r, "엑셀로 저장 💾", self._export, color="#0f3460").pack(side="right", padx=(0,8))

        sep(self)

        # 트리뷰
        tree_frame = tk.Frame(self, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=16, pady=(0,12))
        cols = ("name","version","publisher")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        for c,h,w in zip(cols,["프로그램 이름","버전","제조사"],[320,120,200]):
            self.tree.heading(c, text=h, command=lambda _c=c: self._sort(_c))
            self.tree.column(c, width=w, anchor="w")
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.all_data = []

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        self.all_data = []
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        data = []
        if platform.system() == "Windows":
            import winreg
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                for path in (
                    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
                ):
                    try:
                        key = winreg.OpenKey(hive, path)
                        for i in range(winreg.QueryInfoKey(key)[0]):
                            try:
                                sub = winreg.OpenKey(key, winreg.EnumKey(key, i))
                                name    = winreg.QueryValueEx(sub,"DisplayName")[0]    if self._rv(sub,"DisplayName")    else ""
                                version = winreg.QueryValueEx(sub,"DisplayVersion")[0] if self._rv(sub,"DisplayVersion") else ""
                                pub     = winreg.QueryValueEx(sub,"Publisher")[0]      if self._rv(sub,"Publisher")      else ""
                                if name: data.append((name.strip(),version,pub))
                            except: pass
                    except: pass
        else:
            # Mac / Linux fallback
            try:
                out = subprocess.check_output(["pip","list","--format=columns"], text=True)
                for line in out.strip().splitlines()[2:]:
                    parts = line.split()
                    if len(parts)>=2: data.append((parts[0], parts[1], "Python Package"))
            except: pass

        data = sorted(set(data), key=lambda x: x[0].lower())
        self.all_data = data
        self.tree.after(0, self._refresh)

    def _rv(self, key, name):
        try: import winreg; winreg.QueryValueEx(key, name); return True
        except: return False

    def _refresh(self):
        q = self.search_var.get().lower()
        self.tree.delete(*self.tree.get_children())
        for row in self.all_data:
            if q in row[0].lower() or q in row[2].lower():
                self.tree.insert("", "end", values=row)

    def _filter(self):
        self._refresh()

    def _sort(self, col):
        idx = {"name":0,"version":1,"publisher":2}[col]
        self.all_data.sort(key=lambda x: x[idx].lower())
        self._refresh()

    def _export(self):
        if not self.all_data:
            messagebox.showinfo("알림","먼저 목록을 불러오세요."); return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV 파일","*.csv"),("텍스트","*.txt")],
            initialfile="설치프로그램목록.csv"
        )
        if path:
            with open(path,"w",encoding="utf-8-sig") as f:
                f.write("프로그램 이름,버전,제조사\n")
                for row in self.all_data:
                    f.write(",".join(f'"{c}"' for c in row)+"\n")
            messagebox.showinfo("완료", f"저장 완료!\n{path}")


# ══════════════════════════════════════════════════
#  탭 4 – 실행 중인 프로세스 목록
# ══════════════════════════════════════════════════
class ProcessTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()
        self._auto = None

    def _build(self):
        top = card_frame(self)
        top.pack(fill="x", padx=16, pady=(16,6))
        h_label(top, "⚙️  실행 중인 프로세스 목록").pack(anchor="w", padx=12, pady=(12,4))
        body_label(top, "현재 실행 중인 프로세스를 실시간으로 확인합니다.").pack(anchor="w", padx=12, pady=(0,8))

        r = tk.Frame(top, bg=CARD); r.pack(fill="x", padx=12, pady=(0,8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._filter())
        se = entry(r, width=25); se["textvariable"] = self.search_var
        se.pack(side="left", padx=(0,8))
        body_label(r,"← 프로세스 검색").pack(side="left")
        btn(r,"새로고침 🔄", self._load).pack(side="right")
        btn(r,"선택 프로세스 종료 ❌", self._kill, color="#c0392b").pack(side="right",padx=(0,8))
        self.auto_var = tk.BooleanVar()
        tk.Checkbutton(r, text="3초 자동갱신", variable=self.auto_var,
                       command=self._toggle_auto,
                       bg=CARD, fg=FG, selectcolor=CARD, activebackground=CARD,
                       font=("맑은 고딕",9)).pack(side="right",padx=8)

        sep(self)

        tf = tk.Frame(self, bg=BG)
        tf.pack(fill="both", expand=True, padx=16, pady=(0,12))
        cols = ("pid","name","cpu","mem","status")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings")
        for c,h,w in zip(cols,["PID","프로세스명","CPU%","메모리(MB)","상태"],[70,230,70,100,90]):
            self.tree.heading(c,text=h, command=lambda _c=c: self._sort(_c))
            self.tree.column(c,width=w,anchor="center" if c!="name" else "w")
        vsb = ttk.Scrollbar(tf,orient="vertical",command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left",fill="both",expand=True)
        vsb.pack(side="right",fill="y")
        self.all_data = []
        self._load()

    def _load(self):
        self.all_data = []
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_info","status"]):
            try:
                mem = round(p.info["memory_info"].rss / 1024**2, 1) if p.info["memory_info"] else 0
                self.all_data.append((
                    p.info["pid"], p.info["name"],
                    p.info["cpu_percent"], mem, p.info["status"]
                ))
            except: pass
        self._refresh()

    def _refresh(self):
        q = self.search_var.get().lower()
        self.tree.delete(*self.tree.get_children())
        for row in self.all_data:
            if q in str(row[0]) or q in row[1].lower():
                self.tree.insert("","end",values=row)

    def _filter(self): self._refresh()

    def _sort(self, col):
        idx = {"pid":0,"name":1,"cpu":2,"mem":3,"status":4}[col]
        self.all_data.sort(key=lambda x: (str(x[idx]).lower() if isinstance(x[idx],str) else x[idx]), reverse=True)
        self._refresh()

    def _kill(self):
        sel = self.tree.selection()
        if not sel: messagebox.showinfo("알림","종료할 프로세스를 선택하세요."); return
        pid = int(self.tree.item(sel[0])["values"][0])
        name = self.tree.item(sel[0])["values"][1]
        if messagebox.askyesno("확인", f"'{name}' (PID {pid}) 을 종료하시겠습니까?"):
            try:
                psutil.Process(pid).terminate()
                messagebox.showinfo("완료",f"'{name}' 종료됨"); self._load()
            except Exception as e:
                messagebox.showerror("오류",str(e))

    def _toggle_auto(self):
        if self.auto_var.get():
            self._schedule()
        else:
            if self._auto: self.after_cancel(self._auto); self._auto = None

    def _schedule(self):
        self._load()
        if self.auto_var.get():
            self._auto = self.after(3000, self._schedule)


# ══════════════════════════════════════════════════
#  탭 5 – Office 파일 비밀번호
# ══════════════════════════════════════════════════
class PasswordTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        top = card_frame(self)
        top.pack(fill="x", padx=16, pady=(16,6))
        h_label(top, "🔒 Office 파일 비밀번호 부여").pack(anchor="w", padx=12, pady=(12,4))
        body_label(top, "xlsx / docx / pptx 파일에 열기 암호를 설정합니다.").pack(anchor="w", padx=12, pady=(0,8))

        # 파일 선택
        r1 = tk.Frame(top, bg=CARD); r1.pack(fill="x", padx=12, pady=4)
        body_label(r1,"원본 파일:").pack(side="left")
        self.file_var = tk.StringVar()
        ef = entry(r1, width=44); ef["textvariable"] = self.file_var
        ef.pack(side="left", padx=8)
        btn(r1,"찾아보기", self._browse_file, color="#0f3460").pack(side="left")

        # 출력 파일
        r2 = tk.Frame(top, bg=CARD); r2.pack(fill="x", padx=12, pady=4)
        body_label(r2,"저장 경로:").pack(side="left")
        self.out_var = tk.StringVar()
        eo = entry(r2, width=44); eo["textvariable"] = self.out_var
        eo.pack(side="left", padx=8)
        btn(r2,"저장 위치", self._browse_out, color="#0f3460").pack(side="left")

        # 비밀번호
        r3 = tk.Frame(top, bg=CARD); r3.pack(fill="x", padx=12, pady=4)
        body_label(r3,"비밀번호:").pack(side="left")
        self.pw_var = tk.StringVar()
        epw = entry(r3, width=24, show="*"); epw["textvariable"] = self.pw_var
        epw.pack(side="left", padx=8)
        body_label(r3,"확인:").pack(side="left")
        self.pw2_var = tk.StringVar()
        epw2 = entry(r3, width=24, show="*"); epw2["textvariable"] = self.pw2_var
        epw2.pack(side="left", padx=8)

        btn(top,"🔐 비밀번호 설정", self._set_pw, color=ACC).pack(anchor="w", padx=12, pady=(8,12))
        sep(self)

        log = card_frame(self)
        log.pack(fill="both", expand=True, padx=16, pady=(0,12))
        h_label(log,"작업 로그", size=11, color=ACC2).pack(anchor="w", padx=12, pady=(10,4))
        self.log_box = scrollbox(log, h=10)
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0,12))
        self._log("ℹ️  지원 형식: .xlsx, .docx, .pptx\n")

    def _browse_file(self):
        f = filedialog.askopenfilename(
            filetypes=[("Office 파일","*.xlsx *.docx *.pptx"),("모든 파일","*.*")])
        if f:
            self.file_var.set(f)
            base, ext = os.path.splitext(f)
            self.out_var.set(base+"_암호설정"+ext)

    def _browse_out(self):
        f = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Office 파일","*.xlsx *.docx *.pptx")])
        if f: self.out_var.set(f)

    def _log(self, msg):
        self.log_box.insert("end", msg+"\n")
        self.log_box.see("end")

    def _set_pw(self):
        src = self.file_var.get().strip()
        dst = self.out_var.get().strip()
        pw  = self.pw_var.get()
        pw2 = self.pw2_var.get()
        if not src or not os.path.exists(src):
            messagebox.showerror("오류","원본 파일을 선택하세요."); return
        if not dst:
            messagebox.showerror("오류","저장 경로를 입력하세요."); return
        if not pw:
            messagebox.showerror("오류","비밀번호를 입력하세요."); return
        if pw != pw2:
            messagebox.showerror("오류","비밀번호가 일치하지 않습니다."); return
        threading.Thread(target=self._do_encrypt, args=(src,dst,pw), daemon=True).start()

    def _do_encrypt(self, src, dst, pw):
        try:
            import msoffcrypto, io
            with open(src,"rb") as f:
                office = msoffcrypto.OfficeFile(f)
                office.load_key(password=pw)  # test parse
            # 실제 암호화
            with open(src,"rb") as f:
                buf = io.BytesIO()
                office2 = msoffcrypto.OfficeFile(f)
                office2.encrypt(pw, buf)
            with open(dst,"wb") as out:
                out.write(buf.getvalue())
            self.log_box.after(0, lambda: (
                self._log(f"✅ 완료! 저장 위치: {dst}"),
                self._log(f"   비밀번호: {'*'*len(pw)}")
            ))
        except Exception as e:
            self.log_box.after(0, lambda: self._log(f"❌ 오류: {e}"))


# ══════════════════════════════════════════════════
if __name__ == "__main__":
    App().mainloop()