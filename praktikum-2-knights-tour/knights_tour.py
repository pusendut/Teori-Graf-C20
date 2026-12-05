#!/usr/bin/env python3
"""
Tugas Praktikum 2 - Teori Graph (EF234304)
The Knight's Tour Problem (Open Tour & Closed Tour)

Referensi Slide: Pertemuan III - Teori Graph: Graph Traversals (Halaman 25 & 26)
Menggunakan Warnsdorff's Heuristic + Backtracking untuk menemukan:
  a. Open Tour  (Hamiltonian Path  - berakhir di sebarang kotak)
  b. Closed Tour (Hamiltonian Cycle - berakhir pada attacking square)

Catatan: Hanya menggunakan Python Standard Library (tanpa pip install).
Mendukung mode GUI Interaktif (Tkinter, visualisasi rute seperti Slide Hal. 25)
maupun mode Terminal (CLI + Export SVG).
"""

from __future__ import annotations

import sys
import time
from typing import List, Optional, Tuple


KNIGHT_MOVES: List[Tuple[int, int]] = [
    (-2, -1), (-2, 1),
    (-1, -2), (-1, 2),
    (1, -2),  (1, 2),
    (2, -1),  (2, 1),
]


def is_attacking(r1: int, c1: int, r2: int, c2: int) -> bool:
    """Mengembalikan True jika (r1, c1) dan (r2, c2) saling menyerang (langkah kuda)."""
    dr = abs(r1 - r2)
    dc = abs(c1 - c2)
    return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)


def coord_to_chess(row: int, col: int, n: int = 8) -> str:
    """Konversi (row, col) 0-indexed (row 0 = atas) ke notasi catur (misal a8, e4)."""
    file_char = chr(ord("a") + col)
    rank_num = n - row
    return f"{file_char}{rank_num}"


def chess_to_coord(notation: str, n: int = 8) -> Tuple[int, int]:
    """Konversi notasi catur (misal 'a1') atau 'row,col' (0-indexed) ke (row, col)."""
    s = notation.strip().lower()
    if "," in s or " " in s:
        parts = s.replace(",", " ").split()
        r, c = int(parts[0]), int(parts[1])
        if not (0 <= r < n and 0 <= c < n):
            raise ValueError(f"Koordinat harus dalam rentang 0..{n - 1}")
        return r, c
    if len(s) >= 2 and s[0].isalpha() and s[1:].isdigit():
        col = ord(s[0]) - ord("a")
        rank = int(s[1:])
        row = n - rank
        if not (0 <= row < n and 0 <= col < n):
            raise ValueError(f"Notasi catur di luar papan {n}x{n}")
        return row, col
    raise ValueError("Format posisi tidak valid. Gunakan notasi catur (misal a1) atau baris,kolom (misal 0,0).")


def solve_knights_tour(
    n: int = 8,
    start_r: int = 0,
    start_c: int = 0,
    closed: bool = False,
    max_backtracks: int = 150000,
) -> Tuple[Optional[List[Tuple[int, int]]], int]:
    """
    Mencari solusi Knight's Tour pada papan n x n mulai dari (start_r, start_c).

    Returns:
        (path, backtracks_used) di mana path adalah list koordinat [(r, c), ...]
        panjang n*n jika ditemukan, atau None jika tidak ditemukan.
    """
    total_cells = n * n
    if closed and (total_cells % 2 == 1 or n < 6):
        return None, 0
    if not closed and n < 5 and n != 1:
        return None, 0

    center = (n - 1) / 2.0

    tie_breakers = [
        lambda r, c, deg: (deg, -((r - center) ** 2 + (c - center) ** 2)),
        lambda r, c, deg: (deg, ((r - center) ** 2 + (c - center) ** 2)),
        lambda r, c, deg: (deg, r, c),
        lambda r, c, deg: (deg, -r, -c),
    ]

    total_backtracks = 0

    for tie_fn in tie_breakers:
        board = [[-1] * n for _ in range(n)]
        path: List[Tuple[int, int]] = [(start_r, start_c)]
        board[start_r][start_c] = 0
        backtracks = 0

        def onward_degree(r: int, c: int) -> int:
            cnt = 0
            for dr, dc in KNIGHT_MOVES:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == -1:
                    cnt += 1
            return cnt

        def has_unvisited_start_neighbor() -> bool:
            for dr, dc in KNIGHT_MOVES:
                nr, nc = start_r + dr, start_c + dc
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == -1:
                    return True
            return False

        def dfs(r: int, c: int, step: int) -> bool:
            nonlocal backtracks
            if step == total_cells:
                if not closed:
                    return True
                return is_attacking(r, c, start_r, start_c)

            if closed and step < total_cells - 1 and not has_unvisited_start_neighbor():
                return False

            candidates = []
            for dr, dc in KNIGHT_MOVES:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == -1:
                    deg = onward_degree(nr, nc)
                    if deg == 0 and step < total_cells - 1:
                        continue
                    candidates.append((tie_fn(nr, nc, deg), nr, nc))

            candidates.sort(key=lambda x: x[0])

            for _, nr, nc in candidates:
                board[nr][nc] = step
                path.append((nr, nc))
                if dfs(nr, nc, step + 1):
                    return True
                path.pop()
                board[nr][nc] = -1
                backtracks += 1
                if backtracks >= max_backtracks:
                    return False

            return False

        if dfs(start_r, start_c, 1):
            return path, total_backtracks + backtracks
        total_backtracks += backtracks

    return None, total_backtracks


def verify_tour(path: List[Tuple[int, int]], n: int, closed: bool) -> bool:
    """Memverifikasi keabsahan solusi Knight's Tour."""
    if len(path) != n * n or len(set(path)) != n * n:
        return False
    for i in range(len(path) - 1):
        if not is_attacking(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1]):
            return False
    if closed and not is_attacking(path[-1][0], path[-1][1], path[0][0], path[0][1]):
        return False
    return True


def render_ascii_board(path: List[Tuple[int, int]], n: int) -> str:
    """Menampilkan papan catur berisi nomor urutan langkah 1..N^2."""
    grid = [[0] * n for _ in range(n)]
    for step, (r, c) in enumerate(path, 1):
        grid[r][c] = step

    cell_w = max(3, len(str(n * n)) + 1)
    border = "   +" + ("-" * (cell_w + 1) + "+") * n
    lines = [border]
    for r in range(n):
        rank_label = f"{n - r:2d} |"
        row_str = "".join(f"{grid[r][c]:>{cell_w}} |" for c in range(n))
        lines.append(rank_label + row_str)
        lines.append(border)

    col_labels = "    " + "".join(
        f"{chr(ord('a') + c):^{cell_w + 2}}" for c in range(n)
    )
    lines.append(col_labels)
    return "\n".join(lines)


def export_svg(
    path: List[Tuple[int, int]],
    n: int,
    closed: bool,
    filename: str,
    slide_style: bool = True,
) -> None:
    """Mengekspor visualisasi rute perjalanan kuda ke file SVG (seperti Slide Hal. 25)."""
    cell = 60
    pad = 40
    size = n * cell + pad * 2
    arrow_color = "#0f172a" if slide_style else "#dc2626"
    line_color = "#0f172a" if slide_style else "#2563eb"
    start_color = "#0f172a" if slide_style else "#16a34a"

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="7" refY="3.5" orient="auto">',
        f'<polygon points="0 0, 8 3.5, 0 7" fill="{arrow_color}"/></marker></defs>',
    ]

    for r in range(n):
        for c in range(n):
            x = pad + c * cell
            y = pad + r * cell
            fill = "#ffffff" if slide_style else ("#f8fafc" if (r + c) % 2 == 0 else "#e2e8f0")
            svg_parts.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#94a3b8" stroke-width="1"/>'
            )

    for i in range(n):
        cx = pad + i * cell + cell / 2
        cy = pad + i * cell + cell / 2
        svg_parts.append(
            f'<text x="{cx}" y="{pad + n * cell + 24}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#475569">{chr(ord("a") + i)}</text>'
        )
        svg_parts.append(
            f'<text x="{pad - 16}" y="{cy + 5}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#475569">{n - i}</text>'
        )

    points = [
        (pad + c * cell + cell / 2, pad + r * cell + cell / 2) for r, c in path
    ]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    svg_parts.append(
        f'<polyline points="{poly}" fill="none" stroke="{line_color}" stroke-width="2" stroke-linejoin="round" marker-end="url(#arrow)"/>'
    )

    if closed and len(points) > 1:
        x1, y1 = points[-1]
        x2, y2 = points[0]
        svg_parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#16a34a" stroke-width="2" stroke-dasharray="6,4"/>'
        )

    sx, sy = points[0]
    svg_parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5.5" fill="{start_color}"/>')
    svg_parts.append("</svg>")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_parts))


def launch_gui(
    initial_n: int = 8,
    initial_start: Tuple[int, int] = (0, 0),
    initial_closed: bool = False,
) -> None:
    """
    Membuka aplikasi GUI Desktop (Tkinter) untuk visualisasi Knight's Tour
    menyerupai gambar rute pada Slide Hal. 25, lengkap dengan animasi & klik kotak.
    """
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except ImportError:
        print("Tkinter tidak tersedia. Menjalankan mode CLI...")
        run_tour(initial_n, initial_start[0], initial_start[1], initial_closed)
        return

    win = tk.Tk()
    win.title("Praktikum 2 - The Knight's Tour (Teori Graph EF234304)")
    win.configure(bg="#f8fafc")

    state = {
        "n": initial_n,
        "start": initial_start,
        "closed": initial_closed,
        "path": [],
        "visible": 0,
        "after_id": None,
        "cell": 58,
        "pad": 36,
    }

    # --- Panel Kontrol Atas ---
    ctrl = tk.Frame(win, bg="#0f172a", padx=12, pady=10)
    ctrl.pack(fill=tk.X)

    tk.Label(ctrl, text="Ukuran:", fg="#cbd5e1", bg="#0f172a", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
    size_var = tk.StringVar(value=str(initial_n))
    size_cb = ttk.Combobox(ctrl, textvariable=size_var, values=["6", "8", "10", "12"], width=4, state="readonly")
    size_cb.pack(side=tk.LEFT, padx=(4, 12))

    tk.Label(ctrl, text="Awal:", fg="#cbd5e1", bg="#0f172a", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
    start_var = tk.StringVar(value=coord_to_chess(initial_start[0], initial_start[1], initial_n))
    start_entry = tk.Entry(ctrl, textvariable=start_var, width=6, font=("Segoe UI", 10))
    start_entry.pack(side=tk.LEFT, padx=(4, 12))

    tk.Label(ctrl, text="Jenis:", fg="#cbd5e1", bg="#0f172a", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
    mode_var = tk.StringVar(value="Closed Tour" if initial_closed else "Open Tour")
    mode_cb = ttk.Combobox(
        ctrl, textvariable=mode_var, values=["Open Tour", "Closed Tour"], width=12, state="readonly"
    )
    mode_cb.pack(side=tk.LEFT, padx=(4, 12))

    slide_style_var = tk.BooleanVar(value=True)
    show_nums_var = tk.BooleanVar(value=False)

    # --- Panel Opsi Visual ---
    opt = tk.Frame(win, bg="#e2e8f0", padx=12, pady=6)
    opt.pack(fill=tk.X)
    tk.Checkbutton(
        opt, text="Mode Grid Minimalis (Seperti Slide Hal. 25)", variable=slide_style_var, bg="#e2e8f0"
    ).pack(side=tk.LEFT, padx=(0, 14))
    tk.Checkbutton(opt, text="Tampilkan Nomor Langkah", variable=show_nums_var, bg="#e2e8f0").pack(side=tk.LEFT)

    # --- Canvas Papan Catur ---
    canvas_frame = tk.Frame(win, bg="#f8fafc", padx=12, pady=10)
    canvas_frame.pack()
    canvas = tk.Canvas(canvas_frame, bg="#ffffff", highlightthickness=1, highlightbackground="#94a3b8")
    canvas.pack()

    status_var = tk.StringVar(value="Klik kotak mana saja di papan untuk memilih posisi awal kuda.")
    tk.Label(win, textvariable=status_var, bg="#f1f5f9", fg="#1e293b", font=("Segoe UI", 9, "bold"), pady=6).pack(
        fill=tk.X
    )

    def stop_anim() -> None:
        if state["after_id"] is not None:
            win.after_cancel(state["after_id"])
            state["after_id"] = None

    def draw_board() -> None:
        n = state["n"]
        cell = max(38, min(60, 480 // n))
        pad = 34
        state["cell"] = cell
        state["pad"] = pad
        size = n * cell + pad * 2
        canvas.config(width=size, height=size)
        canvas.delete("all")

        slide_style = slide_style_var.get()
        show_nums = show_nums_var.get()
        path = state["path"]
        visible = min(state["visible"], len(path))
        step_lookup = {path[i]: i + 1 for i in range(visible)}

        for r in range(n):
            for c in range(n):
                x1 = pad + c * cell
                y1 = pad + r * cell
                x2 = x1 + cell
                y2 = y1 + cell
                if slide_style:
                    fill = "#ffffff"
                else:
                    fill = "#cbd5e1" if (r + c) % 2 == 1 else "#f8fafc"
                    if (r, c) == state["start"]:
                        fill = "#dcfce7"
                canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#94a3b8", width=1)
                if show_nums and (r, c) in step_lookup:
                    canvas.create_text(
                        x1 + 10,
                        y1 + 11,
                        text=str(step_lookup[(r, c)]),
                        fill="#64748b",
                        font=("Segoe UI", 8, "bold"),
                    )

        for i in range(n):
            cx = pad + i * cell + cell / 2
            cy = pad + i * cell + cell / 2
            canvas.create_text(cx, pad + n * cell + 16, text=chr(ord("a") + i), fill="#475569", font=("Segoe UI", 9, "bold"))
            canvas.create_text(pad - 16, cy, text=str(n - i), fill="#475569", font=("Segoe UI", 9, "bold"))

        if visible > 0:
            pts = [(pad + c * cell + cell / 2, pad + r * cell + cell / 2) for r, c in path[:visible]]
            line_color = "#0f172a" if slide_style else "#2563eb"
            for i in range(len(pts) - 1):
                is_last_seg = i == len(pts) - 2
                canvas.create_line(
                    pts[i][0],
                    pts[i][1],
                    pts[i + 1][0],
                    pts[i + 1][1],
                    fill=line_color,
                    width=1.8 if slide_style else 2.2,
                    arrow=tk.LAST if is_last_seg else tk.NONE,
                    arrowshape=(10, 12, 4),
                )

            if state["closed"] and visible == len(path) and len(path) == n * n:
                canvas.create_line(
                    pts[-1][0],
                    pts[-1][1],
                    pts[0][0],
                    pts[0][1],
                    fill="#16a34a",
                    width=2.0,
                    dash=(6, 4),
                )

            sx, sy = pts[0]
            canvas.create_oval(
                sx - 4.5,
                sy - 4.5,
                sx + 4.5,
                sy + 4.5,
                fill="#0f172a" if slide_style else "#16a34a",
                outline="#ffffff",
                width=1,
            )

    def solve_and_draw(animate: bool = False) -> None:
        stop_anim()
        n = int(size_var.get())
        closed = mode_var.get() == "Closed Tour"
        try:
            sr, sc = chess_to_coord(start_var.get(), n)
        except ValueError as err:
            messagebox.showerror("Input Tidak Valid", str(err))
            return

        state["n"] = n
        state["start"] = (sr, sc)
        state["closed"] = closed

        t0 = time.perf_counter()
        path, bt = solve_knights_tour(n, sr, sc, closed)
        ms = (time.perf_counter() - t0) * 1000

        if path is None:
            state["path"] = []
            state["visible"] = 0
            status_var.set("Solusi tidak ditemukan untuk konfigurasi ini.")
            draw_board()
            return

        state["path"] = path
        state["visible"] = 1 if animate else len(path)
        end_r, end_c = path[-1]
        atk = "Ya (Attacking Square)" if is_attacking(end_r, end_c, sr, sc) else "Tidak"
        status_var.set(
            f"{mode_var.get()} {n}x{n} | {coord_to_chess(sr, sc, n)} -> {coord_to_chess(end_r, end_c, n)} "
            f"| Menyerang Awal: {atk} | Waktu: {ms:.2f} ms (backtracks: {bt})"
        )
        draw_board()
        if animate:
            step_anim()

    def step_anim() -> None:
        if state["visible"] < len(state["path"]):
            state["visible"] += 1
            draw_board()
            state["after_id"] = win.after(55, step_anim)
        else:
            state["after_id"] = None

    def on_canvas_click(event: tk.Event) -> None:
        n = state["n"]
        c = int((event.x - state["pad"]) // state["cell"])
        r = int((event.y - state["pad"]) // state["cell"])
        if 0 <= r < n and 0 <= c < n:
            start_var.set(coord_to_chess(r, c, n))
            solve_and_draw(animate=False)

    def on_export() -> None:
        if not state["path"]:
            return
        fname = filedialog.asksaveasfilename(
            defaultextension=".svg",
            filetypes=[("SVG Image", "*.svg")],
            initialfile=f"knights_tour_{'closed' if state['closed'] else 'open'}.svg",
        )
        if fname:
            export_svg(state["path"], state["n"], state["closed"], fname, slide_style=slide_style_var.get())
            messagebox.showinfo("Berhasil", f"Visualisasi rute disimpan ke:\n{fname}")

    tk.Button(
        ctrl, text="Cari Rute", command=lambda: solve_and_draw(False), bg="#2563eb", fg="#ffffff", relief=tk.FLAT, padx=10
    ).pack(side=tk.LEFT, padx=3)
    tk.Button(
        ctrl, text="Animasikan", command=lambda: solve_and_draw(True), bg="#10b981", fg="#ffffff", relief=tk.FLAT, padx=10
    ).pack(side=tk.LEFT, padx=3)
    tk.Button(
        ctrl, text="Export SVG", command=on_export, bg="#475569", fg="#ffffff", relief=tk.FLAT, padx=10
    ).pack(side=tk.LEFT, padx=3)

    slide_style_var.trace_add("write", lambda *_: draw_board())
    show_nums_var.trace_add("write", lambda *_: draw_board())
    canvas.bind("<Button-1>", on_canvas_click)

    solve_and_draw(animate=False)
    win.mainloop()


def run_tour(
    n: int,
    start_r: int,
    start_c: int,
    closed: bool,
    svg_out: Optional[str] = None,
) -> None:
    path, _ = solve_knights_tour(n=n, start_r=start_r, start_c=start_c, closed=closed)

    if closed:
        header = "b. Closed Tour — Mengakhiri perjalanan pada attacking square"
    else:
        header = "a. Open Tour — Mengakhiri perjalanan di sebarang kotak"

    if path is None:
        print(f"{header}")
        print("   Solusi tidak ditemukan untuk konfigurasi ini.")
        if closed and (n * n) % 2 == 1:
            print("   Catatan: Closed Tour tidak mungkin ada pada papan berukuran ganjil x ganjil.")
        return

    start_pos = coord_to_chess(start_r, start_c, n)
    end_pos = coord_to_chess(path[-1][0], path[-1][1], n)
    print(f"{header} ({start_pos} -> {end_pos})")
    print(render_ascii_board(path, n))
    chess_steps = [coord_to_chess(r, c, n) for r, c in path]
    print("Rute:")
    for i in range(0, len(chess_steps), 16):
        print("  " + " -> ".join(chess_steps[i : i + 16]))

    if svg_out:
        export_svg(path, n, closed, svg_out)
        print(f"Visualisasi rute disimpan ke: {svg_out}")


def interactive_menu() -> None:
    while True:
        print("\n=== MENU PRAKTIKUM 2: THE KNIGHT'S TOUR ===")
        print("1. Buka Visualisasi GUI Interaktif (Rute Seperti Slide Hal. 25)")
        print("2. Open Tour (8x8) di Terminal")
        print("3. Closed Tour (8x8) di Terminal")
        print("4. Custom Ukuran Papan (N x N) di Terminal")
        print("0. Keluar")
        choice = input("Pilih menu [0-4]: ").strip()

        if choice == "0":
            print("Selesai.")
            break
        elif choice == "1":
            launch_gui()
            continue
        elif choice in ("2", "3"):
            n = 8
            closed = choice == "3"
        elif choice == "4":
            try:
                n = int(input("Ukuran papan N (misal 6, 8, 10): ").strip())
                mode = input("Jenis tour: [1] Open Tour  [2] Closed Tour: ").strip()
                closed = mode == "2"
            except ValueError:
                print("Input tidak valid.")
                continue
        else:
            print("Pilihan tidak valid.")
            continue

        pos_raw = input("Posisi awal (notasi catur misal a1, atau baris,kolom misal 0,0) [default a8]: ").strip()
        try:
            start_r, start_c = chess_to_coord(pos_raw if pos_raw else "a8", n)
        except ValueError as e:
            print(f"Error: {e}")
            continue

        svg_ans = input("Simpan visualisasi rute ke SVG? (nama file atau kosongkan untuk skip): ").strip()
        run_tour(n, start_r, start_c, closed, svg_out=svg_ans if svg_ans else None)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--menu" in args:
        interactive_menu()
    elif "--gui" in args:
        launch_gui()
    elif args:
        pos = args[0]
        is_closed = len(args) > 1 and args[1].lower() == "closed"
        board_n = int(args[2]) if len(args) > 2 else 8
        sr, sc = chess_to_coord(pos, board_n)
        run_tour(board_n, sr, sc, is_closed)
    else:
        # Langsung jalankan Open Tour & Closed Tour (8x8) dan tampilkan hasil di terminal
        run_tour(8, 0, 0, closed=False)
        print()
        run_tour(8, 0, 0, closed=True)
