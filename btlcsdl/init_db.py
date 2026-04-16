import sqlite3
import os
import re

DB_FILE = "phimhay.db"
SCHEMA_FILE = "sql/create_db.sql"
DATA_FILE = "sql/sample_data.sql"

def translate_mysql_to_sqlite(sql):
    # Remove MySQL specific overhead
    sql = re.sub(r'CREATE DATABASE IF NOT EXISTS.*?;', '', sql, flags=re.IGNORECASE | re.DOTALL)
    sql = re.sub(r'USE `?web_xem_phim`?;', '', sql, flags=re.IGNORECASE)
    sql = re.sub(r'CHARACTER SET \w+', '', sql)
    sql = re.sub(r'COLLATE \w+', '', sql)
    
    # AUTO_INCREMENT -> AUTOINCREMENT
    sql = re.sub(r'INT AUTO_INCREMENT PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT', sql, flags=re.IGNORECASE)
    
    # Type replacements
    sql = sql.replace('DECIMAL(10,2)', 'REAL')
    sql = sql.replace('DATETIME DEFAULT CURRENT_TIMESTAMP', "DATETIME DEFAULT (datetime('now','localtime'))")
    sql = sql.replace('BOOLEAN DEFAULT FALSE', 'INTEGER DEFAULT 0')
    sql = sql.replace('BOOLEAN DEFAULT TRUE', 'INTEGER DEFAULT 1')
    
    return sql

def init_db():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Removed existing {DB_FILE}")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    print("Creating tables...")
    with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
        schema_content = f.read()
        
    parts = re.split(r'-- 4\) TRIGGERS', schema_content, flags=re.IGNORECASE)
    table_schema = translate_mysql_to_sqlite(parts[0])
    cursor.executescript(table_schema)
    
    print("Loading sample data...")
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data_content = f.read()
    
    data_content = translate_mysql_to_sqlite(data_content)
    data_content = re.sub(r'--.*', '', data_content)
    cursor.executescript(data_content)

    print("Installing SQLite Triggers (Post-initialization)...")
    triggers = [
        """
        CREATE TRIGGER before_insert_lichsuxem
        BEFORE INSERT ON LichSuXem
        FOR EACH ROW
        BEGIN
            SELECT RAISE(ABORT, 'Moc thoi gian xem khong hop le')
            WHERE NEW.moc_thoi_gian < 0 OR NEW.moc_thoi_gian > (
                SELECT thoi_luong FROM TapPhim WHERE ma_tap = NEW.ma_tap
            );
            
            SELECT RAISE(ABORT, 'Tai khoan can goi cuoc con han de xem Premium')
            WHERE (SELECT p.is_premium FROM TapPhim t JOIN Phim p ON p.ma_phim = t.ma_phim WHERE t.ma_tap = NEW.ma_tap) = 1
            AND (
                SELECT 1 FROM NguoiDung 
                WHERE ma_nguoi_dung = NEW.ma_nguoi_dung 
                AND (ma_goi IS NULL OR ngay_het_han_goi IS NULL OR ngay_het_han_goi < datetime('now'))
            );
        END;
        """,
        """
        CREATE TRIGGER before_update_lichsuxem
        BEFORE UPDATE ON LichSuXem
        FOR EACH ROW
        BEGIN
            SELECT RAISE(ABORT, 'Moc thoi gian xem khong hop le')
            WHERE NEW.moc_thoi_gian < 0 OR NEW.moc_thoi_gian > (
                SELECT thoi_luong FROM TapPhim WHERE ma_tap = NEW.ma_tap
            );
        END;
        """,
        """
        CREATE TRIGGER after_insert_danhgia
        AFTER INSERT ON DanhGia
        FOR EACH ROW
        BEGIN
            UPDATE Phim
            SET diem_tb = (SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = NEW.ma_phim)
            WHERE ma_phim = NEW.ma_phim;
        END;
        """,
        """
        CREATE TRIGGER after_update_danhgia
        AFTER UPDATE ON DanhGia
        FOR EACH ROW
        BEGIN
            UPDATE Phim
            SET diem_tb = (SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = NEW.ma_phim)
            WHERE ma_phim = NEW.ma_phim;
        END;
        """,
        """
        CREATE TRIGGER after_delete_danhgia
        AFTER DELETE ON DanhGia
        FOR EACH ROW
        BEGIN
            UPDATE Phim
            SET diem_tb = COALESCE((SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = OLD.ma_phim), 0)
            WHERE ma_phim = OLD.ma_phim;
        END;
        """,
        """
        CREATE TRIGGER after_insert_luotxem
        AFTER INSERT ON LichSuXem
        FOR EACH ROW
        BEGIN
            UPDATE Phim 
            SET tong_luot_xem = tong_luot_xem + 1 
            WHERE ma_phim = (SELECT ma_phim FROM TapPhim WHERE ma_tap = NEW.ma_tap);
        END;
        """
    ]
    
    for t in triggers:
        cursor.execute(t)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()
