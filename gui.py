import os
import random
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from disk_scheduler import (
    fcfs,
    sstf,
    scan,
    c_scan,
    look,
    c_look,
    calculate_metrics,
)

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

ALGO_COLORS = {
    "FCFS": "#2563EB",
    "SSTF": "#059669",
    "SCAN": "#D97706",
    "C-SCAN": "#7C3AED",
    "LOOK": "#0891B2",
    "C-LOOK": "#E11D48",
}


class DiskSchedulerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Disk Zamanlama Algoritmaları Simülatörü — İsmail Enes Ertaş")
        self.geometry("1260x760")
        self.minsize(1080, 680)
        self.configure(fg_color="#F1F5F9")

        self.fig_paths = None
        self.fig_bar = None
        self.current_scenario = "Klasik_Ornek"

        self._build_ui()
        self._load_preset("Klasik Ders Kitabı (Silberschatz)")
        self.run_simulation()

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ==========================================
        # SOL PANEL (KONTROLLER)
        # ==========================================
        sidebar = ctk.CTkFrame(
            self,
            width=300,
            corner_radius=16,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#E2E8F0",
        )
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(16, 8), pady=16)
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="Disk Zamanlama",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#0F172A",
        ).pack(anchor="w", padx=20, pady=(20, 2))

        ctk.CTkLabel(
            sidebar,
            text="Simülasyon Parametreleri",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#64748B",
        ).pack(anchor="w", padx=20, pady=(0, 16))

        # Hazır senaryo
        ctk.CTkLabel(sidebar, text="Hazır Senaryo", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").pack(anchor="w", padx=20)
        self.preset_menu = ctk.CTkOptionMenu(
            sidebar,
            values=[
                "Klasik Ders Kitabı (Silberschatz)",
                "Rastgele Yoğun Yük (25 İstek)",
                "Uç Kümeleme (Starvation)",
            ],
            command=self._on_preset_change,
            fg_color="#F8FAFC",
            button_color="#2563EB",
            button_hover_color="#1D4ED8",
            text_color="#0F172A",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color="#0F172A",
            height=34,
        )
        self.preset_menu.pack(fill="x", padx=20, pady=(4, 14))

        # Disk boyutu & Başlangıç kafası yan yana
        num_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        num_row.pack(fill="x", padx=20, pady=(0, 12))
        num_row.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(num_row, text="Disk Boyutu", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(num_row, text="Başlangıç Kafası", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").grid(row=0, column=1, sticky="w", padx=(10, 0))

        self.disk_size_entry = ctk.CTkEntry(num_row, height=34, fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A")
        self.disk_size_entry.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        self.head_entry = ctk.CTkEntry(num_row, height=34, fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A")
        self.head_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(4, 0))

        # Hareket yönü
        ctk.CTkLabel(sidebar, text="Başlangıç Yönü", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").pack(anchor="w", padx=20)
        self.direction_seg = ctk.CTkSegmentedButton(
            sidebar,
            values=["Sağa (Artan)", "Sola (Azalan)"],
            selected_color="#2563EB",
            selected_hover_color="#1D4ED8",
            unselected_color="#E2E8F0",
            unselected_hover_color="#CBD5E1",
            text_color="#0F172A",
            height=34,
        )
        self.direction_seg.set("Sağa (Artan)")
        self.direction_seg.pack(fill="x", padx=20, pady=(4, 14))

        # İstek kuyruğu
        ctk.CTkLabel(sidebar, text="İstek Kuyruğu (boşluk veya virgülle)", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").pack(anchor="w", padx=20)
        self.queue_box = ctk.CTkTextbox(
            sidebar,
            height=105,
            fg_color="#F8FAFC",
            border_width=1,
            border_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(family="Consolas", size=12),
        )
        self.queue_box.pack(fill="x", padx=20, pady=(4, 18))

        # Aksiyon butonları
        ctk.CTkButton(
            sidebar,
            text="Simülasyonu Çalıştır",
            command=self.run_simulation,
            height=40,
            corner_radius=10,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkButton(
            sidebar,
            text="Rastgele 15 İstek Üret",
            command=self.generate_random_queue,
            height=36,
            corner_radius=10,
            fg_color="#F1F5F9",
            hover_color="#E2E8F0",
            text_color="#1E293B",
            border_width=1,
            border_color="#CBD5E1",
        ).pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkButton(
            sidebar,
            text="Grafikleri PNG Kaydet",
            command=self.save_charts,
            height=36,
            corner_radius=10,
            fg_color="#F1F5F9",
            hover_color="#E2E8F0",
            text_color="#1E293B",
            border_width=1,
            border_color="#CBD5E1",
        ).pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            sidebar,
            text="İşletim Sistemleri Proje Ödevi\nİsmail Enes Ertaş",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
            justify="center",
        ).pack(side="bottom", pady=16)

        # ==========================================
        # SAĞ PANEL (ÖZET KARTLAR + SEKMELER)
        # ==========================================
        main_area = ctk.CTkFrame(self, fg_color="transparent")
        main_area.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=16)
        main_area.grid_rowconfigure(1, weight=1)
        main_area.grid_columnconfigure(0, weight=1)

        # Üst KPI Kartları
        cards_frame = ctk.CTkFrame(main_area, fg_color="transparent")
        cards_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.card_best = self._create_metric_card(cards_frame, "EN VERİMLİ ALGORİTMA", 0, "#059669")
        self.card_gain = self._create_metric_card(cards_frame, "FCFS'YE GÖRE TASARRUF", 1, "#2563EB")
        self.card_avg = self._create_metric_card(cards_frame, "EN DÜŞÜK ORT. ARAMA", 2, "#7C3AED")

        # Sekmeler
        self.tabview = ctk.CTkTabview(
            main_area,
            corner_radius=16,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#E2E8F0",
            segmented_button_fg_color="#E2E8F0",
            segmented_button_selected_color="#2563EB",
            segmented_button_selected_hover_color="#1D4ED8",
            segmented_button_unselected_color="#E2E8F0",
            segmented_button_unselected_hover_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.tabview.grid(row=1, column=0, sticky="nsew")

        self.tab_paths = self.tabview.add("Kafa Hareket Yolları")
        self.tab_bar = self.tabview.add("Karşılaştırma Grafiği")
        self.tab_table = self.tabview.add("Özet Tablo")

        self._build_table()

    def _create_metric_card(self, parent, title: str, col: int, accent: str):
        card = ctk.CTkFrame(
            parent,
            corner_radius=14,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#E2E8F0",
        )
        pad_left = 0 if col == 0 else 6
        pad_right = 0 if col == 2 else 6
        card.grid(row=0, column=col, sticky="ew", padx=(pad_left, pad_right))

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#64748B",
        ).pack(anchor="w", padx=16, pady=(12, 2))

        val_label = ctk.CTkLabel(
            card,
            text="-",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=accent,
        )
        val_label.pack(anchor="w", padx=16)

        sub_label = ctk.CTkLabel(
            card,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#64748B",
        )
        sub_label.pack(anchor="w", padx=16, pady=(0, 12))

        return val_label, sub_label

    def _build_table(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Clean.Treeview",
            background="#FFFFFF",
            foreground="#0F172A",
            fieldbackground="#FFFFFF",
            rowheight=38,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "Clean.Treeview.Heading",
            background="#F8FAFC",
            foreground="#334155",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 10),
        )
        style.map("Clean.Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#0F172A")])

        table_container = ctk.CTkFrame(self.tab_table, fg_color="transparent")
        table_container.pack(fill="both", expand=True, padx=12, pady=12)

        columns = ("algo", "total", "avg", "diff", "sequence")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", style="Clean.Treeview")

        self.tree.heading("algo", text="Algoritma")
        self.tree.heading("total", text="Toplam Hareket")
        self.tree.heading("avg", text="Ort. Arama")
        self.tree.heading("diff", text="FCFS'ye Göre")
        self.tree.heading("sequence", text="Ziyaret Sırası")

        self.tree.column("algo", width=95, anchor="center")
        self.tree.column("total", width=125, anchor="center")
        self.tree.column("avg", width=110, anchor="center")
        self.tree.column("diff", width=110, anchor="center")
        self.tree.column("sequence", width=440, anchor="w")

        x_scroll = ttk.Scrollbar(table_container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=x_scroll.set)

        self.tree.pack(fill="both", expand=True)
        x_scroll.pack(fill="x", pady=(6, 0))

        self.tree.tag_configure("best", background="#ECFDF5", font=("Segoe UI", 10, "bold"))

    def _on_preset_change(self, choice: str):
        self._load_preset(choice)
        self.run_simulation()

    def _load_preset(self, name: str):
        self.preset_menu.set(name)
        if "Klasik" in name:
            self.current_scenario = "Klasik_Ornek"
            disk_size, head, direction = 200, 53, "Sağa (Artan)"
            reqs = [98, 183, 37, 122, 14, 124, 65, 67]
        elif "Rastgele" in name:
            self.current_scenario = "Rastgele_Yogun_Yuk"
            disk_size, head, direction = 200, 100, "Sağa (Artan)"
            rng = random.Random(42)
            reqs = [rng.randint(0, 199) for _ in range(25)]
        else:
            self.current_scenario = "Uc_Kumeleme_Starvation"
            disk_size, head, direction = 200, 50, "Sağa (Artan)"
            reqs = [52, 48, 51, 49, 190, 53, 47, 50, 5, 54, 46]

        self.disk_size_entry.delete(0, tk.END)
        self.disk_size_entry.insert(0, str(disk_size))
        self.head_entry.delete(0, tk.END)
        self.head_entry.insert(0, str(head))
        self.direction_seg.set(direction)

        self.queue_box.delete("1.0", tk.END)
        self.queue_box.insert("1.0", " ".join(map(str, reqs)))

    def generate_random_queue(self):
        try:
            disk_size = int(self.disk_size_entry.get().strip())
            if disk_size < 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Hata", "Disk boyutu en az 10 olan bir tam sayı olmalıdır.")
            return

        reqs = [random.randint(0, disk_size - 1) for _ in range(15)]
        self.current_scenario = "Rastgele_Ozel"
        self.queue_box.delete("1.0", tk.END)
        self.queue_box.insert("1.0", " ".join(map(str, reqs)))
        self.run_simulation()

    def _parse_inputs(self):
        try:
            disk_size = int(self.disk_size_entry.get().strip())
            head = int(self.head_entry.get().strip())
        except ValueError:
            raise ValueError("Disk boyutu ve başlangıç kafası tam sayı olmalıdır.")

        if disk_size < 2:
            raise ValueError("Disk boyutu en az 2 olmalıdır.")
        if not (0 <= head < disk_size):
            raise ValueError(f"Başlangıç kafası 0 ile {disk_size - 1} arasında olmalıdır.")

        raw = self.queue_box.get("1.0", tk.END).replace(",", " ").split()
        if not raw:
            raise ValueError("İstek kuyruğu boş olamaz.")

        try:
            requests = [int(x) for x in raw]
        except ValueError:
            raise ValueError("İstek kuyruğunda yalnızca tam sayılar bulunmalıdır.")

        invalid = [r for r in requests if not (0 <= r < disk_size)]
        if invalid:
            raise ValueError(f"Disk aralığı dışındaki silindirler: {invalid}")

        direction = "right" if self.direction_seg.get().startswith("Sağa") else "left"
        return disk_size, head, direction, requests

    def run_simulation(self):
        try:
            disk_size, head, direction, requests = self._parse_inputs()
        except ValueError as err:
            messagebox.showerror("Giriş Hatası", str(err))
            return

        sequences = {
            "FCFS": fcfs(requests, head),
            "SSTF": sstf(requests, head),
            "SCAN": scan(requests, head, disk_size, direction),
            "C-SCAN": c_scan(requests, head, disk_size, direction),
            "LOOK": look(requests, head, direction),
            "C-LOOK": c_look(requests, head, direction),
        }

        results = {}
        for name, seq in sequences.items():
            total, avg = calculate_metrics(seq, len(requests))
            results[name] = {"sequence": seq, "total": total, "avg": avg}

        best_algo = min(results, key=lambda k: results[k]["total"])
        fcfs_total = results["FCFS"]["total"]
        best_total = results[best_algo]["total"]
        savings = ((fcfs_total - best_total) / fcfs_total * 100) if fcfs_total > 0 else 0.0

        # Kartları güncelle
        self.card_best[0].configure(text=best_algo)
        self.card_best[1].configure(text=f"{best_total} silindir toplam hareket")

        self.card_gain[0].configure(text=f"%{savings:.1f}")
        self.card_gain[1].configure(text=f"{fcfs_total - best_total} silindir daha az hareket")

        self.card_avg[0].configure(text=f"{results[best_algo]['avg']:.2f}")
        self.card_avg[1].configure(text=f"silindir / istek ({len(requests)} istek)")

        # Tabloyu güncelle
        for row in self.tree.get_children():
            self.tree.delete(row)

        for name, data in results.items():
            diff_pct = ((data["total"] - fcfs_total) / fcfs_total * 100) if fcfs_total > 0 else 0.0
            diff_str = "Referans" if name == "FCFS" else f"{diff_pct:+.1f}%"
            seq_str = " → ".join(map(str, data["sequence"]))
            tag = ("best",) if name == best_algo else ()
            self.tree.insert(
                "",
                tk.END,
                values=(name, f"{data['total']} silindir", f"{data['avg']:.2f}", diff_str, seq_str),
                tags=tag,
            )

        # Matplotlib grafiklerini çiz
        self._render_seek_paths(results, disk_size)
        self._render_bar_chart(results)

    def _clear_tab(self, tab):
        for w in tab.winfo_children():
            w.destroy()

    def _render_seek_paths(self, results, disk_size):
        self._clear_tab(self.tab_paths)

        fig = Figure(figsize=(9.2, 5.4), dpi=100, facecolor="#FFFFFF")
        axes = fig.subplots(2, 3)

        for ax, (name, data) in zip(axes.flat, results.items()):
            seq = data["sequence"]
            steps = list(range(len(seq)))
            color = ALGO_COLORS[name]

            ax.set_facecolor("#F8FAFC")
            ax.plot(seq, steps, marker="o", linewidth=2.0, markersize=4.5, color=color, markeredgecolor="#FFFFFF", markeredgewidth=0.8)
            ax.invert_yaxis()
            ax.set_xlim(0, disk_size - 1)
            ax.set_title(f"{name}  ({data['total']} silindir)", fontsize=10, fontweight="bold", color="#0F172A", pad=8)
            ax.set_xlabel("Silindir", fontsize=8.5, color="#475569")
            ax.set_ylabel("Adım", fontsize=8.5, color="#475569")
            ax.tick_params(labelsize=8, colors="#475569")
            ax.grid(True, linestyle="--", linewidth=0.7, color="#CBD5E1", alpha=0.8)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#CBD5E1")
            ax.spines["bottom"].set_color("#CBD5E1")

        fig.tight_layout(pad=1.8)
        self.fig_paths = fig

        canvas = FigureCanvasTkAgg(fig, master=self.tab_paths)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

    def _render_bar_chart(self, results):
        self._clear_tab(self.tab_bar)

        fig = Figure(figsize=(8.6, 5.2), dpi=100, facecolor="#FFFFFF")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#F8FAFC")

        names = list(results.keys())
        totals = [results[n]["total"] for n in names]
        colors = [ALGO_COLORS[n] for n in names]

        bars = ax.bar(names, totals, color=colors, width=0.55, edgecolor="none", zorder=3)
        ax.set_title("Toplam Kafa Hareketi Karşılaştırması (Düşük olan daha verimlidir)", fontsize=12, fontweight="bold", color="#0F172A", pad=14)
        ax.set_ylabel("Toplam Kafa Hareketi (Silindir)", fontsize=10, color="#475569")
        ax.tick_params(labelsize=10, colors="#334155")
        ax.grid(axis="y", linestyle="--", linewidth=0.8, color="#CBD5E1", alpha=0.8, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")

        max_val = max(totals) if totals else 1
        ax.set_ylim(0, max_val * 1.16)

        for bar, name in zip(bars, names):
            yval = bar.get_height()
            avg_val = results[name]["avg"]
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                yval + max_val * 0.02,
                f"{int(yval)}\n(ort: {avg_val:.1f})",
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color="#1E293B",
            )

        fig.tight_layout(pad=1.8)
        self.fig_bar = fig

        canvas = FigureCanvasTkAgg(fig, master=self.tab_bar)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def save_charts(self):
        if not self.fig_paths or not self.fig_bar:
            return
        os.makedirs("outputs", exist_ok=True)
        base = self.current_scenario.lower()
        p1 = os.path.join("outputs", f"{base}_seek_paths.png")
        p2 = os.path.join("outputs", f"{base}_comparison.png")
        self.fig_paths.savefig(p1, dpi=150, facecolor="#FFFFFF")
        self.fig_bar.savefig(p2, dpi=150, facecolor="#FFFFFF")
        messagebox.showinfo("Kaydedildi", f"Grafikler yüksek çözünürlükte kaydedildi:\n• {p1}\n• {p2}")


if __name__ == "__main__":
    app = DiskSchedulerApp()
    app.mainloop()