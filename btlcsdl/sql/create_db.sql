-- ...existing code...
CREATE DATABASE IF NOT EXISTS web_xem_phim CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE web_xem_phim;

-- 1) THỰC THỂ MẠNH
CREATE TABLE IF NOT EXISTS GoiCuoc (
    ma_goi INT AUTO_INCREMENT PRIMARY KEY,
    ten_goi VARCHAR(50) NOT NULL UNIQUE,
    gia_tien DECIMAL(10, 2) NOT NULL,
    do_phan_giai VARCHAR(20),
    CONSTRAINT chk_gia_tien CHECK (gia_tien >= 0)
);

CREATE TABLE IF NOT EXISTS NguoiDung (
    ma_nguoi_dung INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    mat_khau VARCHAR(255) NOT NULL,
    ngay_tham_gia DATETIME DEFAULT CURRENT_TIMESTAMP,
    ngay_het_han_goi DATETIME,
    loai VARCHAR(20) DEFAULT 'user',
    ma_goi INT,
    CONSTRAINT fk_nd_goicuoc FOREIGN KEY (ma_goi) REFERENCES GoiCuoc (ma_goi) ON DELETE SET NULL,
    CONSTRAINT chk_loai CHECK (loai IN ('user', 'admin'))
);

CREATE TABLE IF NOT EXISTS Phim (
    ma_phim INT AUTO_INCREMENT PRIMARY KEY,
    ten_phim VARCHAR(255) NOT NULL,
    mo_ta TEXT,
    nam_san_xuat INT,
    quoc_gia VARCHAR(100),
    poster_url VARCHAR(500),
    trailer_url VARCHAR(500),
    tong_so_tap INT DEFAULT 0,
    is_premium BOOLEAN DEFAULT FALSE,
    diem_tb FLOAT DEFAULT 0,
    tong_luot_xem INT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS DienVien (
    ma_dien_vien INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(100) NOT NULL,
    ngay_sinh DATE,
    quoc_tich VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS DaoDien (
    ma_dao_dien INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(100) NOT NULL,
    ngay_sinh DATE,
    quoc_tich VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS TheLoai (
    ma_the_loai INT AUTO_INCREMENT PRIMARY KEY,
    ten_the_loai VARCHAR(50) NOT NULL UNIQUE
);

-- 2) THỰC THỂ YẾU
CREATE TABLE IF NOT EXISTS TapPhim (
    ma_tap INT AUTO_INCREMENT PRIMARY KEY,
    ma_phim INT NOT NULL,
    so_thu_tu INT NOT NULL,
    ten_tap VARCHAR(255),
    thoi_luong INT NOT NULL,
    url_video VARCHAR(500) NOT NULL,
    CONSTRAINT fk_tapphim_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE,
    CONSTRAINT uq_tapphim UNIQUE (ma_phim, so_thu_tu),
    CONSTRAINT chk_thoi_luong CHECK (thoi_luong > 0)
);

-- 3) THỰC THỂ LIÊN KẾT
CREATE TABLE IF NOT EXISTS Phim_TheLoai (
    ma_phim INT,
    ma_the_loai INT,
    PRIMARY KEY (ma_phim, ma_the_loai),
    CONSTRAINT fk_ptl_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE,
    CONSTRAINT fk_ptl_theloai FOREIGN KEY (ma_the_loai) REFERENCES TheLoai (ma_the_loai) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Phim_DienVien (
    ma_phim INT,
    ma_dien_vien INT,
    vai_dien VARCHAR(100),
    PRIMARY KEY (ma_phim, ma_dien_vien),
    CONSTRAINT fk_pdv_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE,
    CONSTRAINT fk_pdv_dienvien FOREIGN KEY (ma_dien_vien) REFERENCES DienVien (ma_dien_vien) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Phim_DaoDien (
    ma_phim INT,
    ma_dao_dien INT,
    PRIMARY KEY (ma_phim, ma_dao_dien),
    CONSTRAINT fk_pdd_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE,
    CONSTRAINT fk_pdd_daodien FOREIGN KEY (ma_dao_dien) REFERENCES DaoDien (ma_dao_dien) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS LichSuXem (
    ma_nguoi_dung INT,
    ma_tap INT,
    moc_thoi_gian INT DEFAULT 0,
    thoi_diem_xem DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ma_nguoi_dung, ma_tap),
    CONSTRAINT fk_lsx_nguoidung FOREIGN KEY (ma_nguoi_dung) REFERENCES NguoiDung (ma_nguoi_dung) ON DELETE CASCADE,
    CONSTRAINT fk_lsx_tapphim FOREIGN KEY (ma_tap) REFERENCES TapPhim (ma_tap) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS DanhGia (
    ma_nguoi_dung INT,
    ma_phim INT,
    diem_so INT NOT NULL,
    binh_luan TEXT,
    thoi_gian DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ma_nguoi_dung, ma_phim),
    CONSTRAINT fk_dg_nguoidung FOREIGN KEY (ma_nguoi_dung) REFERENCES NguoiDung (ma_nguoi_dung) ON DELETE CASCADE,
    CONSTRAINT fk_dg_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE,
    CONSTRAINT chk_diem_so CHECK (diem_so BETWEEN 1 AND 10)
);

CREATE TABLE IF NOT EXISTS DanhSachLuu (
    ma_nguoi_dung INT,
    ma_phim INT,
    thoi_diem_luu DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ma_nguoi_dung, ma_phim),
    CONSTRAINT fk_dsl_nguoidung FOREIGN KEY (ma_nguoi_dung) REFERENCES NguoiDung (ma_nguoi_dung) ON DELETE CASCADE,
    CONSTRAINT fk_dsl_phim FOREIGN KEY (ma_phim) REFERENCES Phim (ma_phim) ON DELETE CASCADE
);

-- 4) TRIGGERS
DELIMITER $$

CREATE TRIGGER before_insert_lichsuxem
BEFORE INSERT ON LichSuXem
FOR EACH ROW
BEGIN
    DECLARE v_is_premium BOOLEAN DEFAULT FALSE;
    DECLARE v_thoi_luong INT DEFAULT 0;
    DECLARE v_ngay_het_han DATETIME;
    DECLARE v_ma_goi INT;

    SELECT p.is_premium, t.thoi_luong
      INTO v_is_premium, v_thoi_luong
    FROM TapPhim t
    JOIN Phim p ON p.ma_phim = t.ma_phim
    WHERE t.ma_tap = NEW.ma_tap;

    SELECT ma_goi, ngay_het_han_goi
      INTO v_ma_goi, v_ngay_het_han
    FROM NguoiDung
    WHERE ma_nguoi_dung = NEW.ma_nguoi_dung;

    IF NEW.moc_thoi_gian < 0 OR NEW.moc_thoi_gian > v_thoi_luong THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Moc thoi gian xem khong hop le';
    END IF;

    IF v_is_premium = TRUE THEN
        IF v_ma_goi IS NULL OR v_ngay_het_han IS NULL OR v_ngay_het_han < NOW() THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tai khoan can goi cuoc con han de xem Premium';
        END IF;
    END IF;
END$$

CREATE TRIGGER before_update_lichsuxem
BEFORE UPDATE ON LichSuXem
FOR EACH ROW
BEGIN
    DECLARE v_thoi_luong INT DEFAULT 0;
    SELECT thoi_luong INTO v_thoi_luong FROM TapPhim WHERE ma_tap = NEW.ma_tap;

    IF NEW.moc_thoi_gian < 0 OR NEW.moc_thoi_gian > v_thoi_luong THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Moc thoi gian xem khong hop le';
    END IF;
END$$

CREATE TRIGGER after_insert_danhgia
AFTER INSERT ON DanhGia
FOR EACH ROW
BEGIN
    UPDATE Phim
    SET diem_tb = COALESCE((SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = NEW.ma_phim), 0)
    WHERE ma_phim = NEW.ma_phim;
END$$

CREATE TRIGGER after_update_danhgia
AFTER UPDATE ON DanhGia
FOR EACH ROW
BEGIN
    UPDATE Phim
    SET diem_tb = COALESCE((SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = NEW.ma_phim), 0)
    WHERE ma_phim = NEW.ma_phim;
END$$

CREATE TRIGGER after_delete_danhgia
AFTER DELETE ON DanhGia
FOR EACH ROW
BEGIN
    UPDATE Phim
    SET diem_tb = COALESCE((SELECT AVG(diem_so) FROM DanhGia WHERE ma_phim = OLD.ma_phim), 0)
    WHERE ma_phim = OLD.ma_phim;
END$$

CREATE TRIGGER after_insert_luotxem
AFTER INSERT ON LichSuXem
FOR EACH ROW
BEGIN
    DECLARE v_ma_phim INT;
    SELECT ma_phim INTO v_ma_phim FROM TapPhim WHERE ma_tap = NEW.ma_tap;
    UPDATE Phim SET tong_luot_xem = tong_luot_xem + 1 WHERE ma_phim = v_ma_phim;
END$$

CREATE TRIGGER after_insert_tapphim
AFTER INSERT ON TapPhim
FOR EACH ROW
BEGIN
    UPDATE Phim SET tong_so_tap = tong_so_tap + 1 WHERE ma_phim = NEW.ma_phim;
END$$

CREATE TRIGGER after_delete_tapphim
AFTER DELETE ON TapPhim
FOR EACH ROW
BEGIN
    UPDATE Phim SET tong_so_tap = tong_so_tap - 1 WHERE ma_phim = OLD.ma_phim;
END$$

DELIMITER ;