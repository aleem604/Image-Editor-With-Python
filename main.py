from tkinter import ttk, Tk, PhotoImage, Canvas, filedialog

root = Tk()
root.title("My App")

def trigger_func():
    print("Button clicked!")
    root.destroy()

ttk.Label(root, text ="First Label").pack()
ttk.Label(root, text ="Second Label").pack()
# ttk.Frame(root, width=600, height=600).pack()
canvas = Canvas(root, bg='grey', width=300, height=400)
canvas.pack()

logo = PhotoImage(file='python_logo.gif')
canvas.create_image(300/2,400/2, image =logo)



root.mainloop() 