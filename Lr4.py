import json
import math
import os
import random
import threading
import tkinter as tk
from operator import mul
from tkinter import messagebox, ttk


CLASSES = ["2", "3", "4", "5", "7"]

GRID_SIZE = 10
INPUT_SIZE = GRID_SIZE * GRID_SIZE
HIDDEN_SIZE = 35

ON = 0.9
OFF = 0.1

DATASET_FILE = "dataset.json"
WEIGHTS_FILE = "weights.json"


def dot_product(v1, v2):
    return sum(map(mul, v1, v2))


def sigmoid(s):
    if s < -709:
        return 0.0
    if s > 709:
        return 1.0
    return 1.0 / (1.0 + math.exp(-s))


class BackpropagationNetwork:
    def __init__(self, input_size=INPUT_SIZE, hidden_size=HIDDEN_SIZE,
                 output_size=len(CLASSES)):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size

        self.W = [[random.uniform(-0.3, 0.3) for _ in range(input_size)]
                  for _ in range(hidden_size)]
        self.V = [[random.uniform(-0.3, 0.3) for _ in range(hidden_size)]
                  for _ in range(output_size)]

    def forward(self, X):
        self.hidden_outputs = [sigmoid(dot_product(row, X)) for row in self.W]
        self.final_outputs = [sigmoid(dot_product(row, self.hidden_outputs))
                              for row in self.V]
        return self.final_outputs

    def train_sample(self, X, target, alpha=0.1):
        outputs = self.forward(X)

        delta_output = [(y - d) * y * (1.0 - y)
                        for y, d in zip(outputs, target)]

        delta_hidden = [dot_product(delta_output, column) * y * (1.0 - y)
                        for column, y in zip(zip(*self.V), self.hidden_outputs)]

        hidden = self.hidden_outputs
        for k, delta in enumerate(delta_output):
            step = alpha * delta
            self.V[k] = [v - step * h for v, h in zip(self.V[k], hidden)]

        for j, delta in enumerate(delta_hidden):
            step = alpha * delta
            self.W[j] = [w - step * x for w, x in zip(self.W[j], X)]

        return self.calculate_error(target, outputs)

    def calculate_error(self, targets, outputs):
        return 0.5 * sum((d - y) ** 2 for d, y in zip(targets, outputs))

    def save_weights(self, filename=WEIGHTS_FILE):
        write_json(filename, {"classes": CLASSES, "W": self.W, "V": self.V})

    def load_weights(self, filename=WEIGHTS_FILE):
        if not os.path.exists(filename):
            return False

        data = read_json(filename)
        try:
            classes, W, V = data["classes"], data["W"], data["V"]
            valid = (
                classes == CLASSES
                and len(W) == self.hidden_size
                and all(len(row) == self.input_size for row in W)
                and len(V) == self.output_size
                and all(len(row) == self.hidden_size for row in V)
            )
        except (KeyError, TypeError):
            valid = False

        if not valid:
            raise ValueError(f"{filename}: структура ваг не відповідає мережі")

        self.W, self.V = W, V
        return True


def app_path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


def read_json(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(filename, data):
    temp_name = filename + ".tmp"
    with open(temp_name, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(temp_name, filename)


def load_dataset(filename=DATASET_FILE):
    if not os.path.exists(filename):
        return []

    data = read_json(filename)
    try:
        valid = isinstance(data, list) and all(
            item["label"] in CLASSES and len(item["pattern"]) == INPUT_SIZE
            for item in data
        )
    except (KeyError, TypeError):
        valid = False

    if not valid:
        raise ValueError(f"{filename}: неправильний формат вибірки")
    return data


def make_target(label):
    target = [OFF] * len(CLASSES)
    target[CLASSES.index(label)] = ON
    return target


class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Розпізнавання цифр 2, 3, 4, 5, 7")
        self.root.resizable(False, False)

        self.dataset_path = app_path(DATASET_FILE)
        self.weights_path = app_path(WEIGHTS_FILE)

        self.nn = BackpropagationNetwork()
        self.is_trained = False
        self.is_training = False
        self.grid_data = [OFF] * INPUT_SIZE

        load_errors = []
        self.dataset_ok = True
        try:
            self.dataset = load_dataset(self.dataset_path)
        except (OSError, ValueError) as e:
            self.dataset = []
            self.dataset_ok = False
            load_errors.append(str(e))

        try:
            self.is_trained = self.nn.load_weights(self.weights_path)
        except (OSError, ValueError) as e:
            load_errors.append(str(e))

        self.build_interface()

        if self.is_trained:
            self.status_lbl.config(text="Статус: Ваги завантажено з файлу")

        if load_errors:
            messagebox.showwarning("Помилка завантаження",
                                   "\n".join(load_errors))

    def build_interface(self):
        frame = ttk.LabelFrame(self.root, text=" Панель малювання (10x10) ")
        frame.pack(padx=15, pady=15)

        self.cell_size = 35
        side = GRID_SIZE * self.cell_size
        self.canvas = tk.Canvas(frame, width=side, height=side, bg="white",
                                highlightthickness=1,
                                highlightbackground="gray")
        self.canvas.pack(padx=10, pady=10)

        self.rects = []
        for r in range(GRID_SIZE):
            row_rects = []
            for c in range(GRID_SIZE):
                x1, y1 = c * self.cell_size, r * self.cell_size
                row_rects.append(self.canvas.create_rectangle(
                    x1, y1, x1 + self.cell_size, y1 + self.cell_size,
                    fill="white", outline="#d0d0d0"))
            self.rects.append(row_rects)

        self.canvas.bind("<Button-1>", self.paint)
        self.canvas.bind("<B1-Motion>", self.paint)

        is_mac = self.root.tk.call("tk", "windowingsystem") == "aqua"
        for button in ((2, 3) if is_mac else (3,)):
            self.canvas.bind(f"<Button-{button}>", self.erase)
            self.canvas.bind(f"<B{button}-Motion>", self.erase)

        self.status_lbl = ttk.Label(frame, text="Статус: Мережа не навчена",
                                    font=("Arial", 10, "bold"),
                                    foreground="black")
        self.status_lbl.pack(padx=10, pady=(0, 5))

        ttk.Label(frame, text="ЛКМ - малювати, ПКМ - стирати",
                  foreground="gray").pack(padx=10)

        results_frame = ttk.LabelFrame(frame, text=" Подібність (%) ")
        results_frame.pack(fill=tk.X, padx=10, pady=5)

        self.result_vars = []
        for column, digit in enumerate(CLASSES):
            results_frame.columnconfigure(column, weight=1)
            ttk.Label(results_frame, text=digit).grid(row=0, column=column)
            var = tk.StringVar(value="0.00")
            ttk.Entry(results_frame, textvariable=var, state="readonly",
                      width=6, justify="center").grid(
                row=1, column=column, padx=3, pady=(0, 5))
            self.result_vars.append(var)

        save_frame = ttk.Frame(frame)
        save_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(save_frame, text="Цифра:").pack(side=tk.LEFT, padx=2)
        self.class_var = tk.StringVar(value=CLASSES[0])
        ttk.Combobox(save_frame, textvariable=self.class_var,
                     state="readonly", width=6,
                     values=CLASSES).pack(side=tk.LEFT, padx=2)

        ttk.Button(frame, text="Зберегти у вибірку",
                   command=self.save_current_pattern).pack(
            fill=tk.X, padx=10, pady=3)

        ttk.Button(frame, text="Видалити вибірку",
                   command=self.delete_dataset).pack(
            fill=tk.X, padx=10, pady=3)

        self.count_lbl = ttk.Label(frame, font=("Arial", 9))
        self.count_lbl.pack(padx=10, pady=2)
        self.update_count()

        ttk.Separator(frame, orient="horizontal").pack(fill="x", padx=10,
                                                       pady=8)

        self.btn_train = ttk.Button(frame, text="Навчити мережу",
                                    command=self.start_training_thread)
        self.btn_train.pack(fill=tk.X, padx=10, pady=3)

        self.btn_recognize = ttk.Button(frame, text="Розпізнати цифру",
                                        command=self.recognize)
        self.btn_recognize.pack(fill=tk.X, padx=10, pady=(3, 10))

    def update_count(self):
        counts = {d: 0 for d in CLASSES}
        for item in self.dataset:
            counts[item["label"]] += 1
        details = ", ".join(f"{d}: {n}" for d, n in counts.items())
        self.count_lbl.config(
            text=f"Зразків: {len(self.dataset)}  ({details})")

    def set_cell(self, event, value, color):
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
            self.grid_data[r * GRID_SIZE + c] = value
            self.canvas.itemconfig(self.rects[r][c], fill=color)

    def paint(self, event):
        self.set_cell(event, ON, "blue")

    def erase(self, event):
        self.set_cell(event, OFF, "white")

    def clear_canvas(self):
        self.grid_data = [OFF] * INPUT_SIZE
        for row in self.rects:
            for rect in row:
                self.canvas.itemconfig(rect, fill="white")

    def save_current_pattern(self):
        if not self.dataset_ok:
            messagebox.showerror(
                "Помилка",
                f"{DATASET_FILE} пошкоджений. Виправте або перейменуйте його "
                "та перезапустіть програму.")
            return

        if ON not in self.grid_data:
            messagebox.showwarning("Увага", "Спершу намалюйте цифру!")
            return

        label = self.class_var.get()
        new_dataset = self.dataset + [
            {"label": label, "pattern": list(self.grid_data)}]
        try:
            write_json(self.dataset_path, new_dataset)
        except OSError as e:
            messagebox.showerror("Помилка", f"Не вдалося зберегти:\n{e}")
            return

        self.dataset = new_dataset
        self.update_count()
        messagebox.showinfo("Успіх", f"Зразок цифри {label} збережено!")
        self.clear_canvas()

    def delete_dataset(self):
        if self.is_training:
            messagebox.showwarning("Увага", "Зачекайте завершення навчання!")
            return

        if not messagebox.askyesno(
                "Підтвердження", "Видалити всі збережені зразки?"):
            return

        try:
            if os.path.exists(self.dataset_path):
                os.remove(self.dataset_path)
        except OSError as e:
            messagebox.showerror("Помилка", f"Не вдалося видалити:\n{e}")
            return

        self.dataset = []
        self.dataset_ok = True
        self.update_count()

    def start_training_thread(self):
        if self.is_training:
            return

        if not self.dataset:
            messagebox.showwarning(
                "Увага",
                "Вибірка порожня! Спершу намалюйте та збережіть зразки.")
            return

        missing = [d for d in CLASSES
                   if all(item["label"] != d for item in self.dataset)]
        if missing and not messagebox.askyesno(
                "Увага",
                f"Немає зразків для цифр: {', '.join(missing)}.\n"
                "Все одно навчати?"):
            return

        self.is_training = True
        self.btn_train.config(state=tk.DISABLED)
        self.btn_recognize.config(state=tk.DISABLED)
        self.status_lbl.config(text="Статус: Навчання мережі...")

        samples = [(item["pattern"], make_target(item["label"]))
                   for item in self.dataset]
        threading.Thread(target=self.train_network_process, args=(samples,),
                         daemon=True).start()

    def train_network_process(self, samples):
        max_epochs = 2000
        target_error = 0.001
        epoch = 0

        for epoch in range(1, max_epochs + 1):
            random.shuffle(samples)
            total_error = sum(self.nn.train_sample(x, d, alpha=0.1)
                              for x, d in samples)
            if total_error < target_error:
                break

        save_error = None
        try:
            self.nn.save_weights(self.weights_path)
        except OSError as e:
            save_error = str(e)

        self.root.after(0, self.training_finished_ui, epoch, save_error)

    def training_finished_ui(self, epoch, save_error):
        self.is_trained = True
        self.is_training = False
        self.btn_train.config(state=tk.NORMAL)
        self.btn_recognize.config(state=tk.NORMAL)
        self.status_lbl.config(text="Статус: Мережа успішно навчена!")

        if save_error:
            messagebox.showerror(
                "Помилка", f"Мережа навчена, але ваги не збережено:\n"
                           f"{save_error}")
        else:
            messagebox.showinfo(
                "Успіх",
                f"Навчання завершено на епосі {epoch}.\n"
                f"Ваги збережено у {WEIGHTS_FILE}.")

    def recognize(self):
        if not self.is_trained:
            messagebox.showwarning("Увага", "Спершу навчіть мережу!")
            return

        outputs = self.nn.forward(self.grid_data)
        total = sum(outputs)

        for var, value in zip(self.result_vars, outputs):
            percent = value / total * 100 if total else 0.0
            var.set(f"{percent:.2f}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AppGUI(root)
    root.mainloop()
