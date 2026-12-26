from customtkinter import *
import sqlite3
import tkinter.ttk as ttk

root = CTk()

root.title("To Do List")
root.geometry("550x650")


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


database_connect.commit()
database_connect.close()

#Project_functions
def submit():
    task = task_entry.get().strip()
    task_date = date_entry.get().strip()

    # Validate inputs
    if not task and not task_date:
        Error_label.configure(text="Fields are empty!")
        return

    if not task:
        Error_label.configure(text="Task field is empty!")
        return

    if not task_date:
        Error_label.configure(text="Date field is empty!")
        return

    try:
        with sqlite3.connect("task.database") as database_connect:
            database_connect.execute(
                """
                INSERT INTO task_user (task, task_date)
                VALUES (?, ?)
                """,
                (task, task_date)
            )

        Error_label.configure(text="")
        task_entry.delete(0, "end")
        date_entry.delete(0, "end")

        query()

    except sqlite3.Error as error:
        Error_label.configure(text=f"Database error: {error}")

def query():
    database_connect = sqlite3.connect("task.database")
    database_cursor = database_connect.cursor()

    database_cursor.execute(
        "SELECT id, task, task_date FROM task_user ORDER BY id"
    )
    records = database_cursor.fetchall()

    database_connect.close()

# Clear previous rows
    for row in table.get_children():
        table.delete(row)

# Insert updated records
    for index , record in enumerate(records, start=1):
        table.insert(
            "",
            "end",
            iid = str(record[0]),
            text = index,
            values = (record[1], record[2])
        )

def select_task(event):
    selected_item = table.selection()

    if not selected_item:
        return

    task_id = selected_item[0]

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                "SELECT task, task_date FROM task_user WHERE id = ?",
                (int(task_id),)
            )

            record = cursor.fetchone()

        if record:
            task_entry.delete(0, "end")
            task_entry.insert(0, record[0])

            date_entry.delete(0, "end")
            date_entry.insert(0, record[1])

            Error_label.configure(text="")

    except sqlite3.Error as error:
        Error_label.configure(text=f"Database error: {error}")

def update_task():
    selected_item = table.selection()

    if not selected_item:
        Error_label.configure(text="Please select a task first.")
        return

    task_id = selected_item[0]

    task = task_entry.get().strip()
    task_date = date_entry.get().strip()

    if not task:
        Error_label.configure(text="Task field is empty!")
        return

    if not task_date:
        Error_label.configure(text="Date field is empty!")
        return

    try:
        with sqlite3.connect("task.database") as database_connect:
            database_connect.execute(
                """
                UPDATE task_user
                SET task = ?, task_date = ?
                WHERE id = ?
                """,
                (task, task_date, int(task_id))
            )

        Error_label.configure(text="Task updated successfully!")

        query()

    except sqlite3.Error as error:
        Error_label.configure(text=f"Database error: {error}")

def exit_app():
    root.destroy()

def delete_record():
    selected_item = table.selection()

    if not selected_item:
        Error_label.configure(text="Please select a task first.")
        return

    task_id = selected_item[0]

    try:
        with sqlite3.connect("task.database") as database_connect:
            cursor = database_connect.cursor()

            cursor.execute(
                "DELETE FROM task_user WHERE id = ?",
                (int(task_id),)
            )

        Error_label.configure(text="")
        task_entry.delete(0, "end")
        date_entry.delete(0, "end")
        
        query()

    except sqlite3.Error as error:
        Error_label.configure(text=f"Database error: {error}")


#Widgets
task_label = CTkLabel(root , text = "Enter a Task :")
task_entry = CTkEntry(root ,)
task_label.grid(row = 0 , column = 0 ,padx = 10 , pady = 10 )
task_entry.grid(row = 0 , column = 1 , padx =10 , pady = 10)

date_label = CTkLabel(root , text = "Enter a Date :")
date_entry = CTkEntry(root )
date_label.grid(row = 1 , column = 0 , padx =10 , pady = 10 )
date_entry.grid(row = 1 , column = 1 , padx =10 , pady = 10)

task_button = CTkButton(root , text = "Add Task" , command = submit)
task_button.grid(row = 2 , column = 1 , columnspan = 1  , pady = 10)

update_button = CTkButton(root , text = "Update Task" , command = update_task)
update_button.grid(row = 2 , column = 2 , padx = 10 , pady = 10)

show_button = CTkButton(root ,text = "Show Tasks" , command = query )
show_button.grid(row = 3 , column = 1 , columnspan = 1  , pady = 10)

table = ttk.Treeview(root, columns=("task", "date"))

table.column("#0", width=50, minwidth=50)
table.column("task", width=130)
table.column("date", width=130)

table.heading("#0", text="ID")
table.heading("task", text="TASK")
table.heading("date", text="DATE")
table.grid(row=4, column=1, columnspan=3, padx=10, pady=10)
table.bind("<<TreeviewSelect>>", select_task)

delete_btn = CTkButton(root , text = "Remove Task" , command = delete_record)
delete_btn.grid(row=6, column=1, columnspan=2, padx=10, pady=10)

exit_button = CTkButton(root , text = "Exit" ,command = exit_app)
exit_button.grid(row = 8 , column = 1 , columnspan = 1 , padx = 50 , pady = 10)

Error_label = CTkLabel(root , text = "")
Error_label.grid(row = 10 , column = 1 , pady = 5)

root.mainloop()