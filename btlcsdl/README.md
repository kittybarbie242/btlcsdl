# PhimHay.VN — Web Xem Phim Trực Tuyến

**Bài tập lớn môn Cơ Sở Dữ Liệu**

## Yêu cầu hệ thống

- **Python 3.8+** — Kiểm tra: `python --version`
  - Nếu chưa có: tải tại [python.org](https://www.python.org/downloads/)
- **Thư viện Flask** — Cài tự động khi chạy `run.bat`, hoặc cài thủ công:
  ```bash
  pip install flask flask-cors
  ```

---

## Cách khởi động server

### Double-click file `run.bat`

1. Mở thư mục `btlcsdl` → **double-click** vào file **`run.bat`**
   - Nếu mở ra Notepad thay vì chạy → chuột phải → **Open / Run as administrator**
2. Script tự động:
   - Khởi động **Backend** (Flask + SQLite, port 5000)
   - Khởi động **Frontend** (HTTP Server, port 8000)
   - Mở trình duyệt tại **http://localhost:8000**
3. **Không tắt** cửa sổ CMD khi đang dùng web
4. Nhấn phím bất kỳ trong CMD để tắt toàn bộ server

---

## Tài khoản demo

| Tài khoản | Mật khẩu | Quyền |
|---|---|---|
| `admin@phimhay.vn` | `admin123` | Quản trị viên (Admin) |
| `user01@gmail.com` | `pass01` | Premium |
| `user02@gmail.com` | `pass02` | Miễn phí |

Có thể đăng ký tài khoản mới tại trang Đăng nhập → tab **Đăng ký**

---

## Cấu trúc thư mục

```
btlcsdl/
├── run.bat                ← Chạy web (double-click)
├── app_server.py          ← Backend Flask (API server, port 5000)
├── init_db.py             ← Khởi tạo dữ liệu mẫu vào SQLite
├── phimhay.db             ← Database SQLite (tự tạo khi chạy)
├── requirements.txt       ← Danh sách thư viện Python
├── install.cmd            ← Script cài đặt thư viện
├── README.md              ← File hướng dẫn này
│
├── sql/
│   ├── create_db.sql      ← Script tạo CSDL MySQL (dùng cho báo cáo)
│   └── sample_data.sql    ← Dữ liệu mẫu
│
└── web/                   ← Frontend (HTML/CSS/JS)
    ├── index.html         ← Trang chủ
    ├── movie.html         ← Chi tiết phim
    ├── watch.html         ← Xem phim
    ├── login.html         ← Đăng nhập / Đăng ký
    ├── search.html        ← Tìm kiếm phim
    ├── admin.html         ← Bảng điều khiển quản trị
    ├── css/style.css      ← Giao diện
    └── js/app.js          ← Logic frontend (API client)
```

---

## Kiến trúc hệ thống

```
┌──────────────────┐     HTTP API      ┌──────────────────┐
│    Frontend      │ ◄──────────────► │    Backend        │
│  (HTML/CSS/JS)   │   localhost:5000  │  (Flask/Python)   │
│  localhost:8000   │                  │  app_server.py    │
└──────────────────┘                  └────────┬─────────┘
                                               │
                                        ┌──────┴──────┐
                                        │   SQLite    │
                                        │ phimhay.db  │
                                        └─────────────┘
```

---

## 🗄️ Cơ sở dữ liệu

### SQLite (dùng khi chạy web)
- Database file: `phimhay.db` — tự động tạo bởi `init_db.py`
- Gồm **13 bảng**: GoiCuoc, NguoiDung, Phim, DienVien, DaoDien, TheLoai, TapPhim, Phim_TheLoai, Phim_DienVien, Phim_DaoDien, LichSuXem, DanhGia, DanhSachLuu

### MySQL (dùng cho báo cáo)
```bash
mysql -u root -p < sql/create_db.sql
mysql -u root -p web_xem_phim < sql/sample_data.sql
```

---

## Chức năng chính

- Xem danh sách phim, tìm kiếm, lọc theo thể loại/quốc gia
- Xem phim (YouTube trailer), theo dõi lịch sử xem
- Đánh giá & bình luận phim
- Lưu phim vào danh sách yêu thích
- Nâng cấp gói Premium
- Đăng ký / Đăng nhập tài khoản
- Trang quản trị (Admin): quản lý phim, người dùng, thể loại, đánh giá, thống kê

---

*Note: Web cần kết nối internet để tải poster phim và xem trailer YouTube.*
