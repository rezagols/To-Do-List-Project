from customtkinter import *
from datetime import datetime
from tkinter import messagebox
import sqlite3
import tkinter.ttk as ttk

set_appearance_mode("dark")
set_default_color_theme("blue")

root = CTk()

root.title("To Do List")
root.geometry("1000x950")
root.minsize(900 , 850)

root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(5, weight=1)


#project_Database
database_connect = sqlite3.connect("task.database")
database_cursor = database_connect.cursor()

#Create_Tabel
database_cursor.execute("""
    CREATE TABLE IF NOT EXISTS task_user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT NOT NULL,
        task_date TEXT NOT NULL
    )
""")

# Add completed column if it does not exist
database_cursor.execute("PRAGMA table_info(task_user)")
columns = [column[1] for column in database_cursor.fetchall()]

if "completed" not in columns:
    database_cursor.execute(
        """
        ALTER TABLE task_user
        ADD COLUMN completed INTEGER DEFAULT 0
        """
    )

# Add priority column if it does not exist
database_cursor.execute("PRAGMA table_info(task_user)")
columns = [column[1] for column in database_cursor.fetchall()]

if "priority" not in columns:
    database_cursor.execute(
        """
        ALTER TABLE task_user
        ADD COLUMN priority TEXT DEFAULT 'Medium'
        """
    )

database_connect.commit()
database_connect.close()

#Project_functions
def show_success(message):
    messagebox.showinfo("Success!" , message)

def show_error(message):
    messagebox.showerror("Error!" , message)

def is_valid_date(date_text):
    try:
        parsed_date = datetime.strptime(date_text, "%Y-%m-%d")
        return parsed_date.strftime("%Y-%m-%d") == date_text
    except ValueError:
        return False

def submit():
    task_name = task_entry.get().strip()
    task_date = date_entry.get().strip()
    priority = priority_option.get()

    if priority not in ["High", "Medium", "Low"]:
        show_error("Invalid priority selected.")
        return

    # Validate inputs
    if not task_name or not task_date:
        show_error("Please fill in all fields.")
        return

    if not is_valid_date(task_date):
        show_error("Invalid date! Use YYYY-MM-DD format.")
        return
    
    try:
        with sqlite3.connect("task.database") as database_connect:
            database_connect.execute(
                """
                INSERT INTO task_user (task, task_date, priority)
                VALUES (?, ?, ?)
                """,
                (task_name, task_date, priority)
            )

        clear_fields()
        priority_option.set("Medium")
        sort_tasks(current_sort)
        show_success("Task added successfully!")
        
    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def update_task_stats():
    try:
        today = datetime.now().strftime("%Y-%m-%d")

        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute("""
                SELECT
                    COUNT(*),
                    COALESCE(SUM(
                        CASE WHEN completed = 0 THEN 1 ELSE 0 END
                    ), 0),
                    COALESCE(SUM(
                        CASE WHEN completed = 1 THEN 1 ELSE 0 END
                    ), 0),
                    COALESCE(SUM(
                        CASE
                            WHEN completed = 0
                            AND task_date < ? THEN 1
                            ELSE 0
                        END
                    ), 0)
                FROM task_user
            """, (today,))

            total, pending, completed, overdue = cursor.fetchone()

        total_count_label.configure(text=str(total))
        pending_count_label.configure(text=str(pending))
        completed_count_label.configure(text=str(completed))
        overdue_count_label.configure(text=str(overdue))

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def query():
    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                """
                SELECT id, task, task_date, completed, priority
                FROM task_user
                ORDER BY id
                """
            )

            records = cursor.fetchall()

        table.delete(*table.get_children())

        for index, record in enumerate(records, start=1):
            row_tag = "oddrow" if index % 2 != 0 else "evenrow"

            table.insert(
                "",
                "end",
                iid=str(record[0]),
                text=index,
                values=(
                    record[1],
                    record[2],
                    "Completed" if record[3] == 1 else "Pending",
                    record[4]
                ),
                tags=(row_tag,)
            )
        update_task_stats()

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def select_task(event = None):
    selected_item = table.selection()

    if not selected_item:
        return

    task_id = selected_item[0]

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                """
                SELECT task, task_date, completed, priority
                FROM task_user
                WHERE id = ?
                """,
                (int(task_id),)
            )

            record = cursor.fetchone()

        if record:
            task_entry.delete(0, "end")
            task_entry.insert(0, record[0])

            date_entry.delete(0, "end")
            date_entry.insert(0, record[1])

            priority_option.set(record[3])

            if record[2] == 1:
                complete_button.configure(text = "Mark as Pending")
            else:
                complete_button.configure(text = "Mark as Completed")

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def update_task():
    selected_item = table.selection()

    if priority not in ["High", "Medium", "Low"]:
        show_error("Invalid priority selected.")
        return
    
    if not selected_item:
        show_error("Please select a task first.")
        return

    task_id = selected_item[0]
    task_name = task_entry.get().strip()
    task_date = date_entry.get().strip()
    priority = priority_option.get()

    if not task_name or not task_date:
        show_error("Please fill in all fields.")
        return

    if not is_valid_date(task_date):
        show_error("Invalid date! Use YYYY-MM-DD format.")
        return

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()
            cursor.execute(
                """
                UPDATE task_user
                SET task = ?, task_date = ?, priority = ?
                WHERE id = ?
                """,
                (task_name, task_date, priority, int(task_id))
            )

        sort_tasks(current_sort)
        show_success("Task updated successfully!")

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def toggle_task_status():
    selected_item = table.selection()

    if not selected_item:
        show_error("Please select a task first.")
        return

    task_id = selected_item[0]

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                "SELECT completed FROM task_user WHERE id = ?",
                (int(task_id),)
            )

            record = cursor.fetchone()

            if record is None:
                show_error("Task not found!")
                return

            new_status = 0 if record[0] == 1 else 1

            cursor.execute(
                """
                UPDATE task_user
                SET completed = ?
                WHERE id = ?
                """,
                (new_status, int(task_id))
            )

        sort_tasks(current_sort)

        if table.exists(str(task_id)):
            table.selection_set(str(task_id))
            table.focus(str(task_id))
            table.see(str(task_id))

        if new_status == 1:
            show_success("Task marked as completed!")
        else:
            show_success("Task marked as pending!")

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def delete_record():
    selected_item = table.selection()

    if not selected_item:
        show_error("Please select a task first.")
        return

    confirm = messagebox.askyesno(
    "Confirm Delete",
    "Are you sure you want to delete this task?"
)
    if not confirm:
        return
    
    task_id = selected_item[0]

    
    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                "DELETE FROM task_user WHERE id = ?",
                (int(task_id),)
            )

        clear_fields()
        sort_tasks(current_sort)

        show_success("Task deleted successfully!")

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

def clear_fields():
    task_entry.delete(0 , "end")
    date_entry.delete(0 , "end")
    table.selection_remove(table.selection())
    task_entry.focus()
    complete_button.configure(text = "Mark as Completed")
    priority_option.set("Medium")

current_search = ""
current_sort = "DESC"
def search_tasks():
    global current_search
    current_search = search_entry.get().strip()
    sort_tasks(current_sort)

def show_all_tasks():
    global current_search
    current_search = ""
    search_entry.delete(0, "end")
    sort_tasks(current_sort)

def change_sort_order(choice):
    global current_sort

    if choice == "Newest First":
        current_sort = "DESC"

    elif choice == "Oldest First":
        current_sort = "ASC"

    elif choice == "High Priority First":
        current_sort = "HIGH"

    elif choice == "Low Priority First":
        current_sort = "LOW"

    sort_tasks(current_sort)

def sort_tasks(order):
    order_options = {
        "ASC": "task_date ASC",
        "DESC": "task_date DESC",
        "HIGH": """
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
                ELSE 4
            END ASC,
            task_date DESC
        """,
        "LOW": """
            CASE priority
                WHEN 'Low' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'High' THEN 3
                ELSE 4
            END ASC,
            task_date DESC
        """
    }

    if order not in order_options:
        return

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            sql = f"""
                SELECT id, task, task_date, completed, priority
                FROM task_user
                WHERE task LIKE ?
            """

            parameters = [f"%{current_search}%"]

            if current_status == "Pending":
                sql += " AND completed = 0"

            elif current_status == "Completed":
                sql += " AND completed = 1"

            sql += f" ORDER BY {order_options[order]}"

            cursor.execute(sql, parameters)
            records = cursor.fetchall()

        table.delete(*table.get_children())

        for index, record in enumerate(records, start = 1):
            tag = "oddrow" if index % 2 else "evenrow"

            table.insert(
                "",
                "end",
                iid=str(record[0]),
                text=index,
                values=(
                    record[1],
                    record[2],
                    "Completed" if record[3] == 1 else "Pending",
                    record[4]
                ),
                tags=(tag,)
            )
        update_task_stats()

    except sqlite3.Error as error:
        show_error(f"Database error: {error}")

current_status = "All"
def change_status_filter(choice):
    global current_status
    current_status = choice
    sort_tasks(current_sort)

#Widgets
header_frame = CTkFrame(root)
header_frame.grid(row = 0,
                column = 0,
                padx = 20,
                pady = (20 , 10),
                sticky = "ew")

title_label = CTkLabel(
    header_frame,
    text = "Task Manager",
    font = ("Arial" , 26 , "bold")
)
title_label.grid(row = 0 , column = 0 , pady = (15 , 5))

subtitle_label = CTkLabel(
    header_frame,
    text = "Organize your daily tasks",
    font = ("Arial" , 13)
)
subtitle_label.grid(row = 1 , column = 0 , pady = (0 , 15))

#Task Form
form_frame = CTkFrame(root)
form_frame.grid(row = 1,
                column = 0,
                padx = 20,
                pady = 10,
                sticky = "ew")

form_frame.grid_columnconfigure(1, weight=1)
form_frame.grid_columnconfigure(3, weight=1)

task_label = CTkLabel(form_frame , text = "Task Name")
task_label.grid(row = 0 , column = 0 ,padx = 15 , pady = 20 )
task_entry = CTkEntry(form_frame,
                    width = 250,
                    placeholder_text = "Enter your task..."
                    )
task_entry.grid(row = 0 , column = 1 , padx = 15 , pady = 20)

date_label = CTkLabel(form_frame , text = "Date")
date_label.grid(row = 0 , column = 2 , padx =15 , pady = 20 )
date_entry = CTkEntry(form_frame,
                    width = 180,
                    placeholder_text = "YYYY-MM-DD"
            )
date_entry.grid(row = 0, column = 3, padx =15, pady = 20)

priority_label = CTkLabel(
    form_frame,
    text="Priority"
)
priority_label.grid(row=0, column=4, padx=10, pady=15)
priority_option = CTkOptionMenu(
    form_frame,
    values=["High", "Medium", "Low"],
    width=150,
    fg_color="#1D4ED8"
)
priority_option.grid(row=0, column=5, padx=10, pady=15)
priority_option.set("Medium")

#Action Buttons
button_frame = CTkFrame(root , fg_color = "transparent")
button_frame.grid(row = 2,
                column = 0,
                padx = 20,
                pady = 10
            )

task_button = CTkButton(
    button_frame,
    text = "Add Task",
    width = 150,
    height = 38,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = submit
)
task_button.grid(row = 0 , column = 0 , padx = 10)

update_button = CTkButton(
    button_frame,
    text = "Update Task",
    width = 150,
    height = 38,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = update_task
)
update_button.grid(row = 0 , column = 1 , padx = 10)

clear_button = CTkButton(
    button_frame,
    text = "Clear Fields",
    width = 150,
    height = 38,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = clear_fields
)
clear_button.grid(row = 0 , column = 2 , padx = 10)

delete_button = CTkButton(
    button_frame,
    text = "Remove Task",
    width = 150,
    height = 38,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = delete_record
)
delete_button.grid(row = 0 , column = 3 , padx = 10)

# Search Section
search_frame = CTkFrame(root, fg_color="transparent")
search_frame.grid(
    row = 4,
    column = 0,
    padx = 20,
    pady = 10,
    sticky = "ew"
)

search_entry = CTkEntry(
    search_frame,
    width = 350,
    placeholder_text = "Search tasks..."
)
search_entry.grid(row=0, column=0, padx=10)

search_entry.bind("<Return>" , lambda event : search_tasks())

search_button = CTkButton(
    search_frame,
    text = "Search",
    width = 120,
    height = 35,
    fg_color="#1D4ED8",
    hover_color="#1E40AF",
    command = search_tasks
)
search_button.grid(row = 0, column = 1, padx = 10)

show_all_button = CTkButton(
    search_frame,
    text = "Show All",
    width = 120,
    height = 35,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = show_all_tasks
)
show_all_button.grid(row = 0, column = 2, padx = 10)

sort_option = CTkOptionMenu(
    search_frame,
    values = ["Oldest First",
            "Newest First",
            "High Priority First",
            "Low Priority First"
            ],
    fg_color = "#1D4ED8",
    command = change_sort_order
)
sort_option.grid(row = 0 , column = 3 , padx = 10)
sort_option.set("Newest First")

status_option = CTkOptionMenu(
    search_frame,
    values = ["All" , "Pending" , "Completed"],
    fg_color = "#1D4ED8",
    command = change_status_filter
)
status_option.grid(row = 0 , column = 4 , padx = 10)
status_option.set("All")

complete_button = CTkButton(
    button_frame,
    text = "Mark as Completed",
    width = 160,
    height = 38,
    fg_color = "#1D4ED8",
    hover_color = "#133FB7",
    command = toggle_task_status
)

complete_button.grid(row=0, column=4, padx=10)

# Task Statistics
stats_frame = CTkFrame(root, fg_color="transparent")
stats_frame.grid(
    row=3,
    column=0,
    padx=20,
    pady=10,
    sticky="ew"
)

stats_frame.grid_columnconfigure(
    (0, 1, 2, 3),
    weight = 1,
    uniform = "stats")

# Total Tasks Card
total_card = CTkFrame(stats_frame, fg_color = "#172033" , height=100)
total_card.grid(row = 0, column = 0, padx = 5, sticky = "ew")

CTkLabel(
    total_card,
    text = "TOTAL TASKS",
    font = ("Arial", 12, "bold"),
    text_color = "#94A3B8"
).pack(pady = (12, 5))

total_count_label = CTkLabel(
    total_card,
    text = "0",
    font = ("Arial", 26, "bold"),
    text_color = "#60A5FA"
)
total_count_label.pack(pady = (0, 12))


# Pending Tasks Card
pending_card = CTkFrame(stats_frame, fg_color = "#172033" , height=100)
pending_card.grid(row = 0, column = 1, padx = 5, sticky = "ew")

CTkLabel(
    pending_card,
    text = "PENDING TASKS",
    font = ("Arial", 12, "bold"),
    text_color = "#94A3B8"
).pack(pady = (12, 5))

pending_count_label = CTkLabel(
    pending_card,
    text = "0",
    font = ("Arial", 26, "bold"),
    text_color = "#60A5FA"
)
pending_count_label.pack(pady = (0, 12))


# Completed Tasks Card
completed_card = CTkFrame(stats_frame, fg_color="#172033" , height=100)
completed_card.grid(row = 0, column = 2, padx = 5, sticky = "ew")

CTkLabel(
    completed_card,
    text = "COMPLETED TASKS",
    font = ("Arial", 12, "bold"),
    text_color = "#94A3B8"
).pack(pady = (12, 5))

completed_count_label = CTkLabel(
    completed_card,
    text = "0",
    font = ("Arial", 26, "bold"),
    text_color = "#60A5FA"
)
completed_count_label.pack(pady = (0, 12))

# Overdue Tasks Card
overdue_card = CTkFrame(stats_frame, fg_color = "#172033" , height=100)
overdue_card.grid(row = 0, column = 3, padx = 5, sticky = "ew")

CTkLabel(
    overdue_card,
    text = "OVERDUE TASKS",
    font = ("Arial", 12, "bold"),
    text_color = "#94A3B8"
).pack(pady = (12, 5))

overdue_count_label = CTkLabel(
    overdue_card,
    text = "0",
    font = ("Arial", 26, "bold"),
    text_color = "#60A5FA"
)
overdue_count_label.pack(pady = (0, 12))

#Task Tabel Section
table_frame = CTkFrame(root)
table_frame.grid(
    row = 5,
    column = 0,
    padx = 20,
    pady = 10,
    sticky = "nsew"
)

#Treeview Style
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background = "#172033",
    foreground = "#E5E7EB",
    fieldbackground = "#172033",
    rowheight = 40,
    font = ("Arial" , 12),
    borderwidth = 0
)

style.configure(
    "Treeview.Heading",
    background = "#0F2C76",
    foreground = "white",
    font = ("Arial" , 12 , "bold"),
    relief = "flat"
)

style.map(
    "Treeview",
    background = [("selected" , "#1D4ED8")],
    foreground = [("selected" , "white")]
)

style.map(
    "Treeview.Heading",
    background = [("active" , "#1D4ED8")]
)

table = ttk.Treeview(
    table_frame,
    columns = ("task" , "date" , "status" , "priority"),
    show = "headings"
)
table.heading("task" , text = "TASK")
table.heading("date" , text = "DATE")
table.heading("status" , text = "STATUS")
table.heading("priority" , text = "PRIORITY")

table.column("task" , width = 400 , anchor = "center")
table.column("date" , width = 200 , anchor = "center")
table.column("status" , width = 150 , anchor = "center")
table.column("priority" , width = 150 , anchor = "center")

# Table Row Colors
table.tag_configure("oddrow", background="#172033")
table.tag_configure("evenrow", background="#1E293B")

table.grid(row = 0 , column = 0 , sticky = "nsew" , padx = 10,pady = 10)

table.bind("<<TreeviewSelect>>" , select_task)

# Table Scrollbar
scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)

table.configure(yscrollcommand=scrollbar.set)

scrollbar.grid(
    row=0,
    column=1,
    sticky="ns",
    pady=10
)

table_frame.grid_rowconfigure(0 , weight = 1)
table_frame.grid_columnconfigure(0 , weight = 1)

#Load saved tasks when the application starts
sort_tasks(current_sort)

root.mainloop()