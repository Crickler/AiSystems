import json
import os
import random
import tkinter as tk
from operator import mul
from tkinter import messagebox, ttk


CLASSES = ["2", "3", "4", "5", "7"]
GRID_SIZE = 10
SIZE = GRID_SIZE * GRID_SIZE
NOISE_LEVELS = [10, 20, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100]

DATASET_FILE = "Lr5.json"
WEIGHTS_FILE = "Lr5.json"

IDEAL = {
    "2": [
        """
        ..........
        ..######..
        .##....##.
        .......##.
        ......##..
        ....##....
        ...##.....
        ..##......
        .########.
        ..........
        """,
        """
        .######...
        ########..
        ##....###.
        ......###.
        .....###..
        ...###....
        ..###.....
        .###......
        ########..
        ########..
        """,
        """
        ...#####..
        ...#...#..
        .......#..
        .......#..
        ...#####..
        ...#......
        ...#......
        ...#......
        ...#####..
        ..........
        """,
    ],
    "3": [
        """
        ..........
        ..######..
        .......##.
        .......##.
        ...#####..
        .......##.
        .......##.
        .......##.
        ..######..
        ..........
        """,
        """
        #########.
        #########.
        .......##.
        .....##...
        ....####..
        .......##.
        ........##
        ##......##
        #########.
        .######...
        """,
        """
        .#####....
        .....#....
        .....#....
        .....#....
        .#####....
        .....#....
        .....#....
        .....#....
        .#####....
        ..........
        """,
    ],
    "4": [
        """
        ......##..
        .....###..
        ....#.##..
        ...#..##..
        ..#...##..
        .#....##..
        .########.
        ......##..
        ......##..
        ..........
        """,
        """
        .##....##.
        .##....##.
        .##....##.
        .##....##.
        .########.
        .########.
        .......##.
        .......##.
        .......##.
        .......##.
        """,
        """
        ..........
        ..#...#...
        ..#...#...
        ..#...#...
        ..#...#...
        ..#####...
        ......#...
        ......#...
        ......#...
        ......#...
        """,
    ],
    "5": [
        """
        ..........
        .########.
        .##.......
        .##.......
        .######...
        .......##.
        .......##.
        .##....##.
        ..######..
        ..........
        """,
        """
        ########..
        ########..
        ##........
        ##........
        #######...
        ########..
        ......##..
        ......##..
        ########..
        #######...
        """,
        """
        ...######.
        ...#......
        ...#......
        ...#......
        ...######.
        ........#.
        ........#.
        ........#.
        ...######.
        ..........
        """,
    ],
    "7": [
        """
        ..........
        .########.
        .......##.
        ......##..
        .....##...
        ....##....
        ...##.....
        ...##.....
        ...##.....
        ..........
        """,
        """
        ##########
        ##########
        ........##
        .......##.
        ......##..
        .....##...
        ....##....
        ...##.....
        ..##......
        .##.......
        """,
        """
        ..#####...
        ......#...
        ......#...
        .....#....
        ...####...
        ....#.....
        ...#......
        ...#......
        ...#......
        ..........
        """,
    ],
}


def ideal_dataset():
    dataset = []
    for label in CLASSES:
        for image in IDEAL[label]:
            pattern = [1 if ch == "#" else -1 for ch in "".join(image.split())]
            dataset.append({"label": label, "pattern": pattern})
    return dataset


def dot_product(v1, v2):
    return sum(map(mul, v1, v2))


def add_noise(pattern, percent, rng=random):
    noisy = pattern[:]
    for i in rng.sample(range(SIZE), round(SIZE * percent / 100)):
        noisy[i] = -noisy[i]
    return noisy


def similarity(a, b):
    return 100 * sum(x == y for x, y in zip(a, b)) / SIZE


def class_similarities(state, dataset):
    return [
        max(
            (similarity(state, item["pattern"]) for item in dataset if item["label"] == label),
            default=0.0,
        )
        for label in CLASSES
    ]


class HopfieldNetwork:
    def __init__(self):
        self.W = [[0.0] * SIZE for _ in range(SIZE)]

    def train(self, patterns, epochs=50):
        # Базова ініціалізація за правилом Хебба + ітеративна корекція,
        # щоб усунути хибний атрактор ("спотворену трійку") на схожих образах
        W = [[0.0] * SIZE for _ in range(SIZE)]
        for v in patterns:
            for i in range(SIZE):
                for j in range(SIZE):
                    if i != j:
                        W[i][j] += (v[i] * v[j]) / SIZE

        for _ in range(epochs):
            for x in patterns:
                diff = [x[i] - dot_product(W[i], x) for i in range(SIZE)]
                for i in range(SIZE):
                    for j in range(i + 1, SIZE):
                        delta = (diff[i] * x[j] + diff[j] * x[i]) / (2 * SIZE)
                        W[i][j] += delta
                        W[j][i] += delta

        self.W = W

    def recall(self, pattern, rng=random, max_sweeps=100):
        state = pattern[:]
        order = list(range(SIZE))
        for _ in range(max_sweeps):
            rng.shuffle(order)
            changed = False
            for i in order:
                s = dot_product(self.W[i], state)
                value = 1 if s > 1e-9 else -1 if s < -1e-9 else state[i]
                if value != state[i]:
                    state[i] = value
                    changed = True
            if not changed:
                break
        return state


def app_path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


def write_json(filename, data):
    temp_name = filename + ".tmp"
    with open(temp_name, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(temp_name, filename)


def load_dataset(filename):
    if not os.path.exists(filename):
        return ideal_dataset()
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)
    try:
        valid = isinstance(data, list) and all(
            item["label"] in CLASSES
            and len(item["pattern"]) == SIZE
            and set(item["pattern"]) <= {-1, 1}
            for item in data
        )
    except (KeyError, TypeError):
        valid = False
    if not valid:
        raise ValueError(f"{filename}: неправильний формат вибірки")
    return data


class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Мережа Хопфілда: цифри 2, 3, 4, 5, 7")
        self.root.resizable(False, False)

        self.dataset_path = app_path(DATASET_FILE)
        self.weights_path = app_path(WEIGHTS_FILE)
        self.network = HopfieldNetwork()
        self.grid_data = [-1] * SIZE

        try:
            self.dataset = load_dataset(self.dataset_path)
        except (OSError, ValueError) as e:
            self.dataset = ideal_dataset()
            messagebox.showwarning(
                "Помилка завантаження", f"{e}\nЗавантажено ідеальні образи."
            )

        self.build_interface()
        if self.load_weights():
            self.is_trained = True
            self.status_lbl.config(text="Статус: Ваги завантажено з файлу")
        else:
            self.train(show_message=False)

    def load_weights(self):
        try:
            with open(self.weights_path, "r", encoding="utf-8") as f:
                W = json.load(f)
            if len(W) != SIZE or any(len(row) != SIZE for row in W):
                return False
        except (OSError, ValueError, TypeError):
            return False
        self.network.W = W
        return True

    def create_grid_canvas(self, parent, title):
        box = ttk.LabelFrame(parent, text=title)
        box.pack(side=tk.LEFT, padx=5)
        side = GRID_SIZE * self.cell_size
        canvas = tk.Canvas(
            box,
            width=side,
            height=side,
            bg="white",
            highlightthickness=1,
            highlightbackground="gray",
        )
        canvas.pack(padx=6, pady=6)
        rects = []
        for i in range(SIZE):
            r, c = divmod(i, GRID_SIZE)
            x, y = c * self.cell_size, r * self.cell_size
            rects.append(
                canvas.create_rectangle(
                    x,
                    y,
                    x + self.cell_size,
                    y + self.cell_size,
                    fill="white",
                    outline="#d0d0d0",
                )
            )
        return canvas, rects

    def build_interface(self):
        frame = ttk.LabelFrame(self.root, text=" Панель малювання та розпізнавання (10x10) ")
        frame.pack(padx=15, pady=15)

        self.cell_size = 30
        canvases_frame = ttk.Frame(frame)
        canvases_frame.pack(padx=10, pady=8)

        # Ліве полотно — вхідний малюнок користувача (не перезаписується при розпізнаванні)
        self.canvas, self.rects = self.create_grid_canvas(
            canvases_frame, " Вхідне полотно "
        )
        # Праве полотно — результат відновлення мережею
        self.recalled_canvas, self.recalled_rects = self.create_grid_canvas(
            canvases_frame, " Відновлений образ "
        )

        self.canvas.bind("<Button-1>", self.paint)
        self.canvas.bind("<B1-Motion>", self.paint)
        is_mac = self.root.tk.call("tk", "windowingsystem") == "aqua"
        for button in ((2, 3) if is_mac else (3,)):
            self.canvas.bind(f"<Button-{button}>", self.erase)
            self.canvas.bind(f"<B{button}-Motion>", self.erase)

        self.status_lbl = ttk.Label(
            frame, font=("Arial", 10, "bold"), foreground="black"
        )
        self.status_lbl.pack(padx=10, pady=(0, 5))

        ttk.Label(
            frame, text="ЛКМ - малювати, ПКМ - стирати", foreground="gray"
        ).pack(padx=10)

        results_frame = ttk.LabelFrame(frame, text=" Подібність (%) ")
        results_frame.pack(fill=tk.X, padx=10, pady=5)
        self.result_vars = []
        for column, digit in enumerate(CLASSES):
            results_frame.columnconfigure(column, weight=1)
            ttk.Label(results_frame, text=digit).grid(row=0, column=column)
            var = tk.StringVar(value="0.00")
            ttk.Entry(
                results_frame,
                textvariable=var,
                state="readonly",
                width=6,
                justify="center",
            ).grid(row=1, column=column, padx=3, pady=(0, 5))
            self.result_vars.append(var)

        self.class_var = tk.StringVar(value=CLASSES[0])
        self.add_row(
            frame, "Цифра:", self.class_var, CLASSES, "Показати ідеал", self.show_ideal
        )
        self.noise_var = tk.StringVar(value=str(NOISE_LEVELS[0]))
        self.add_row(
            frame, "Шум, %:", self.noise_var, NOISE_LEVELS, "Зашумити", self.noise_canvas
        )

        self.add_button(frame, "Очистити полотно", self.clear_canvas)
        self.add_button(frame, "Зберегти у вибірку", self.save_pattern)
        self.add_button(frame, "Видалити вибірку", self.delete_dataset)
        self.add_button(frame, "Відновити ідеальні образи", self.restore_ideal)

        self.count_lbl = ttk.Label(frame, font=("Arial", 9))
        self.count_lbl.pack(padx=10, pady=2)
        self.update_count()

        ttk.Separator(frame, orient="horizontal").pack(fill="x", padx=10, pady=8)

        self.add_button(frame, "Навчити мережу", self.train)
        self.add_button(frame, "Розпізнати цифру", self.recognize)

    def add_row(self, parent, text, variable, values, button_text, command):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, padx=10, pady=3)
        ttk.Label(row, text=text, width=8).pack(side=tk.LEFT)
        ttk.Combobox(
            row, textvariable=variable, state="readonly", width=6, values=values
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(row, text=button_text, command=command).pack(
            side=tk.RIGHT, fill=tk.X, expand=True
        )

    def add_button(self, parent, text, command):
        ttk.Button(parent, text=text, command=command).pack(
            fill=tk.X, padx=10, pady=3
        )

    def set_pixel(self, i, value):
        self.grid_data[i] = value
        self.canvas.itemconfig(
            self.rects[i], fill="blue" if value == 1 else "white"
        )

    def show_pattern(self, pattern):
        for i, value in enumerate(pattern):
            self.set_pixel(i, value)

    def show_recalled_pattern(self, pattern):
        for i, value in enumerate(pattern):
            self.recalled_canvas.itemconfig(
                self.recalled_rects[i], fill="green" if value == 1 else "white"
            )

    def clear_canvas(self):
        self.show_pattern([-1] * SIZE)
        self.show_recalled_pattern([-1] * SIZE)
        for var in self.result_vars:
            var.set("0.00")
        self.status_lbl.config(text="Статус: Полотно очищено")

    def draw(self, event, value):
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
            self.set_pixel(r * GRID_SIZE + c, value)

    def paint(self, event):
        self.draw(event, 1)

    def erase(self, event):
        self.draw(event, -1)

    def update_count(self):
        counts = {d: 0 for d in CLASSES}
        for item in self.dataset:
            counts[item["label"]] += 1
        details = ", ".join(f"{d}: {n}" for d, n in counts.items())
        self.count_lbl.config(text=f"Зразків: {len(self.dataset)}  ({details})")

    def show_ideal(self):
        label = self.class_var.get()
        samples = [
            item["pattern"] for item in self.dataset if item["label"] == label
        ]
        if not samples:
            messagebox.showwarning("Увага", f"Немає зразків цифри {label}!")
            return
        self.shown = (getattr(self, "shown", -1) + 1) % len(samples)
        self.show_pattern(samples[self.shown])

    def noise_canvas(self):
        self.show_pattern(add_noise(self.grid_data, int(self.noise_var.get())))

    def set_dataset(self, dataset):
        try:
            write_json(self.dataset_path, dataset)
            if os.path.exists(self.weights_path):
                os.remove(self.weights_path)
        except OSError as e:
            messagebox.showerror("Помилка", f"Не вдалося зберегти:\n{e}")
            return False
        self.dataset = dataset
        self.is_trained = False
        self.update_count()
        self.status_lbl.config(text="Статус: Вибірку змінено, навчіть мережу")
        return True

    def save_pattern(self):
        if 1 not in self.grid_data:
            messagebox.showwarning("Увага", "Спершу намалюйте цифру!")
            return
        item = {"label": self.class_var.get(), "pattern": self.grid_data[:]}
        if self.set_dataset(self.dataset + [item]):
            self.clear_canvas()

    def delete_dataset(self):
        if messagebox.askyesno("Підтвердження", "Видалити всі збережені зразки?"):
            self.set_dataset([])

    def restore_ideal(self):
        if messagebox.askyesno(
            "Підтвердження", "Замінити вибірку ідеальними образами?"
        ):
            self.set_dataset(ideal_dataset())

    def train(self, show_message=True):
        if not self.dataset:
            self.is_trained = False
            self.status_lbl.config(text="Статус: Вибірка порожня")
            return
        self.network.train([item["pattern"] for item in self.dataset])
        self.is_trained = True
        self.status_lbl.config(text="Статус: Мережа навчена")
        try:
            write_json(self.weights_path, self.network.W)
        except OSError as e:
            messagebox.showerror("Помилка", f"Ваги не збережено:\n{e}")
            return
        if show_message:
            messagebox.showinfo("Успіх", "Мережу навчено, ваги збережено!")

    def recognize(self):
        if not self.is_trained:
            messagebox.showwarning("Увага", "Спершу навчіть мережу!")
            return
        state = self.network.recall(self.grid_data)
        # Показуємо відновлений образ на правому полотні, не змінюючи малюнок користувача
        self.show_recalled_pattern(state)
        scores = class_similarities(state, self.dataset)
        for var, score in zip(self.result_vars, scores):
            var.set(f"{score:.2f}")
        best = max(scores)
        digit = CLASSES[scores.index(best)]
        if scores.count(best) > 1:
            text = "Статус: Образ не розпізнано"
        elif best == 100:
            text = f"Статус: Розпізнано цифру {digit}"
        else:
            text = f"Статус: Найближча цифра {digit}"
        self.status_lbl.config(text=text)


if __name__ == "__main__":
    root = tk.Tk()
    app = AppGUI(root)
    root.mainloop()