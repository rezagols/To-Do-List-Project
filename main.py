from customtkinter import *
import sqlite3
import tkinter.ttk as ttk

root = CTk()

root.title("To Do List")
root.geometry("350x550")


#project_Database
database_connect = sqlite3.connect("task.database")
database_cursor = database_connect.cursor()

#Create_Tabel
database_cursor.execute("""CREATE TABLE IF NOT EXISTS task_user(
        task text ,
        task_date text

        )""")


database_connect.commit()
database_connect.close()

#Project_functions

def submit():
    if task_entry.get().strip() == "" and date_entry.get().strip() == "":
        Error_label.configure(text = "Fields are Empty!")
        return
    if task_entry.get().strip() == "" :
        Error_label.configure(text = "Task field is Empty!")
        return
    if date_entry.get().strip() == "" :
        Error_label.configure(text = "Date field is Empty!")
        return

    database_connect = sqlite3.connect("task.database")
    database_cursor = database_connect.cursor()
    database_connect.execute("INSERT INTO task_user VALUES (:task_entry , :date_entry)" ,
                {
                "task_entry" : task_entry.get(),
                "date_entry" : date_entry.get()
                })

    database_connect.commit()
    database_connect.close()

    Error_label.configure(text = "")

    task_entry.delete(0 , "end")
    date_entry.delete(0 , "end")
    query()


def query():
    database_connect = sqlite3.connect("task.database")
    database_cursor = database_connect.cursor()

    database_cursor.execute("SELECT * , oid FROM task_user")
    records = database_cursor.fetchall()
    
    table = ttk.Treeview(root)
    table.grid(row = 4 , column = 1 , columnspan = 2 , pady = 5 , padx = 3)
    table ["columns"] = ("column 2" , "column 3")
    table.column("#0" , width = 50 , minwidth = 50)
    table.column("column 2" , width = 80 , minwidth = 80)
    table.column("column 3" , width = 80 , minwidth = 80)

    table.heading("#0" , text = "ID" , anchor = W)
    table.heading("column 2" , text = "TASK" , anchor = W)
    table.heading("column 3" , text = "DATE" , anchor = W)

    i = 1
    for record in records :
        Row = table.insert("" , i ,text = record [2] , values = (record[0] , record[1]))
        i += 1


    database_connect.commit()
    database_connect.close()

    
    task_entry.delete(0 , "end")
    date_entry.delete(0 , "end")
    delete_label.grid(row = 5 , column = 0 , padx =10 , pady = 10)
    delete_Entry.grid(row = 5 , column = 1 , padx =10 , pady = 10)
    delete_btn.grid(row = 6 , column = 1 , padx =10 , pady = 10)

def exit_app():
    root.destroy()

def delete_record():
    database_connect = sqlite3.connect("task.database")
    database_cursor = database_connect.cursor()


    try :
        database_cursor.execute("DELETE from task_user WHERE oid = " + delete_Entry.get())
    except Exception :
        Error_label = CTkLabel(root , text = "The ID you entered doesn't exist ")
        Error_label.grid(row = 7 , column = 1)


    database_connect.commit()
    database_connect.close()
    delete_Entry.delete(0 , "end")
    query()


task_label = CTkLabel(root , text = "Enter a Task :")
task_entry = CTkEntry(root ,)
task_label.grid(row = 0 , column = 0 ,padx = 10 , pady = 10 )
task_entry.grid(row = 0 , column = 1 , padx =10 , pady = 10)

date_label = CTkLabel(root , text = "Enter a Date :")
date_entry = CTkEntry(root )
date_label.grid(row = 1 , column = 0 , padx =10 , pady = 10 )
date_entry.grid(row = 1 , column = 1 , padx =10 , pady = 10)


task_button = CTkButton(root , text = "Add task" , command = submit)
task_button.grid(row = 2 , column = 1 , columnspan = 1  , pady = 10)

show_button = CTkButton(root ,text = "Show Tasks" , command = query )
show_button.grid(row = 3 , column = 1 , columnspan = 1  , pady = 10)


delete_label = CTkLabel(root , text = "Enter task ID: ")
delete_Entry = CTkEntry(root)
delete_btn = CTkButton(root , text = "Remove Task" , command = delete_record)

exit_button = CTkButton(root , text = "Exit" ,command = exit_app)
exit_button.grid(row = 8 , column = 1 , columnspan = 1 , padx = 50 , pady = 10)

Error_label = CTkLabel(root , text = "")
Error_label.grid(row = 10 , column = 1 , pady = 5)

root.mainloop()