from tkinter import Tk
from tkinter.filedialog import askopenfilename, asksaveasfilename


def select_file(title, filetypes):
    """
    Opens a file dialog to select a single file and returns the selected file path.
    """
    root = Tk()
    root.withdraw()  # Hide the main window
    file_path = askopenfilename(title=title, filetypes=filetypes)
    root.destroy()  # Destroy the main window
    return file_path

def save_file(title, filetypes, default_extension):
    """
    Opens a file dialog to save a file and returns the selected file path.
    """
    root = Tk()
    root.withdraw()  # Hide the main window
    file_path = asksaveasfilename(title=title, filetypes=filetypes, defaultextension=default_extension)
    root.destroy()  # Destroy the main window
    return file_path