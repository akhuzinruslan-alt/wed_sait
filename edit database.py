import sqlite3

DB_PATH = 'portfolio.db'

def remove_duplicates_by_name():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Оставляем по одной записи на каждое имя (с минимальным ID)
    cursor.execute('''
    DELETE FROM portfolio WHERE uuid = "83db0eea-fcc9-4d0a-a2bb-390aac5b4889";
    
        
    ''')
    conn.commit()
    print(f"Удалено дубликатов: {cursor.rowcount}")
    conn.close()

if __name__ == "__main__":
    remove_duplicates_by_name()


