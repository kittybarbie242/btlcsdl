from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app) # Allow frontend to communicate with the backend

DB_FILE = "phimhay.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row # Returns results as dictionaries
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# --- MOVIE ROUTES ---

@app.route('/api/movies', methods=['GET'])
def get_movies():
    conn = get_db_connection()
    q = request.args.get('q', '')
    genre = request.args.get('genre', '')
    country = request.args.get('country', '')
    
    query = "SELECT * FROM Phim WHERE 1=1"
    params = []
    
    if q:
        query += " AND (ten_phim LIKE ? OR quoc_gia LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])
    if country:
        query += " AND quoc_gia = ?"
        params.append(country)
    
    movies = conn.execute(query, params).fetchall()
    
    # Process categories for each movie
    result = []
    for m in movies:
        movie_dict = dict(m)
        # Get genres
        genres = conn.execute("""
            SELECT t.ten_the_loai 
            FROM TheLoai t 
            JOIN Phim_TheLoai ptL ON t.ma_the_loai = ptL.ma_the_loai 
            WHERE ptL.ma_phim = ?
        """, (m['ma_phim'],)).fetchall()
        movie_dict['ten_the_loai_list'] = [g['ten_the_loai'] for g in genres]
        result.append(movie_dict)
        
    conn.close()
    return jsonify(result)

@app.route('/api/movies/genres', methods=['GET'])
def get_genres():
    conn = get_db_connection()
    genres = conn.execute("SELECT * FROM TheLoai").fetchall()
    conn.close()
    return jsonify([dict(g) for g in genres])

@app.route('/api/movies/<int:ma_phim>', methods=['GET'])
def get_movie_detail(ma_phim):
    conn = get_db_connection()
    movie = conn.execute("SELECT * FROM Phim WHERE ma_phim = ?", (ma_phim,)).fetchone()
    if not movie:
        conn.close()
        return jsonify({"error": "Movie not found"}), 404
    
    movie_dict = dict(movie)
    
    # Genres
    genres = conn.execute("""
        SELECT t.ma_the_loai, t.ten_the_loai FROM TheLoai t 
        JOIN Phim_TheLoai ptL ON t.ma_the_loai = ptL.ma_the_loai 
        WHERE ptL.ma_phim = ?
    """, (ma_phim,)).fetchall()
    movie_dict['ten_the_loai_list'] = [g['ten_the_loai'] for g in genres]
    movie_dict['the_loai'] = [g['ma_the_loai'] for g in genres]
    
    # Episodes
    episodes = conn.execute("SELECT * FROM TapPhim WHERE ma_phim = ? ORDER BY so_thu_tu", (ma_phim,)).fetchall()
    movie_dict['tap_phim'] = [dict(e) for e in episodes]
    
    # Cast
    cast = conn.execute("""
        SELECT d.*, pd.vai_dien FROM DienVien d
        JOIN Phim_DienVien pd ON d.ma_dien_vien = pd.ma_dien_vien
        WHERE pd.ma_phim = ?
    """, (ma_phim,)).fetchall()
    movie_dict['dien_vien'] = [dict(c) for c in cast]
    
    # Directors
    directors = conn.execute("""
        SELECT d.* FROM DaoDien d
        JOIN Phim_DaoDien pd ON d.ma_dao_dien = pd.ma_dao_dien
        WHERE pd.ma_phim = ?
    """, (ma_phim,)).fetchall()
    movie_dict['dao_dien'] = [dict(d) for d in directors]
    
    # Reviews
    reviews = conn.execute("""
        SELECT d.*, n.ho_ten as ten_user FROM DanhGia d
        JOIN NguoiDung n ON d.ma_nguoi_dung = n.ma_nguoi_dung
        WHERE d.ma_phim = ?
        ORDER BY d.thoi_gian DESC
    """, (ma_phim,)).fetchall()
    movie_dict['danh_gia'] = [dict(r) for r in reviews]
    
    conn.close()
    return jsonify(movie_dict)

# --- AUTH ROUTES ---

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    u = data.get('username')
    p = data.get('password') # In demo we use simple check, in real app we'd hash
    
    conn = get_db_connection()
    user = conn.execute("""
        SELECT n.*, g.ten_goi FROM NguoiDung n
        LEFT JOIN GoiCuoc g ON n.ma_goi = g.ma_goi
        WHERE (n.email = ? OR n.ho_ten = ? OR n.ten_dang_nhap = ?) AND n.mat_khau = ?
    """, (u, u, u, p)).fetchone()
    
    if user:
        user_dict = dict(user)
        del user_dict['mat_khau']
        conn.close()
        return jsonify(user_dict)
    
    conn.close()
    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    ho_ten = (data.get('ho_ten') or '').strip()
    email = (data.get('email') or '').strip()
    ten_dang_nhap = (data.get('ten_dang_nhap') or '').strip()
    mat_khau = (data.get('mat_khau') or '').strip()

    # Validate
    if not ho_ten or not email or not mat_khau:
        return jsonify({"error": "Vui lòng điền đầy đủ thông tin"}), 400
    if len(mat_khau) < 6:
        return jsonify({"error": "Mật khẩu phải có ít nhất 6 ký tự"}), 400

    # Auto-generate username from email if not provided
    if not ten_dang_nhap:
        ten_dang_nhap = email.split('@')[0]

    conn = get_db_connection()
    # Check duplicates
    if conn.execute("SELECT 1 FROM NguoiDung WHERE email = ?", (email,)).fetchone():
        conn.close()
        return jsonify({"error": "Email đã được sử dụng"}), 409
    if conn.execute("SELECT 1 FROM NguoiDung WHERE ten_dang_nhap = ?", (ten_dang_nhap,)).fetchone():
        conn.close()
        return jsonify({"error": "Tên đăng nhập đã tồn tại"}), 409

    try:
        conn.execute("""
            INSERT INTO NguoiDung (ho_ten, email, ten_dang_nhap, mat_khau, loai)
            VALUES (?, ?, ?, ?, 'user')
        """, (ho_ten, email, ten_dang_nhap, mat_khau))
        conn.commit()

        user = conn.execute("""
            SELECT n.*, g.ten_goi FROM NguoiDung n
            LEFT JOIN GoiCuoc g ON n.ma_goi = g.ma_goi
            WHERE n.email = ?
        """, (email,)).fetchone()
        conn.close()

        if user:
            user_dict = dict(user)
            del user_dict['mat_khau']
            return jsonify(user_dict), 201
        return jsonify({"error": "Lỗi không xác định"}), 500
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

@app.route('/api/users/<int:ma_nguoi_dung>/history', methods=['GET'])
def get_user_history(ma_nguoi_dung):
    conn = get_db_connection()
    # Simplified history join for the client
    history = conn.execute("""
        SELECT p.*, l.moc_thoi_gian, t.so_thu_tu as current_tap, t.thoi_luong
        FROM LichSuXem l
        JOIN TapPhim t ON l.ma_tap = t.ma_tap
        JOIN Phim p ON t.ma_phim = p.ma_phim
        WHERE l.ma_nguoi_dung = ?
    """, (ma_nguoi_dung,)).fetchall()
    
    result = []
    for h in history:
        d = dict(h)
        # Calc PCT
        max_sec = d['thoi_luong'] # thoi_luong in DB is seconds (updated in init_db.py)
        d['tien_do_pct'] = int((d['moc_thoi_gian'] / max_sec) * 100) if max_sec > 0 else 0
        result.append(d)
        
    conn.close()
    return jsonify(result)

@app.route('/api/users/<int:ma_nguoi_dung>/upgrade', methods=['POST'])
def upgrade_user(ma_nguoi_dung):
    conn = get_db_connection()
    # Set to Premium for 30 days
    conn.execute("""
        UPDATE NguoiDung 
        SET loai = 'premium', ma_goi = 2, ngay_het_han_goi = datetime('now', '+30 days')
        WHERE ma_nguoi_dung = ?
    """, (ma_nguoi_dung,))
    conn.commit()
    user = conn.execute("""
        SELECT n.*, g.ten_goi FROM NguoiDung n
        LEFT JOIN GoiCuoc g ON n.ma_goi = g.ma_goi
        WHERE n.ma_nguoi_dung = ?
    """, (ma_nguoi_dung,)).fetchone()
    conn.close()
    
    if user:
        u_dict = dict(user)
        if 'mat_khau' in u_dict: del u_dict['mat_khau']
        return jsonify(u_dict)
    return jsonify({"error": "User not found"}), 404

@app.route('/api/users/<int:ma_nguoi_dung>/watchlist', methods=['GET'])
def get_watchlist(ma_nguoi_dung):
    conn = get_db_connection()
    watchlist = conn.execute("""
        SELECT p.* FROM DanhSachLuu d
        JOIN Phim p ON d.ma_phim = p.ma_phim
        WHERE d.ma_nguoi_dung = ?
        ORDER BY d.thoi_diem_luu DESC
    """, (ma_nguoi_dung,)).fetchall()
    conn.close()
    return jsonify([dict(p) for p in watchlist])

# --- USER ACTIVITY ---

@app.route('/api/history', methods=['POST'])
def add_history():
    data = request.json
    conn = get_db_connection()
    try:
        conn.execute("""
            INSERT INTO LichSuXem (ma_nguoi_dung, ma_tap, moc_thoi_gian)
            VALUES (?, ?, ?)
            ON CONFLICT(ma_nguoi_dung, ma_tap) DO UPDATE SET
            moc_thoi_gian = excluded.moc_thoi_gian,
            thoi_diem_xem = datetime('now','localtime')
        """, (data['ma_nguoi_dung'], data['ma_tap'], data['moc_thoi_gian']))
        conn.commit()
    except sqlite3.IntegrityError as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()
    return jsonify({"status": "success"})

@app.route('/api/reviews', methods=['POST'])
def add_review():
    data = request.json
    conn = get_db_connection()
    try:
        conn.execute("""
            INSERT INTO DanhGia (ma_nguoi_dung, ma_phim, diem_so, binh_luan)
            VALUES (?, ?, ?, ?)
        """, (data['ma_nguoi_dung'], data['ma_phim'], data['diem_so'], data['binh_luan']))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "You already reviewed this movie"}), 400
    finally:
        conn.close()
    return jsonify({"status": "success"})

@app.route('/api/lists/toggle', methods=['POST'])
def toggle_list():
    data = request.json
    conn = get_db_connection()
    exists = conn.execute("SELECT 1 FROM DanhSachLuu WHERE ma_nguoi_dung = ? AND ma_phim = ?", 
                          (data['ma_nguoi_dung'], data['ma_phim'])).fetchone()
    if exists:
        conn.execute("DELETE FROM DanhSachLuu WHERE ma_nguoi_dung = ? AND ma_phim = ?", 
                     (data['ma_nguoi_dung'], data['ma_phim']))
        status = False
    else:
        conn.execute("INSERT INTO DanhSachLuu (ma_nguoi_dung, ma_phim) VALUES (?, ?)", 
                     (data['ma_nguoi_dung'], data['ma_phim']))
        status = True
    conn.commit()
    conn.close()
    return jsonify({"status": status})

@app.route('/api/lists/check', methods=['POST'])
def check_list():
    data = request.json
    conn = get_db_connection()
    exists = conn.execute("SELECT 1 FROM DanhSachLuu WHERE ma_nguoi_dung = ? AND ma_phim = ?", 
                          (data['ma_nguoi_dung'], data['ma_phim'])).fetchone()
    conn.close()
    return jsonify({"status": bool(exists)})

# --- ADMIN CRUD ---

@app.route('/api/admin/metadata', methods=['GET'])
def get_admin_metadata():
    conn = get_db_connection()
    genres = conn.execute("SELECT * FROM TheLoai ORDER BY ten_the_loai").fetchall()
    actors = conn.execute("SELECT * FROM DienVien ORDER BY ho_ten").fetchall()
    directors = conn.execute("SELECT * FROM DaoDien ORDER BY ho_ten").fetchall()
    conn.close()
    return jsonify({
        "genres": [dict(g) for g in genres],
        "actors": [dict(a) for a in actors],
        "directors": [dict(d) for d in directors]
    })

@app.route('/api/admin/movies', methods=['GET'])
def admin_list_movies():
    conn = get_db_connection()
    q = request.args.get('q', '').strip().upper()
    
    query = "SELECT * FROM Phim"
    params = []
    if q:
        # Smart ID detection: convert PH-004 to 4
        clean_id = q[3:] if q.startswith('PH-') else q
        if clean_id.isdigit():
            query += " WHERE ma_phim = ?"
            params.append(int(clean_id))
        else:
            query += " WHERE UPPER(ten_phim) LIKE ? OR UPPER(quoc_gia) LIKE ?"
            params.extend([f"%{q}%", f"%{q}%"])
    
    movies = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(m) for m in movies])

@app.route('/api/admin/movies', methods=['POST'])
def add_movie():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Phim (ten_phim, mo_ta, nam_san_xuat, quoc_gia, poster_url, trailer_url, tong_so_tap, is_premium)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (data['ten_phim'], data['mo_ta'], data['nam_san_xuat'], data['quoc_gia'], 
              data['poster_url'], data.get('trailer_url',''), data.get('tong_so_tap',1), data['is_premium']))
        ma_phim = cursor.lastrowid
        conn.commit()
        return jsonify({"ma_phim": ma_phim, "status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

@app.route('/api/admin/movies/<int:ma_phim>', methods=['GET', 'PUT', 'DELETE'])
def movie_crud(ma_phim):
    conn = get_db_connection()
    if request.method == 'GET':
        movie = conn.execute("SELECT * FROM Phim WHERE ma_phim = ?", (ma_phim,)).fetchone()
        if not movie: return jsonify({"error": "Not found"}), 404
        m_dict = dict(movie)
        
        # Get related IDs for Genres
        m_dict['genres'] = [r['ma_the_loai'] for r in conn.execute("SELECT ma_the_loai FROM Phim_TheLoai WHERE ma_phim=?", (ma_phim,)).fetchall()]
        
        # Get Directors with Names
        m_dict['dao_dien'] = [dict(r) for r in conn.execute("""
            SELECT d.ma_dao_dien, d.ho_ten FROM DaoDien d
            JOIN Phim_DaoDien pd ON d.ma_dao_dien = pd.ma_dao_dien
            WHERE pd.ma_phim = ?
        """, (ma_phim,)).fetchall()]
        
        # Get Cast with Names and Roles
        m_dict['dien_vien'] = [dict(r) for r in conn.execute("""
            SELECT d.ma_dien_vien, d.ho_ten, pd.vai_dien FROM DienVien d
            JOIN Phim_DienVien pd ON d.ma_dien_vien = pd.ma_dien_vien
            WHERE pd.ma_phim = ?
        """, (ma_phim,)).fetchall()]
        
        # Get Episodes
        m_dict['episodes'] = [dict(r) for r in conn.execute("SELECT * FROM TapPhim WHERE ma_phim=? ORDER BY so_thu_tu", (ma_phim,)).fetchall()]
        
        conn.close()
        return jsonify(m_dict)

    if request.method == 'DELETE':
        conn.execute("DELETE FROM Phim WHERE ma_phim = ?", (ma_phim,))
        conn.commit()
        conn.close()
        return jsonify({"status": "deleted"})
    
    if request.method == 'PUT':
        data = request.json
        try:
            # 1. Update basic info
            conn.execute("""
                UPDATE Phim 
                SET ten_phim=?, mo_ta=?, nam_san_xuat=?, quoc_gia=?, poster_url=?, is_premium=?
                WHERE ma_phim=?
            """, (data['ten_phim'], data['mo_ta'], data['nam_san_xuat'], data['quoc_gia'], 
                  data['poster_url'], data['is_premium'], ma_phim))
            
            # 2. Update Genres
            if 'genres' in data:
                conn.execute("DELETE FROM Phim_TheLoai WHERE ma_phim=?", (ma_phim,))
                for gid in data['genres']:
                    conn.execute("INSERT INTO Phim_TheLoai (ma_phim, ma_the_loai) VALUES (?,?)", (ma_phim, gid))
            
            # 3. Update Directors (Using names)
            if 'directors' in data:
                conn.execute("DELETE FROM Phim_DaoDien WHERE ma_phim=?", (ma_phim,))
                # data['directors'] is now a list of strings (names)
                for dname in data['directors']:
                    dname = dname.strip()
                    if not dname: continue
                    # Find or Create
                    d = conn.execute("SELECT ma_dao_dien FROM DaoDien WHERE ho_ten=?", (dname,)).fetchone()
                    if d:
                        did = d['ma_dao_dien']
                    else:
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO DaoDien (ho_ten) VALUES (?)", (dname,))
                        did = cursor.lastrowid
                    conn.execute("INSERT INTO Phim_DaoDien (ma_phim, ma_dao_dien) VALUES (?,?)", (ma_phim, did))
            
            # 4. Update Cast (Using name + role)
            if 'cast' in data:
                conn.execute("DELETE FROM Phim_DienVien WHERE ma_phim=?", (ma_phim,))
                # data['cast'] is now [{ho_ten, vai_dien}, ...]
                for actor in data['cast']:
                    aname = actor.get('ho_ten','').strip()
                    if not aname: continue
                    # Find or Create
                    a = conn.execute("SELECT ma_dien_vien FROM DienVien WHERE ho_ten=?", (aname,)).fetchone()
                    if a:
                        aid = a['ma_dien_vien']
                    else:
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO DienVien (ho_ten) VALUES (?)", (aname,))
                        aid = cursor.lastrowid
                    conn.execute("INSERT INTO Phim_DienVien (ma_phim, ma_dien_vien, vai_dien) VALUES (?,?,?)", 
                                 (ma_phim, aid, actor.get('vai_dien','')))
            
            # 5. Update Episodes
            if 'episodes' in data:
                conn.execute("DELETE FROM TapPhim WHERE ma_phim=?", (ma_phim,))
                for ep in data['episodes']:
                    conn.execute("""
                        INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) 
                        VALUES (?,?,?,?,?)
                    """, (ma_phim, ep['so_thu_tu'], ep.get('ten_tap',''), ep['thoi_luong'], ep['url_video']))
                conn.execute("UPDATE Phim SET tong_so_tap = ? WHERE ma_phim = ?", (len(data['episodes']), ma_phim))

            conn.commit()
            return jsonify({"status": "updated"})
        except Exception as e:
            conn.rollback()
            return jsonify({"error": str(e)}), 500
        finally:
            conn.close()

@app.route('/api/admin/users', methods=['GET'])
def admin_list_users():
    conn = get_db_connection()
    q = request.args.get('q', '').strip().upper()
    
    query = "SELECT n.*, g.ten_goi FROM NguoiDung n LEFT JOIN GoiCuoc g ON n.ma_goi = g.ma_goi"
    params = []
    if q:
        # Smart ID detection: convert ND-001 to 1
        clean_id = q[3:] if q.startswith('ND-') else q
        if clean_id.isdigit():
            query += " WHERE n.ma_nguoi_dung = ?"
            params.append(int(clean_id))
        else:
            query += " WHERE n.ho_ten LIKE ? OR n.email LIKE ? OR n.ten_dang_nhap LIKE ?"
            params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
            
    users = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])

@app.route('/api/admin/users/<int:ma_nguoi_dung>', methods=['PUT', 'DELETE'])
def user_crud(ma_nguoi_dung):
    conn = get_db_connection()
    if request.method == 'DELETE':
        conn.execute("DELETE FROM NguoiDung WHERE ma_nguoi_dung = ?", (ma_nguoi_dung,))
        conn.commit()
        conn.close()
        return jsonify({"status": "deleted"})
    if request.method == 'PUT':
        data = request.json
        if 'loai' in data: conn.execute("UPDATE NguoiDung SET loai = ? WHERE ma_nguoi_dung = ?", (data['loai'], ma_nguoi_dung))
        if 'ma_goi' in data: conn.execute("UPDATE NguoiDung SET ma_goi = ? WHERE ma_nguoi_dung = ?", (data['ma_goi'], ma_nguoi_dung))
        conn.commit()
        conn.close()
        return jsonify({"status": "updated"})

# --- PERSONNEL CRUD ---

@app.route('/api/admin/actors', methods=['GET', 'POST'])
def crud_actors():
    conn = get_db_connection()
    if request.method == 'POST':
        data = request.json
        conn.execute("INSERT INTO DienVien (ho_ten, quoc_tich) VALUES (?,?)", (data['ho_ten'], data.get('quoc_tich','')))
        conn.commit()
    actors = conn.execute("SELECT * FROM DienVien ORDER BY ma_dien_vien DESC").fetchall()
    conn.close()
    return jsonify([dict(a) for a in actors])

@app.route('/api/admin/directors', methods=['GET', 'POST'])
def crud_directors():
    conn = get_db_connection()
    if request.method == 'POST':
        data = request.json
        conn.execute("INSERT INTO DaoDien (ho_ten, quoc_tich) VALUES (?,?)", (data['ho_ten'], data.get('quoc_tich','')))
        conn.commit()
    directors = conn.execute("SELECT * FROM DaoDien ORDER BY ma_dao_dien DESC").fetchall()
    conn.close()
    return jsonify([dict(d) for d in directors])

# --- STATISTICS & SETTINGS ---

@app.route('/api/admin/stats', methods=['GET'])
def admin_get_stats():
    conn = get_db_connection()
    # 1. Total Stats
    total_users = conn.execute("SELECT COUNT(*) as count FROM NguoiDung").fetchone()['count']
    premium_users = conn.execute("SELECT COUNT(*) as count FROM NguoiDung WHERE ma_goi = 2").fetchone()['count']
    total_views = conn.execute("SELECT SUM(tong_luot_xem) as count FROM Phim").fetchone()['count'] or 0
    
    # 2. Revenue Estimate
    rev_row = conn.execute("SELECT SUM(g.gia_tien) as total FROM NguoiDung n JOIN GoiCuoc g ON n.ma_goi = g.ma_goi").fetchone()
    total_revenue = rev_row['total'] if rev_row and rev_row['total'] else 0
    
    # 3. Top 5 Movies
    top_movies = conn.execute("SELECT ten_phim, tong_luot_xem, diem_tb FROM Phim ORDER BY tong_luot_xem DESC LIMIT 5").fetchall()
    
    # 4. User Distribution
    dist = conn.execute("SELECT ten_goi, COUNT(n.ma_nguoi_dung) as count FROM GoiCuoc g LEFT JOIN NguoiDung n ON g.ma_goi = n.ma_goi GROUP BY g.ma_goi").fetchall()
    
    conn.close()
    return jsonify({
        "total_users": total_users,
        "premium_users": premium_users,
        "total_views": total_views,
        "total_revenue": total_revenue,
        "top_movies": [dict(m) for m in top_movies],
        "user_dist": [dict(d) for d in dist]
    })

@app.route('/api/admin/genres', methods=['GET', 'POST', 'PUT', 'DELETE'])
@app.route('/api/admin/genres/<int:id>', methods=['PUT', 'DELETE'])
def admin_genres_crud(id=None):
    conn = get_db_connection()
    if request.method == 'GET':
        genres = conn.execute("SELECT g.*, (SELECT COUNT(*) FROM Phim_TheLoai WHERE ma_the_loai = g.ma_the_loai) as movie_count FROM TheLoai g").fetchall()
        conn.close()
        return jsonify([dict(g) for g in genres])
        
    if request.method == 'POST':
        data = request.json
        try:
            conn.execute("INSERT INTO TheLoai (ten_the_loai) VALUES (?)", (data['ten_the_loai'],))
            conn.commit()
            return jsonify({"status": "created"})
        except Exception as e: return jsonify({"error": str(e)}), 400
        finally: conn.close()

    if request.method == 'PUT':
        data = request.json
        conn.execute("UPDATE TheLoai SET ten_the_loai = ? WHERE ma_the_loai = ?", (data['ten_the_loai'], id))
        conn.commit()
        conn.close()
        return jsonify({"status": "updated"})

    if request.method == 'DELETE':
        in_use = conn.execute("SELECT 1 FROM Phim_TheLoai WHERE ma_the_loai = ?", (id,)).fetchone()
        if in_use: return jsonify({"error": "Genre in use"}), 400
        conn.execute("DELETE FROM TheLoai WHERE ma_the_loai = ?", (id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "deleted"})

@app.route('/api/admin/reviews', methods=['GET', 'DELETE'])
@app.route('/api/admin/reviews/<int:u_id>/<int:p_id>', methods=['DELETE'])
def admin_reviews_crud(u_id=None, p_id=None):
    conn = get_db_connection()
    if request.method == 'GET':
        reviews = conn.execute("""
            SELECT d.*, n.ho_ten, p.ten_phim FROM DanhGia d
            JOIN NguoiDung n ON d.ma_nguoi_dung = n.ma_nguoi_dung
            JOIN Phim p ON d.ma_phim = p.ma_phim
            ORDER BY d.thoi_gian DESC
        """).fetchall()
        conn.close()
        return jsonify([dict(r) for r in reviews])
        
    if request.method == 'DELETE':
        conn.execute("DELETE FROM DanhGia WHERE ma_nguoi_dung = ? AND ma_phim = ?", (u_id, p_id))
        conn.commit()
        conn.close()
        return jsonify({"status": "deleted"})

@app.route('/api/admin/packages', methods=['GET', 'PUT'])
@app.route('/api/admin/packages/<int:id>', methods=['PUT'])
def admin_packages_crud(id=None):
    conn = get_db_connection()
    if request.method == 'GET':
        pkgs = conn.execute("SELECT * FROM GoiCuoc").fetchall()
        conn.close()
        return jsonify([dict(p) for p in pkgs])
        
    if request.method == 'PUT':
        data = request.json
        conn.execute("UPDATE GoiCuoc SET gia_tien = ?, do_phan_giai = ? WHERE ma_goi = ?", 
                     (data['gia_tien'], data['do_phan_giai'], id))
        conn.commit()
        conn.close()
        return jsonify({"status": "updated"})

if __name__ == '__main__':
    app.run(port=5000, debug=True)
