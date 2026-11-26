import os
import random
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt


# ==========================================
# 1. DİSK ZAMANLAMA ALGORİTMALARI
# ==========================================

def fcfs(requests: List[int], head: int) -> List[int]:
    """First-Come, First-Served: İstekleri geliş sırasına göre işler."""
    return [head] + requests


def sstf(requests: List[int], head: int) -> List[int]:
    """Shortest Seek Time First: Her adımda kafaya en yakın silindiri seçer."""
    remaining = requests.copy()
    sequence = [head]
    current = head

    while remaining:
        closest = min(remaining, key=lambda x: abs(x - current))
        sequence.append(closest)
        current = closest
        remaining.remove(closest)

    return sequence


def scan(requests: List[int], head: int, disk_size: int, direction: str) -> List[int]:
    """SCAN (Asansör): Mevcut yönde disk ucuna kadar gider, sonra yön değiştirir."""
    left = sorted([r for r in requests if r < head], reverse=True)
    right = sorted([r for r in requests if r >= head])
    sequence = [head]

    if direction == "right":
        sequence.extend(right)
        if left:
            if sequence[-1] != disk_size - 1:
                sequence.append(disk_size - 1)
            sequence.extend(left)
    else:
        sequence.extend(left)
        if right:
            if sequence[-1] != 0:
                sequence.append(0)
            sequence.extend(right)

    return sequence


def c_scan(requests: List[int], head: int, disk_size: int, direction: str) -> List[int]:
    """
    C-SCAN (Circular SCAN): Tek yönde hizmet verir.
    Disk ucuna ulaşınca diğer uca döner ve aynı yönde devam eder.
    Not: Başa dönüş (jump) hareketi toplam kafa hareketine dahil edilir.
    """
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    sequence = [head]

    if direction == "right":
        sequence.extend(right)
        if left:
            if sequence[-1] != disk_size - 1:
                sequence.append(disk_size - 1)
            sequence.append(0)
            sequence.extend(left)
    else:
        sequence.extend(reversed(left))
        if right:
            if sequence[-1] != 0:
                sequence.append(0)
            sequence.append(disk_size - 1)
            sequence.extend(reversed(right))

    return sequence


def look(requests: List[int], head: int, direction: str) -> List[int]:
    """LOOK: SCAN gibidir ancak disk ucuna değil, o yöndeki son isteğe kadar gider."""
    left = sorted([r for r in requests if r < head], reverse=True)
    right = sorted([r for r in requests if r >= head])
    sequence = [head]

    if direction == "right":
        sequence.extend(right)
        sequence.extend(left)
    else:
        sequence.extend(left)
        sequence.extend(right)

    return sequence


def c_look(requests: List[int], head: int, direction: str) -> List[int]:
    """C-LOOK: C-SCAN'in disk uçlarına gereksiz gitmeyen optimize versiyonudur."""
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    sequence = [head]

    if direction == "right":
        sequence.extend(right)
        sequence.extend(left)
    else:
        sequence.extend(reversed(left))
        sequence.extend(reversed(right))

    return sequence


# ==========================================
# 2. METRİK HESAPLAMA VE GÖRSELLEŞTİRME
# ==========================================

def calculate_metrics(sequence: List[int], num_requests: int) -> Tuple[int, float]:
    """Toplam kafa hareketi ve istek başına ortalama arama mesafesini hesaplar."""
    total_movement = sum(abs(sequence[i + 1] - sequence[i]) for i in range(len(sequence) - 1))
    avg_seek = total_movement / num_requests if num_requests > 0 else 0.0
    return total_movement, avg_seek


def plot_results(results: Dict[str, dict], disk_size: int, scenario_name: str, output_dir: str = "outputs"):
    """Kafa hareket yollarını (2x3 grid) ve toplam hareket karşılaştırmasını (bar chart) kaydeder."""
    os.makedirs(output_dir, exist_ok=True)
    safe_name = scenario_name.lower().replace(" ", "_")

    # 1. Kafa Hareket Yolları (Seek Path)
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle(f"Disk Kafa Hareket Yolları — {scenario_name}", fontsize=15, fontweight="bold")

    for ax, (name, data) in zip(axes.flat, results.items()):
        seq = data["sequence"]
        steps = list(range(len(seq)))
        ax.plot(seq, steps, marker="o", linewidth=2, markersize=5, color="#1f77b4")
        ax.invert_yaxis()  # Zaman yukarıdan aşağıya akar
        ax.set_xlim(0, disk_size - 1)
        ax.set_title(f"{name} (Toplam: {data['total']} silindir)", fontsize=11, fontweight="bold")
        ax.set_xlabel("Silindir Numarası")
        ax.set_ylabel("Adım")
        ax.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    path_file = os.path.join(output_dir, f"{safe_name}_seek_paths.png")
    plt.savefig(path_file, dpi=150)
    plt.close()

    # 2. Toplam Kafa Hareketi Karşılaştırma Grafiği (Bar Chart)
    names = list(results.keys())
    totals = [results[n]["total"] for n in names]
    colors = ["#4c72b0", "#55a868", "#c44e52", "#8172b3", "#ccb974", "#64b5cd"]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(names, totals, color=colors, edgecolor="black", alpha=0.85)
    plt.title(f"Toplam Kafa Hareketi Karşılaştırması — {scenario_name}", fontsize=13, fontweight="bold")
    plt.ylabel("Toplam Kafa Hareketi (Silindir)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, yval + max(totals) * 0.015,
                 f"{int(yval)}", ha="center", va="bottom", fontweight="bold")

    bar_file = os.path.join(output_dir, f"{safe_name}_comparison.png")
    plt.savefig(bar_file, dpi=150)
    plt.close()

    print(f"\n[BİLGİ] Grafikler kaydedildi:\n  - {path_file}\n  - {bar_file}")


# ==========================================
# 3. SİMÜLASYON ÇALIŞTIRICI VE MENÜ
# ==========================================

def run_simulation(requests: List[int], head: int, disk_size: int, direction: str, scenario_name: str):
    algorithms = {
        "FCFS": fcfs(requests, head),
        "SSTF": sstf(requests, head),
        "SCAN": scan(requests, head, disk_size, direction),
        "C-SCAN": c_scan(requests, head, disk_size, direction),
        "LOOK": look(requests, head, direction),
        "C-LOOK": c_look(requests, head, direction),
    }

    results = {}
    print("\n" + "=" * 72)
    print(f"SENARYO: {scenario_name}")
    print(f"Disk Boyutu: 0-{disk_size - 1} | Başlangıç Kafası: {head} | Yön: {direction}")
    print(f"İstek Kuyruğu ({len(requests)} adet): {requests}")
    print("=" * 72)
    print(f"{'Algoritma':<12} | {'Toplam Hareket':<16} | {'Ort. Arama':<12} | Ziyaret Sırası (İlk 10)")
    print("-" * 72)

    for name, seq in algorithms.items():
        total, avg = calculate_metrics(seq, len(requests))
        results[name] = {"sequence": seq, "total": total, "avg": avg}
        preview = " -> ".join(map(str, seq[:10])) + (" -> ..." if len(seq) > 10 else "")
        print(f"{name:<12} | {total:<16} | {avg:<12.2f} | {preview}")

    best_algo = min(results, key=lambda k: results[k]["total"])
    print("-" * 72)
    print(f"En Düşük Kafa Hareketi: {best_algo} ({results[best_algo]['total']} silindir)")

    plot_results(results, disk_size, scenario_name)


def main():
    print("=== DİSK ZAMANLAMA ALGORİTMALARI SİMÜLATÖRÜ ===")
    print("1. Klasik Ders Kitabı Senaryosu (Silberschatz: 0-199, Kafa=53)")
    print("2. Rastgele Yoğun Yük Senaryosu (25 İstek, 0-199)")
    print("3. Uç Kümeleme / Starvation Senaryosu (SSTF etkisini görmek için)")
    print("4. Özel Girdi (Kendi değerlerini gir)")

    choice = input("\nSenaryo seçiniz (1-4): ").strip()

    if choice == "1":
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        run_simulation(requests, head=53, disk_size=200, direction="right", scenario_name="Klasik_Ornek")

    elif choice == "2":
        random.seed(42)  # Tekrarlanabilir sonuçlar için sabit seed
        requests = [random.randint(0, 199) for _ in range(25)]
        run_simulation(requests, head=100, disk_size=200, direction="right", scenario_name="Rastgele_Yogun_Yuk")

    elif choice == "3":
        # Kafa 50'de başlar; 45-55 arası yoğun istek varken 190 ve 5 uçlarda bekler
        requests = [52, 48, 51, 49, 190, 53, 47, 50, 5, 54, 46]
        run_simulation(requests, head=50, disk_size=200, direction="right", scenario_name="Uc_Kumeleme_Starvation")

    elif choice == "4":
        try:
            disk_size = int(input("Disk boyutu (örn. 200): "))
            head = int(input(f"Başlangıç kafa pozisyonu (0-{disk_size - 1}): "))
            direction = input("Başlangıç yönü (right/left): ").strip().lower()
            if direction not in ("right", "left"):
                direction = "right"
            raw_reqs = input("İstek kuyruğu (boşlukla ayırın, örn. 98 183 37 122): ")
            requests = [int(x) for x in raw_reqs.split() if 0 <= int(x) < disk_size]
            if not requests:
                print("Geçerli istek girilmedi.")
                return
            run_simulation(requests, head, disk_size, direction, scenario_name="Ozel_Senaryo")
        except ValueError:
            print("Hatalı sayısal giriş yaptınız.")
    else:
        print("Geçersiz seçim.")


if __name__ == "__main__":
    main()