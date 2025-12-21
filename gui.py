import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from classes import Task, TaskManager

# Пытаемся использовать tkcalendar, если установлен (красивый виджет выбора даты).
# pip install tkcalendar
try:
    from tkcalendar import DateEntry
    HAS_TKCAL = True
except Exception:
    HAS_TKCAL = False


class TaskManagerApp:
    def __init__(self, root: tk.Tk):
        self.manager = TaskManager()
        self.root = root
        self.root.title("Менеджер задач")
        self.root.geometry("700x460")
        self.root.minsize(640, 420)

        self.setup_ui()
        self.update_listbox()

    # ---- UI ----
    def setup_ui(self):
        pad = {"padx": 10, "pady": 8}

        # Вводные поля
        frm_inputs = ttk.LabelFrame(self.root, text="Новая задача", padding=10)
        frm_inputs.grid(row=0, column=0, sticky="we", **pad)
        frm_inputs.columnconfigure(1, weight=1)

        ttk.Label(frm_inputs, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(frm_inputs)
        self.title_entry.grid(row=0, column=1, sticky="we", padx=8)

        ttk.Label(frm_inputs, text="Описание:").grid(row=1, column=0, sticky="nw")
        self.desc_text = tk.Text(frm_inputs, height=4, width=40)
        self.desc_text.grid(row=1, column=1, sticky="we", padx=8)

        ttk.Label(frm_inputs, text="Срок (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky="w")

        if HAS_TKCAL:
            # Красивый календарь
            self.date_widget = DateEntry(frm_inputs, date_pattern="yyyy-mm-dd")
            self.date_widget.grid(row=2, column=1, sticky="w", padx=8)
        else:
            # Запасной вариант — поле ввода с подсказкой
            self.date_widget = ttk.Entry(frm_inputs)
            self.date_widget.grid(row=2, column=1, sticky="we", padx=8)
            self.date_widget.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Кнопки действий
        frm_btns = ttk.Frame(frm_inputs)
        frm_btns.grid(row=0, column=2, rowspan=3, sticky="ns", padx=8)
        ttk.Button(frm_btns, text="➕ Добавить", command=self.add_task).pack(fill="x", pady=3)
        ttk.Button(frm_btns, text="🗑 Удалить выбранную", command=self.delete_task).pack(fill="x", pady=3)
        ttk.Button(frm_btns, text="🔄 Обновить список", command=self.update_listbox).pack(fill="x", pady=3)

        # Список задач
        frm_list = ttk.LabelFrame(self.root, text="Задачи", padding=10)
        frm_list.grid(row=1, column=0, sticky="nsew", **pad)
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)

        self.tasks_listbox = tk.Listbox(frm_list)
        self.tasks_listbox.grid(row=0, column=0, sticky="nsew")
        frm_list.rowconfigure(0, weight=1)
        frm_list.columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(frm_list, orient="vertical", command=self.tasks_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tasks_listbox.configure(yscrollcommand=scrollbar.set)

        # Подсказка
        hint = ttk.Label(self.root, foreground="#666",
                         text=("Подсказка: дважды кликните по задаче, чтобы увидеть полное описание в диалоге."))
        hint.grid(row=2, column=0, sticky="w", padx=10, pady=(0, 10))

        self.tasks_listbox.bind("<Double-Button-1>", self.show_task_dialog)

    # ---- Логика GUI ----
    def add_task(self):
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        due_date = self._get_date_text()

        if not title:
            messagebox.showwarning("Ошибка", "Введите название задачи.")
            return
        if not description:
            messagebox.showwarning("Ошибка", "Введите описание задачи.")
            return
        if not self._is_valid_date(due_date):
            messagebox.showwarning("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД.")
            return

        self.manager.add_task(Task(title, description, due_date))
        self.update_listbox()
        self.clear_inputs()
        messagebox.showinfo("Готово", "Задача добавлена.")

    def delete_task(self):
        selected = self.tasks_listbox.curselection()
        if not selected:
            messagebox.showwarning("Не выбрано", "Выберите задачу в списке.")
            return
        idx = selected[0]
        self.manager.delete_task(idx)
        self.update_listbox()
        messagebox.showinfo("Удалено", "Задача удалена.")

    def update_listbox(self):
        self.tasks_listbox.delete(0, tk.END)
        for i, task in enumerate(self.manager.tasks):
            self.tasks_listbox.insert(tk.END, f"[{i}] {task.title} (до {task.due_date})")

    def clear_inputs(self):
        self.title_entry.delete(0, tk.END)
        self.desc_text.delete("1.0", tk.END)
        if HAS_TKCAL:
            # DateEntry сам сбит на сегодняшнюю при открытии окна; оставим как есть
            pass
        else:
            self.date_widget.delete(0, tk.END)
            self.date_widget.insert(0, datetime.now().strftime("%Y-%m-%d"))

    def show_task_dialog(self, _event=None):
        sel = self.tasks_listbox.curselection()
        if not sel:
            return
        t = self.manager.tasks[sel[0]]
        messagebox.showinfo(
            "Задача",
            f"Название: {t.title}\nСрок: {t.due_date}\n\nОписание:\n{t.description}"
        )

    # ---- Вспомогательное ----
    def _get_date_text(self) -> str:
        if HAS_TKCAL:
            # DateEntry возвращает datetime/date → приведём к строке
            try:
                return self.date_widget.get_date().strftime("%Y-%m-%d")
            except Exception:
                return str(self.date_widget.get())
        else:
            return self.date_widget.get().strip()

    @staticmethod
    def _is_valid_date(s: str) -> bool:
        try:
            datetime.strptime(s, "%Y-%m-%d")
            return True
        except Exception:
            return False


if __name__ == "__main__":
    root = tk.Tk()
    # Немного приятнее стандартные отступы в ttk
    try:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except Exception:
        pass

    app = TaskManagerApp(root)
    root.mainloop()
