-- ============================================================
-- DỮ LIỆU MẪU — HỆ THỐNG WEB XEM PHIM TRỰC TUYẾN
-- Theo schema báo cáo BTL Cơ Sở Dữ Liệu
-- ============================================================

USE web_xem_phim;

-- ============================================================
-- 1. GOI CUOC (Gói cước dịch vụ)
-- ============================================================
INSERT INTO GoiCuoc (ten_goi, gia_tien, do_phan_giai) VALUES
('Miễn phí', 0.00,     '480p'),
('Premium',  99000.00, '4K Ultra HD');

-- ============================================================
-- 2. NGUOI DUNG (Người dùng)
-- Mật khẩu thực tế sẽ được bcrypt hash; đây là dữ liệu demo
-- ma_goi = 1 (Miễn phí), ma_goi = 2 (Premium)
-- ngay_het_han_goi: NULL hoặc đã hết hạn → không xem được Premium
-- ============================================================
INSERT INTO NguoiDung (ho_ten, email, ten_dang_nhap, mat_khau, ngay_tham_gia, ngay_het_han_goi, ma_goi) VALUES
('Quản Trị Viên',   'admin@phimhay.vn', 'admin',  'admin123', '2025-01-01 00:00:00', NULL,                  1),
('Nguyễn Văn An',   'user01@gmail.com', 'user01', 'pass01',   '2026-01-15 09:00:00', '2026-12-31 23:59:59', 2),
('Trần Thị Bình',   'user02@gmail.com', 'user02', 'pass02',   '2026-02-10 10:30:00', NULL,                  1),
('Lê Quốc Cường',   'user03@gmail.com', 'user03', 'pass03',   '2026-03-05 14:00:00', '2026-06-30 23:59:59', 2),
('Phạm Thu Dung',   'user04@gmail.com', 'user04', 'pass04',   '2026-03-20 08:00:00', NULL,                  1);

-- ============================================================
-- 3. PHIM
-- is_premium = TRUE → chỉ tài khoản Premium còn hạn mới xem được
-- diem_tb sẽ được cập nhật tự động bởi TRIGGER after_insert_danhgia
-- ============================================================
INSERT INTO Phim (ten_phim, mo_ta, nam_san_xuat, is_premium, diem_tb, tong_luot_xem, poster_url, trailer_url, quoc_gia, tong_so_tap) VALUES
('Hậu Duệ Mặt Trời',
 'Câu chuyện tình yêu lãng mạn nhưng đầy thử thách giữa một sĩ quan quân đội dũng cảm và một bác sĩ xinh đẹp. Họ gặp nhau trong những hoàn cảnh khó khăn nhất nhưng tình yêu vẫn nảy nở.',
 2016, TRUE,  0, 0,
 'https://picsum.photos/seed/hdmt/300/450',
 'https://www.youtube.com/embed/3mGuqDm5Rrc',
 'Hàn Quốc', 16),

('Chiến Lang 2',
 'Một cựu lính đặc nhiệm đơn thân chiến đấu chống lại lính đánh thuê để giải cứu công dân Trung Quốc tại châu Phi. Bộ phim hành động bom tấn của Trung Quốc.',
 2017, FALSE, 0, 0,
 'https://picsum.photos/seed/cl2/300/450',
 'https://www.youtube.com/embed/aHdNSmQqJDI',
 'Trung Quốc', 1),

('Avengers: Endgame',
 'Sau sự kiện Thanos quét sạch một nửa vũ trụ, các siêu anh hùng còn lại tập hợp lại để thực hiện sứ mệnh cuối cùng - du hành thời gian để thu thập Đá Vô Cực.',
 2019, TRUE,  0, 0,
 'https://picsum.photos/seed/avg/300/450',
 'https://www.youtube.com/embed/TcMBFSGVi1c',
 'Mỹ', 1),

('Bố Già',
 'Câu chuyện cảm động về tình cha con trong gia đình người Việt hiện đại. Người cha già chưa bao giờ được nghe con trai nói "Con yêu ba".',
 2021, FALSE, 0, 0,
 'https://picsum.photos/seed/bgia/300/450',
 'https://www.youtube.com/embed/1hqk_Y8oWQY',
 'Việt Nam', 1),

('Squid Game',
 '456 người mắc nợ tham gia trò chơi sinh tử với giải thưởng 45.6 tỷ won. Đây là bộ phim gây bão toàn cầu khi phát hành trên Netflix năm 2021.',
 2021, TRUE,  0, 0,
 'https://picsum.photos/seed/sqgm/300/450',
 'https://www.youtube.com/embed/oqxAJKy0ii4',
 'Hàn Quốc', 9),

('Itaewon Class',
 'Chàng trai trẻ Park Saeroyi lập nghiệp từ đầu sau khi cha bị giết, vượt qua mọi khó khăn để trả thù và xây dựng đế chế F&B của riêng mình.',
 2020, FALSE, 0, 0,
 'https://picsum.photos/seed/itcl/300/450',
 'https://www.youtube.com/embed/1BEg4wXMhiE',
 'Hàn Quốc', 16),

('Nhà Không Bán',
 'Bộ phim hài hước về cuộc sống gia đình Việt Nam đương đại với những tình huống dở khóc dở cười xoay quanh ngôi nhà chung đầy ắp kỷ niệm.',
 2023, FALSE, 0, 0,
 'https://picsum.photos/seed/nhkb/300/450',
 'https://www.youtube.com/embed/Y6aJCBpVAlk',
 'Việt Nam', 20),

('The Batman',
 'Bruce Wayne đang trong năm thứ hai chiến đấu với tội phạm Gotham khi một tên tội phạm bí ẩn Riddler bắt đầu khủng bố thành phố bằng những câu đố chết người.',
 2022, TRUE,  0, 0,
 'https://picsum.photos/seed/tbmn/300/450',
 'https://www.youtube.com/embed/mqqft2x_Aa4',
 'Mỹ', 1);

-- ============================================================
-- 4. DIEN VIEN
-- ============================================================
INSERT INTO DienVien (ho_ten, ngay_sinh, quoc_tich) VALUES
('Song Joong Ki',      '1985-09-19', 'Hàn Quốc'),
('Song Hye Kyo',       '1981-11-22', 'Hàn Quốc'),
('Robert Downey Jr',   '1965-04-04', 'Mỹ'),
('Scarlett Johansson', '1984-11-22', 'Mỹ'),
('Ngô Kinh',           '1974-04-03', 'Trung Quốc'),
('Park Seo Joon',      '1988-12-16', 'Hàn Quốc'),
('Trấn Thành',         '1987-07-07', 'Việt Nam'),
('Robert Pattinson',   '1986-05-13', 'Anh');

-- ============================================================
-- 5. DAO DIEN
-- ============================================================
INSERT INTO DaoDien (ho_ten, ngay_sinh, quoc_tich) VALUES
('Kim Eun Suk',      '1973-05-15', 'Hàn Quốc'),
('Ngô Kinh',         '1974-04-03', 'Trung Quốc'),
('Anthony Russo',    '1970-02-03', 'Mỹ'),
('Vũ Ngọc Đãng',    '1972-06-10', 'Việt Nam'),
('Hwang Dong Hyuk', '1971-09-17', 'Hàn Quốc'),
('Kim Sung Yoon',    '1975-03-20', 'Hàn Quốc'),
('Bảo Nhân',         '1985-11-01', 'Việt Nam'),
('Matt Reeves',      '1966-04-27', 'Mỹ');

-- ============================================================
-- 6. THE LOAI
-- ============================================================
INSERT INTO TheLoai (ten_the_loai) VALUES
('Hành động'),
('Tình cảm'),
('Hài hước'),
('Kinh dị'),
('Khoa học viễn tưởng'),
('Hoạt hình'),
('Tâm lý'),
('Lịch sử');

-- ============================================================
-- 7. TAP PHIM (1 phim lẻ = 1 tập, thoi_luong quy đổi về giây để khớp mốc thời gian xem)
-- ============================================================
-- Hậu Duệ Mặt Trời (4 tập mẫu)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(1, 1,  'Gặp gỡ định mệnh',   3720, 'https://www.youtube.com/embed/3mGuqDm5Rrc'),
(1, 2,  'Vùng chiến sự',       3480, 'https://www.youtube.com/embed/3mGuqDm5Rrc?start=3720'),
(1, 3,  'Lời thú nhận',        3900, 'https://www.youtube.com/embed/3mGuqDm5Rrc?start=7440'),
(1, 4,  'Nguy hiểm rình rập',  3780, 'https://www.youtube.com/embed/3mGuqDm5Rrc?start=11160');

-- Chiến Lang 2 (phim lẻ - 1 tập)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(2, 1, 'Chiến Lang 2 - Full Movie', 7380, 'https://www.youtube.com/embed/aHdNSmQqJDI');

-- Avengers: Endgame (phim lẻ)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(3, 1, 'Avengers: Endgame - Full Movie', 10860, 'https://www.youtube.com/embed/TcMBFSGVi1c');

-- Bố Già (phim lẻ)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(4, 1, 'Bố Già - Full Movie', 7680, 'https://www.youtube.com/embed/1hqk_Y8oWQY');

-- Squid Game (3 tập mẫu)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(5, 1, 'Red Light, Green Light',        3600, 'https://www.youtube.com/embed/oqxAJKy0ii4'),
(5, 2, 'Hell',                          3780, 'https://www.youtube.com/embed/oqxAJKy0ii4?start=3600'),
(5, 3, 'The Man with the Umbrella',     3600, 'https://www.youtube.com/embed/oqxAJKy0ii4?start=7260');

-- Itaewon Class (2 tập mẫu)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(6, 1, 'Cửa hàng đầu tiên',  4320, 'https://www.youtube.com/embed/1BEg4wXMhiE'),
(6, 2, 'Kẻ thù số một',      4080, 'https://www.youtube.com/embed/1BEg4wXMhiE?start=4320');

-- Nhà Không Bán (2 tập mẫu)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(7, 1, 'Ngôi nhà xưa',       2700, 'https://www.youtube.com/embed/Y6aJCBpVAlk'),
(7, 2, 'Ký ức tuổi thơ',     2820, 'https://www.youtube.com/embed/Y6aJCBpVAlk?start=2700');

-- The Batman (phim lẻ)
INSERT INTO TapPhim (ma_phim, so_thu_tu, ten_tap, thoi_luong, url_video) VALUES
(8, 1, 'The Batman - Full Movie', 10560, 'https://www.youtube.com/embed/mqqft2x_Aa4');

-- ============================================================
-- 8. PHIM_THELOAI (Liên kết Phim ↔ Thể loại)
-- ============================================================
INSERT INTO Phim_TheLoai (ma_phim, ma_the_loai) VALUES
(1, 2), (1, 7),   -- Hậu Duệ Mặt Trời: Tình cảm, Tâm lý
(2, 1),           -- Chiến Lang 2: Hành động
(3, 1), (3, 5),   -- Avengers: Hành động, Khoa học viễn tưởng
(4, 2), (4, 3),   -- Bố Già: Tình cảm, Hài hước
(5, 7), (5, 4),   -- Squid Game: Tâm lý, Kinh dị
(6, 2), (6, 1),   -- Itaewon Class: Tình cảm, Hành động
(7, 3), (7, 2),   -- Nhà Không Bán: Hài hước, Tình cảm
(8, 1), (8, 7);   -- The Batman: Hành động, Tâm lý

-- ============================================================
-- 9. PHIM_DIENVIEN (Liên kết Phim ↔ Diễn viên, với vai diễn)
-- ============================================================
INSERT INTO Phim_DienVien (ma_phim, ma_dien_vien, vai_dien) VALUES
(1, 1, 'Đại úy Yoo Si Jin'),
(1, 2, 'Bác sĩ Kang Mo Yeon'),
(2, 5, 'Leng Feng'),
(3, 3, 'Tony Stark / Iron Man'),
(3, 4, 'Natasha Romanoff / Black Widow'),
(4, 7, 'Ba Sang'),
(5, 1, 'Seong Gi Hun'),
(6, 6, 'Park Saeroyi'),
(7, 7, 'Sang Điền'),
(8, 8, 'Bruce Wayne / Batman');

-- ============================================================
-- 10. PHIM_DAODIEN (Liên kết Phim ↔ Đạo diễn)
-- ============================================================
INSERT INTO Phim_DaoDien (ma_phim, ma_dao_dien) VALUES
(1, 1),   -- Hậu Duệ Mặt Trời: Kim Eun Suk
(2, 2),   -- Chiến Lang 2: Ngô Kinh
(3, 3),   -- Avengers: Endgame: Anthony Russo
(4, 4),   -- Bố Già: Vũ Ngọc Đãng
(5, 5),   -- Squid Game: Hwang Dong Hyuk
(6, 6),   -- Itaewon Class: Kim Sung Yoon
(7, 7),   -- Nhà Không Bán: Bảo Nhân
(8, 8);   -- The Batman: Matt Reeves

-- ============================================================
-- 11. LICH SU XEM
-- moc_thoi_gian tính bằng giây (không phải phần trăm)
-- Ví dụ: 3720 giây = 62 phút (đã xem hết tập 1 của HDMT)
-- Trigger before_insert_lichsuxem sẽ kiểm tra:
--   (a) 0 <= moc_thoi_gian <= thoi_luong
--   (b) Nếu phim Premium → ngay_het_han_goi phải còn hạn
-- ============================================================
-- user02 (ma_nguoi_dung=2, Premium có hạn): đã xem tập 1 HDMT xong, đang xem tập 2
INSERT INTO LichSuXem (ma_nguoi_dung, ma_tap, moc_thoi_gian, thoi_diem_xem) VALUES
(2, 1, 3720, '2026-04-08 21:02:00'),   -- Tập 1 HDMT: 62ph = 3720s (xem xong)
(2, 2, 2610, '2026-04-09 20:45:00');   -- Tập 2 HDMT: dừng ở giây 2610/3480s

-- user02 (ma_nguoi_dung=3, Free): đang xem Chiến Lang 2 (phim miễn phí)
INSERT INTO LichSuXem (ma_nguoi_dung, ma_tap, moc_thoi_gian, thoi_diem_xem) VALUES
(3, 5, 1800, '2026-04-09 21:00:00');   -- Chiến Lang 2 (ma_tap=5): dừng ở giây 1800/7380s

-- user04 (ma_nguoi_dung=5, Premium có hạn): đang xem Avengers
INSERT INTO LichSuXem (ma_nguoi_dung, ma_tap, moc_thoi_gian, thoi_diem_xem) VALUES
(5, 6, 3240, '2026-04-10 19:30:00');   -- Avengers (ma_tap=6): dừng ở giây 3240/10860s

-- ============================================================
-- 12. DANH GIA
-- diem_so từ 1-10 (ràng buộc CHECK + TRIGGER cập nhật diem_tb)
-- Mỗi cặp (ma_nguoi_dung, ma_phim) chỉ được 1 bản ghi
-- ============================================================
INSERT INTO DanhGia (ma_nguoi_dung, ma_phim, diem_so, binh_luan, thoi_gian) VALUES
(2, 1, 10, 'Bộ phim tuyệt vời, diễn xuất rất tốt! Song Joong Ki đẹp trai quá!',  '2026-04-09 21:00:00'),
(2, 5, 8,  'Cốt truyện hấp dẫn, nhiều cảnh rùng rợn nhưng rất cuốn.',            '2026-04-10 08:00:00'),
(3, 5, 9,  'Phim hay nhất năm 2021, xem một mạch hết 9 tập!',                    '2026-04-09 22:00:00'),
(4, 3, 10, 'Endgame xứng đáng là đỉnh của MCU. Cảnh cuối khóc ngất!',            '2026-04-10 20:00:00'),
(5, 4, 9,  'Bố Già làm mình khóc cả rạp. Phim Việt tự hào!',                    '2026-04-10 09:00:00');
-- Sau khi INSERT, TRIGGER after_insert_danhgia sẽ tự cập nhật diem_tb trong bảng Phim
