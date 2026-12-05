#!/usr/bin/env python3
"""
Tugas Praktikum 1 - Teori Graph (EF234304)
Largest Monotonically Increasing Subsequence (LMIS) menggunakan Aplikasi Tree.

Referensi Slide: Pertemuan III - Teori Graph: Tree (Halaman 3 & 17)
Contoh default: 4, 1, 13, 7, 0, 2, 8, 11, 3

Catatan: Hanya menggunakan Python Standard Library (tanpa pip install).
Mendukung mode Terminal (CLI) dan Visualisasi Tree (Tkinter GUI + Export SVG).
"""

from __future__ import annotations

import bisect
import random
import sys
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


DEFAULT_SEQUENCE = [4, 1, 13, 7, 0, 2, 8, 11, 3]


@dataclass
class TreeNode:
    """Representasi simpul (vertex) pada LMIS Tree."""

    value: Optional[float]  # None untuk virtual root
    index: int  # -1 untuk virtual root
    depth: int = 0
    children: List["TreeNode"] = field(default_factory=list)
    is_on_lmis: bool = False
    x: float = 0.0
    y: float = 0.0


def build_lmis_tree(
    seq: List[float], strict: bool = True, max_nodes: int = 1500
) -> Tuple[TreeNode, int, bool]:
    """
    Membangun tree untuk mencari semua monotonically increasing subsequence.
    Mengembalikan (root, total_nodes, truncated).
    """
    root = TreeNode(value=None, index=-1, depth=0)
    node_count = 1
    truncated = False

    def dfs_build(parent: TreeNode) -> None:
        nonlocal node_count, truncated
        start_idx = parent.index + 1
        for j in range(start_idx, len(seq)):
            if parent.value is None or (
                seq[j] > parent.value if strict else seq[j] >= parent.value
            ):
                if node_count >= max_nodes:
                    truncated = True
                    return
                child = TreeNode(value=seq[j], index=j, depth=parent.depth + 1)
                parent.children.append(child)
                node_count += 1
                dfs_build(child)

    dfs_build(root)
    return root, node_count, truncated


def find_all_lmis_from_tree(root: TreeNode) -> Tuple[int, List[List[float]]]:
    """Menelusuri tree dengan DFS untuk menemukan panjang maksimum dan semua LMIS."""
    max_len = 0
    results: List[List[float]] = []

    def dfs(node: TreeNode, path: List[float]) -> int:
        nonlocal max_len, results
        if not node.children:
            if len(path) > max_len:
                max_len = len(path)
                results = [list(path)]
            elif len(path) == max_len and max_len > 0:
                results.append(list(path))
            return len(path)

        best_child_depth = len(path)
        for child in node.children:
            path.append(child.value)  # type: ignore[arg-type]
            d = dfs(child, path)
            path.pop()
            if d > best_child_depth:
                best_child_depth = d
        return best_child_depth

    dfs(root, [])

    def mark_longest(node: TreeNode) -> int:
        if not node.children:
            node.is_on_lmis = node.depth == max_len and max_len > 0
            return node.depth
        best = node.depth
        on_lmis = False
        for child in node.children:
            d = mark_longest(child)
            if d == max_len and max_len > 0:
                on_lmis = True
            if d > best:
                best = d
        node.is_on_lmis = on_lmis
        return best

    mark_longest(root)
    return max_len, results


def lmis_dp(
    seq: List[float], strict: bool = True, max_paths: int = 200
) -> Tuple[int, List[int], List[List[float]]]:
    """
    Menyelesaikan LMIS dengan Dynamic Programming O(n^2).
    Mengembalikan (max_len, dp_table, all_lmis_paths).
    """
    n = len(seq)
    if n == 0:
        return 0, [], []

    dp = [1] * n
    parents: List[List[int]] = [[] for _ in range(n)]

    for i in range(n):
        for j in range(i):
            cond = seq[j] < seq[i] if strict else seq[j] <= seq[i]
            if cond:
                if dp[j] + 1 > dp[i]:
                    dp[i] = dp[j] + 1
                    parents[i] = [j]
                elif dp[j] + 1 == dp[i]:
                    parents[i].append(j)

    max_len = max(dp)
    all_paths: List[List[float]] = []

    def backtrack(idx: int, current: List[float]) -> None:
        if len(all_paths) >= max_paths:
            return
        if not parents[idx]:
            all_paths.append(list(reversed(current)))
            return
        for p in parents[idx]:
            current.append(seq[p])
            backtrack(p, current)
            current.pop()

    for i in range(n):
        if dp[i] == max_len:
            backtrack(i, [seq[i]])

    return max_len, dp, all_paths


def lmis_patience(seq: List[float], strict: bool = True) -> Tuple[int, List[float]]:
    """
    Menyelesaikan LMIS dengan Patience Sorting + Binary Search O(n log n).
    Mengembalikan (max_len, satu contoh LMIS).
    """
    if not seq:
        return 0, []

    tails: List[float] = []
    tail_indices: List[int] = []
    prev_index = [-1] * len(seq)

    for i, val in enumerate(seq):
        pos = (
            bisect.bisect_left(tails, val)
            if strict
            else bisect.bisect_right(tails, val)
        )
        if pos == len(tails):
            tails.append(val)
            tail_indices.append(i)
        else:
            tails[pos] = val
            tail_indices[pos] = i

        if pos > 0:
            prev_index[i] = tail_indices[pos - 1]

    res: List[float] = []
    curr = tail_indices[-1]
    while curr != -1:
        res.append(seq[curr])
        curr = prev_index[curr]
    res.reverse()
    return len(res), res


def format_num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else str(x)


def layout_tree(root: TreeNode, h_gap: float = 46.0, v_gap: float = 78.0, pad: float = 40.0) -> Tuple[float, float]:
    """Menghitung koordinat (x, y) setiap simpul pada tree untuk visualisasi GUI/SVG."""
    leaf_cursor = 0
    max_depth = 0

    def assign(node: TreeNode) -> None:
        nonlocal leaf_cursor, max_depth
        if node.depth > max_depth:
            max_depth = node.depth
        node.y = pad + node.depth * v_gap
        if not node.children:
            node.x = pad + leaf_cursor * h_gap
            leaf_cursor += 1
        else:
            for c in node.children:
                assign(c)
            node.x = (node.children[0].x + node.children[-1].x) / 2.0

    assign(root)
    width = max(640.0, pad * 2 + max(1, leaf_cursor - 1) * h_gap)
    height = max(260.0, pad * 2 + max_depth * v_gap)
    return width, height


def export_tree_svg(root: TreeNode, filename: str) -> None:
    """Mengekspor visualisasi LMIS Tree ke file SVG."""
    width, height = layout_tree(root)
    r = 17
    edges: List[str] = []
    nodes: List[str] = []

    def collect(node: TreeNode) -> None:
        for child in node.children:
            hl = node.is_on_lmis and child.is_on_lmis
            color = "#10b981" if hl else "#94a3b8"
            sw = 2.6 if hl else 1.3
            edges.append(
                f'<line x1="{node.x:.1f}" y1="{node.y:.1f}" x2="{child.x:.1f}" y2="{child.y:.1f}" stroke="{color}" stroke-width="{sw}"/>'
            )
            collect(child)

        is_root = node.value is None
        fill = "#1e293b" if is_root else ("#ecfdf5" if node.is_on_lmis else "#ffffff")
        stroke = "#0f172a" if is_root else ("#10b981" if node.is_on_lmis else "#475569")
        text_color = "#ffffff" if is_root else ("#065f46" if node.is_on_lmis else "#1e293b")
        label = "R" if is_root else format_num(node.value)  # type: ignore[arg-type]
        nodes.append(
            f'<circle cx="{node.x:.1f}" cy="{node.y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{2.4 if node.is_on_lmis else 1.4}"/>'
            f'<text x="{node.x:.1f}" y="{node.y + 4.5:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="{text_color}">{label}</text>'
        )

    collect(root)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(width)}" height="{int(height)}" viewBox="0 0 {int(width)} {int(height)}">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n'
        + "\n".join(edges)
        + "\n"
        + "\n".join(nodes)
        + "\n</svg>\n"
    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(svg)


def render_ascii_tree(root: TreeNode) -> str:
    """Menghasilkan representasi ASCII dari LMIS Tree."""
    lines = ["(ROOT)"]

    def walk(node: TreeNode, prefix: str) -> None:
        for i, child in enumerate(node.children):
            is_last = i == len(node.children) - 1
            connector = "└── " if is_last else "├── "
            marker = " *" if child.is_on_lmis else ""
            lines.append(f"{prefix}{connector}{format_num(child.value)}{marker}")  # type: ignore[arg-type]
            extension = "    " if is_last else "│   "
            walk(child, prefix + extension)

    walk(root, "")
    return "\n".join(lines)


def show_tree_gui(root: TreeNode, seq: List[float], max_len: int, paths: List[List[float]]) -> None:
    """Menampilkan visualisasi LMIS Tree menggunakan Tkinter GUI bawaan Python."""
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except ImportError:
        print("Tkinter tidak tersedia di environment ini. Gunakan output ASCII/SVG.")
        return

    width, height = layout_tree(root)
    win = tk.Tk()
    win.title("Praktikum 1 - Visualisasi LMIS Tree (Teori Graph)")
    win.geometry("1000x640")

    header = tk.Frame(win, bg="#0f172a", padx=12, pady=10)
    header.pack(fill=tk.X)
    tk.Label(
        header,
        text=f"LMIS Tree | Input: {[format_num(x) for x in seq]} | Panjang Maks: {max_len} ({len(paths)} solusi)",
        fg="#ffffff",
        bg="#0f172a",
        font=("Segoe UI", 10, "bold"),
    ).pack(side=tk.LEFT)

    def on_export() -> None:
        fname = filedialog.asksaveasfilename(
            defaultextension=".svg",
            filetypes=[("SVG Image", "*.svg")],
            initialfile="lmis_tree.svg",
        )
        if fname:
            export_tree_svg(root, fname)
            messagebox.showinfo("Berhasil", f"Tree disimpan ke:\n{fname}")

    tk.Button(header, text="Export SVG", command=on_export, bg="#10b981", fg="#ffffff", relief=tk.FLAT, padx=10).pack(
        side=tk.RIGHT
    )

    frame = tk.Frame(win)
    frame.pack(fill=tk.BOTH, expand=True)

    hbar = tk.Scrollbar(frame, orient=tk.HORIZONTAL)
    hbar.pack(side=tk.BOTTOM, fill=tk.X)
    vbar = tk.Scrollbar(frame, orient=tk.VERTICAL)
    vbar.pack(side=tk.RIGHT, fill=tk.Y)

    canvas = tk.Canvas(
        frame,
        bg="#ffffff",
        scrollregion=(0, 0, width, height),
        xscrollcommand=hbar.set,
        yscrollcommand=vbar.set,
    )
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    hbar.config(command=canvas.xview)
    vbar.config(command=canvas.yview)

    r = 17

    def draw_edges(node: TreeNode) -> None:
        for child in node.children:
            hl = node.is_on_lmis and child.is_on_lmis
            canvas.create_line(
                node.x,
                node.y,
                child.x,
                child.y,
                fill="#10b981" if hl else "#94a3b8",
                width=2.6 if hl else 1.3,
            )
            draw_edges(child)

    def draw_nodes(node: TreeNode) -> None:
        is_root = node.value is None
        fill = "#1e293b" if is_root else ("#ecfdf5" if node.is_on_lmis else "#ffffff")
        outline = "#0f172a" if is_root else ("#10b981" if node.is_on_lmis else "#475569")
        text_color = "#ffffff" if is_root else ("#065f46" if node.is_on_lmis else "#1e293b")
        label = "R" if is_root else format_num(node.value)  # type: ignore[arg-type]
        canvas.create_oval(
            node.x - r,
            node.y - r,
            node.x + r,
            node.y + r,
            fill=fill,
            outline=outline,
            width=2.4 if node.is_on_lmis else 1.4,
        )
        canvas.create_text(node.x, node.y, text=label, fill=text_color, font=("Segoe UI", 9, "bold"))
        for child in node.children:
            draw_nodes(child)

    draw_edges(root)
    draw_nodes(root)

    footer = tk.Label(
        win,
        text="Hijau = jalur Largest Monotonically Increasing Subsequence (LMIS) | Scroll untuk melihat keseluruhan tree",
        bg="#f1f5f9",
        fg="#334155",
        pady=6,
    )
    footer.pack(fill=tk.X)
    win.mainloop()


def parse_sequence(raw: str) -> List[float]:
    cleaned = raw.replace(",", " ").strip()
    if not cleaned:
        return []
    tokens = cleaned.split()
    return [int(t) if t.lstrip("+-").isdigit() else float(t) for t in tokens]


def run_analysis(
    seq: List[float],
    strict: bool = True,
    show_tree: bool = True,
    open_gui: bool = False,
) -> None:
    root, node_count, truncated = build_lmis_tree(seq, strict=strict)
    _, tree_paths = find_all_lmis_from_tree(root)
    dp_max_len, _, dp_paths = lmis_dp(seq, strict=strict)

    paths_to_show = tree_paths if not truncated else dp_paths
    seq_str = ", ".join(format_num(x) for x in seq)
    print(f"Input        : {seq_str}")
    print(f"Panjang LMIS : {dp_max_len} ({len(paths_to_show)} solusi)")
    for idx, p in enumerate(paths_to_show, 1):
        print(f"  {idx}. {' -> '.join(format_num(v) for v in p)}")

    if show_tree:
        print()
        if node_count <= 200:
            print("Tree (* = jalur LMIS terpanjang):")
            print(render_ascii_tree(root))
        else:
            print(f"Visualisasi ASCII Tree dilewati karena terlalu besar ({node_count} simpul).")

    if open_gui:
        show_tree_gui(root, seq, dp_max_len, paths_to_show)


def interactive_menu() -> None:
    while True:
        print("\n=== MENU PRAKTIKUM 1: LMIS ===")
        print("1. Jalankan contoh default dari Slide Hal. 3 (4, 1, 13, 7, 0, 2, 8, 11, 3)")
        print("2. Masukkan urutan bilangan sendiri")
        print("3. Buat urutan bilangan acak")
        print("0. Keluar")
        choice = input("Pilih menu [0-3]: ").strip()

        if choice == "0":
            print("Selesai.")
            break
        elif choice == "1":
            seq = list(DEFAULT_SEQUENCE)
        elif choice == "2":
            raw = input("Masukkan bilangan (pisahkan koma/spasi): ")
            try:
                seq = parse_sequence(raw)
                if not seq:
                    print("Input kosong, coba lagi.")
                    continue
            except ValueError:
                print("Format angka tidak valid.")
                continue
        elif choice == "3":
            try:
                n = int(input("Jumlah elemen (misal 8-12): ").strip())
                seq = [random.randint(0, 20) for _ in range(max(1, n))]
            except ValueError:
                print("Masukkan angka bulat yang valid.")
                continue
        else:
            print("Pilihan tidak valid.")
            continue

        mode = input("Mode: [1] Strictly Increasing (<)  [2] Non-Decreasing (<=) [default 1]: ").strip()
        strict = mode != "2"
        gui_ans = input("Buka jendela visualisasi Tree (GUI)? [Y/n]: ").strip().lower()
        open_gui = gui_ans != "n"
        run_analysis(seq, strict=strict, show_tree=True, open_gui=open_gui)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--menu" in args:
        interactive_menu()
    elif args:
        strict_mode = True
        gui_flag = False
        if "--non-decreasing" in args:
            strict_mode = False
            args.remove("--non-decreasing")
        if "--gui" in args:
            gui_flag = True
            args.remove("--gui")
        sequence = parse_sequence(" ".join(args))
        run_analysis(sequence if sequence else DEFAULT_SEQUENCE, strict=strict_mode, open_gui=gui_flag)
    else:
        # Langsung jalankan contoh default Slide Hal. 3 dan tampilkan hasil di terminal
        run_analysis(DEFAULT_SEQUENCE, strict=True, show_tree=True, open_gui=False)
