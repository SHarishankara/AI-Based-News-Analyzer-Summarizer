import tkinter as tk
from tkinter import messagebox, filedialog
import requests
import sqlite3
from reportlab.pdfgen import canvas

def summarize_article():
    url = url_entry.get().strip()
    if not url:
        messagebox.showerror("Error", "Please enter a URL")
        return

    response = requests.post("http://127.0.0.1:5000/summarize", json={"url": url})
    
    if response.status_code == 200:
        data = response.json()
        title_var.set(data["title"])
        author_var.set(", ".join(data["authors"]))
        date_var.set(data["publish_date"])
        summary_text.delete(1.0, tk.END)
        summary_text.insert(tk.END, data["summary"])
        sentiment_var.set(data["sentiment"])

        save_to_db(url, data)
    else:
        messagebox.showerror("Error", "Failed to summarize article")

def save_to_db(url, data):
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT, title TEXT, authors TEXT,
            publish_date TEXT, summary TEXT, sentiment TEXT
        )
    ''')
    c.execute('''
        INSERT INTO summaries (url, title, authors, publish_date, summary, sentiment)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (url, data["title"], ", ".join(data["authors"]), data["publish_date"], data["summary"], data["sentiment"]))
    conn.commit()
    conn.close()

def export_pdf():
    title = title_var.get()
    authors = author_var.get()
    date = date_var.get()
    summary = summary_text.get("1.0", tk.END).strip()
    sentiment = sentiment_var.get()

    filepath = filedialog.asksaveasfilename(defaultextension=".pdf")
    if filepath:
        c = canvas.Canvas(filepath)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, 800, "News Summary Report")
        c.setFont("Helvetica", 10)
        c.drawString(50, 770, f"Title: {title}")
        c.drawString(50, 755, f"Authors: {authors}")
        c.drawString(50, 740, f"Date: {date}")
        c.drawString(50, 725, f"Sentiment: {sentiment}")
        text_obj = c.beginText(50, 700)
        text_obj.setFont("Helvetica", 10)
        for line in summary.splitlines():
            text_obj.textLine(line)
        c.drawText(text_obj)
        c.save()
        messagebox.showinfo("Success", "Exported to PDF")

# GUI Setup
root = tk.Tk()
root.title("News Summarizer")
root.geometry("800x600")
root.configure(bg="#f5f5f5")

tk.Label(root, text="Enter News URL:", bg="#f5f5f5", font=("Arial", 12)).pack(pady=10)
url_entry = tk.Entry(root, width=90)
url_entry.pack()

tk.Button(root, text="Summarize", command=summarize_article, bg="#4CAF50", fg="white", padx=10, pady=5).pack(pady=10)

title_var = tk.StringVar()
author_var = tk.StringVar()
date_var = tk.StringVar()
sentiment_var = tk.StringVar()

info_frame = tk.Frame(root, bg="#f5f5f5")
info_frame.pack(pady=10)

tk.Label(info_frame, text="Title:", bg="#f5f5f5").grid(row=0, column=0, sticky="e")
tk.Label(info_frame, textvariable=title_var, bg="#f5f5f5", wraplength=600).grid(row=0, column=1)

tk.Label(info_frame, text="Authors:", bg="#f5f5f5").grid(row=1, column=0, sticky="e")
tk.Label(info_frame, textvariable=author_var, bg="#f5f5f5", wraplength=600).grid(row=1, column=1)

tk.Label(info_frame, text="Date:", bg="#f5f5f5").grid(row=2, column=0, sticky="e")
tk.Label(info_frame, textvariable=date_var, bg="#f5f5f5").grid(row=2, column=1)

tk.Label(info_frame, text="Sentiment:", bg="#f5f5f5").grid(row=3, column=0, sticky="e")
tk.Label(info_frame, textvariable=sentiment_var, bg="#f5f5f5").grid(row=3, column=1)

tk.Label(root, text="Summary:", bg="#f5f5f5", font=("Arial", 12)).pack()
summary_text = tk.Text(root, height=15, width=90)
summary_text.pack()

tk.Button(root, text="Export to PDF", command=export_pdf, bg="#2196F3", fg="white", padx=10, pady=5).pack(pady=10)

root.mainloop()