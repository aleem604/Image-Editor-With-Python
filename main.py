from tkinter import ttk, Tk

root = Tk()

ttk.Label(root, text ="First Label").pack()
ttk.Label(root, text ="Second Label").pack()
ttk.Frame(root, width=600, height=600).pack()

root.mainloop() 