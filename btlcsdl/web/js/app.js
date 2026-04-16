// ===================================================
// PhimHay.VN — API Client Layer (Kết nối SQLite Backend)
// ===================================================

const API_BASE = 'http://localhost:5000/api';

const DB = {
  currentUser: null,
  theLoai: [], // Khởi tạo rống, sẽ load từ API

  async init() {
    // Load genres once
    try {
      const resp = await fetch(`${API_BASE}/movies/genres`); // Cần thêm endpoint này
      if (resp.ok) this.theLoai = await resp.json();
    } catch(e) { console.error("API Init Error:", e); }
    
    // Hydrate user
    const saved = sessionStorage.getItem('currentUser');
    if (saved) this.currentUser = JSON.parse(saved);
  },

  async getMovies(params = {}) {
    const qs = new URLSearchParams(params).toString();
    const resp = await fetch(`${API_BASE}/movies?${qs}`);
    return await resp.json();
  },

  async getPhimWithTheLoai(ma_phim) {
    const resp = await fetch(`${API_BASE}/movies/${ma_phim}`);
    if (!resp.ok) return null;
    return await resp.json();
  },

  async searchPhim(query) {
    return this.getMovies({ q: query });
  },

  async login(username, password) {
    const resp = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    if (resp.ok) {
      const user = await resp.json();
      this.currentUser = user;
      sessionStorage.setItem('currentUser', JSON.stringify(user));
      return user;
    }
    return null;
  },

  async register(ho_ten, email, mat_khau) {
    const resp = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ho_ten, email, mat_khau })
    });
    const data = await resp.json();
    if (resp.ok) {
      this.currentUser = data;
      sessionStorage.setItem('currentUser', JSON.stringify(data));
      return { success: true, user: data };
    }
    return { success: false, error: data.error || 'Đăng ký thất bại' };
  },

  async addDanhGia(ma_phim, diem_so, binh_luan) {
    if (!this.currentUser) return false;
    const resp = await fetch(`${API_BASE}/reviews`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ma_nguoi_dung: this.currentUser.ma_nguoi_dung,
        ma_phim, diem_so, binh_luan
      })
    });
    return resp.ok;
  },

  async addLichSuXem(ma_tap, moc_thoi_gian = 0) {
    if (!this.currentUser) return false;
    const resp = await fetch(`${API_BASE}/history`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ma_nguoi_dung: this.currentUser.ma_nguoi_dung,
        ma_tap, moc_thoi_gian
      })
    });
    if (!resp.ok) {
        const err = await resp.json();
        if (err.error && err.error.includes('Premium')) return 'premium_required';
        return false;
    }
    return true;
  },

  async getLichSuXem() {
    if (!this.currentUser) return [];
    const resp = await fetch(`${API_BASE}/users/${this.currentUser.ma_nguoi_dung}/history`);
    return resp.ok ? await resp.json() : [];
  },

  async getWatchlist() {
    if (!this.currentUser) return [];
    const resp = await fetch(`${API_BASE}/users/${this.currentUser.ma_nguoi_dung}/watchlist`);
    return resp.ok ? await resp.json() : [];
  },

  // Helpers remain sync but logic inside might change
  canWatchPremium(user) {
    if (!user) return false;
    if (user.loai === 'admin') return true;
    if (!user.ngay_het_han_goi) return false;
    return new Date(user.ngay_het_han_goi) >= new Date();
  },

  async toggleLuuPhim(ma_phim) {
    if (!this.currentUser) return false;
    const resp = await fetch(`${API_BASE}/lists/toggle`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ma_nguoi_dung: this.currentUser.ma_nguoi_dung, ma_phim })
    });
    return resp.ok ? (await resp.json()).status : false;
  },

  async checkLuuPhim(ma_phim) {
    if (!this.currentUser) return false;
    const resp = await fetch(`${API_BASE}/lists/check`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ma_nguoi_dung: this.currentUser.ma_nguoi_dung, ma_phim })
    });
    return resp.ok ? (await resp.json()).status : false;
  },

  // Admin extensions
  async adminAddMovie(movie) {
    const resp = await fetch(`${API_BASE}/admin/movies`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(movie)
    });
    return resp.ok ? await resp.json() : null;
  },

  async adminListUsers() {
    const resp = await fetch(`${API_BASE}/admin/users`);
    return resp.ok ? await resp.json() : [];
  }
};

// --- Initialization ---
// We can't use top-level await easily in all browsers without modules, 
// so we'll call DB.init() in the pages.

// ===================================================
// UI Utilities (Giữ nguyên logic cũ)
// ===================================================

function showToast(msg, icon = '✅') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast'; t.className = 'toast';
    document.body.appendChild(t);
  }
  t.innerHTML = `<span class="toast-icon">${icon}</span><span class="toast-text">${msg}</span>`;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 3000);
}

function renderStars(count, total = 10) {
  return Array.from({ length: total }, (_, i) =>
    `<span class="star${i < Math.round(count) ? ' active' : ''}">★</span>`
  ).join('');
}

function formatDuration(mins) {
  if (!mins) return '';
  const h = Math.floor(mins / 60), m = mins % 60;
  return h > 0 ? `${h}g ${m}p` : `${m} phút`;
}

function formatSeconds(sec) {
  if (!sec && sec !== 0) return '0:00';
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  if (h > 0) return `${h}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
  return `${m}:${String(s).padStart(2,'0')}`;
}

function navigateTo(page, params = {}) {
  const qs = new URLSearchParams(params).toString();
  window.location.href = qs ? `${page}?${qs}` : page;
}

function getParam(key) {
  return new URLSearchParams(window.location.search).get(key);
}

async function upgradeVIP() {
  if (!DB.currentUser) { navigateTo('login.html'); return; }
  // Gọi API nâng cấp (cần thêm endpoint)
  const resp = await fetch(`${API_BASE}/users/${DB.currentUser.ma_nguoi_dung}/upgrade`, { method: 'POST' });
  if (resp.ok) {
    const user = await resp.json();
    DB.currentUser = user;
    sessionStorage.setItem('currentUser', JSON.stringify(user));
    showToast('Nâng cấp Premium thành công! 👑', '✅');
    closeVIPModal();
    setTimeout(() => location.reload(), 1000);
  }
}

function openVIPModal() {
  let m = document.getElementById('vip-modal');
  if (!m) {
    document.body.insertAdjacentHTML('beforeend', `
      <div class="modal-overlay" id="vip-modal">
        <div class="premium-modal">
          <button class="modal-close" onclick="closeVIPModal()">✕</button>
          <div class="premium-icon">👑</div>
          <div class="premium-title">Gói Premium Đặc Quyền</div>
          <div class="premium-desc">
            Nâng cấp ngay để tận hưởng thư viện phim chất lượng cao 4K Ultra HD không giới hạn.<br>
            <strong>99.000 đ / tháng</strong>
          </div>
          <button class="btn-premium" onclick="upgradeVIP()">✨ Xác nhận nâng cấp</button>
        </div>
      </div>
    `);
    m = document.getElementById('vip-modal');
  }
  if (m) {
    m.style.display = 'flex';
    setTimeout(() => m.style.opacity = '1', 10);
  }
}

function closeVIPModal() {
  const m = document.getElementById('vip-modal');
  if (m) {
    m.style.opacity = '0';
    setTimeout(() => m.style.display = 'none', 250);
  }
}

async function playMovie(ma_phim, tap = 1) {
  const phim = await DB.getPhimWithTheLoai(ma_phim);
  if (!phim) return;

  if (phim.is_premium) {
    if (!DB.currentUser) {
      showToast('Vui lòng đăng nhập để xem phim Premium 🔒', '⚠️');
      setTimeout(() => navigateTo('login.html'), 1200);
      return;
    }
    if (!DB.canWatchPremium(DB.currentUser)) {
      openVIPModal();
      return;
    }
  }
  navigateTo('watch.html', { id: ma_phim, tap });
}

function renderMovieCard(phim, tien_do_pct = null) {
  const badgeClass = phim.is_premium ? 'vip' : (phim.tong_so_tap > 1 ? '' : 'movie');
  const badgeText  = phim.is_premium ? '👑 Premium' : (phim.tong_so_tap > 1 ? 'Phim bộ' : 'Phim lẻ');
  const rating = phim.diem_tb > 0 ? (typeof phim.diem_tb === 'number' ? phim.diem_tb.toFixed(1) : phim.diem_tb) : '—';

  const progressBar = tien_do_pct !== null ? `
    <div class="card-progress">
      <div class="card-progress-fill" style="width:${tien_do_pct}%"></div>
    </div>` : '';

  return `
  <div class="movie-card fade-in" onclick="navigateTo('movie.html', {id: ${phim.ma_phim}})">
    <div class="movie-poster-wrap">
      <img class="movie-poster" src="${phim.poster_url}" alt="${phim.ten_phim}"
           loading="lazy" onerror="this.src='https://picsum.photos/seed/${phim.ma_phim}/300/450'">
      <div class="movie-badge ${badgeClass}">${badgeText}</div>
      <div class="movie-rating">★ ${rating}</div>
      ${progressBar}
      <div class="movie-overlay">
        <button class="play-btn" onclick="event.stopPropagation(); playMovie(${phim.ma_phim}, ${phim.current_tap || 1})">▶</button>
      </div>
    </div>
    <div class="movie-info">
      <div class="movie-title">${phim.ten_phim}</div>
      <div class="movie-subtitle">${phim.nam_san_xuat} · ${phim.quoc_gia}</div>
    </div>
  </div>`;
}

// Navbar scroll effect
window.addEventListener('scroll', () => {
  const nav = document.querySelector('.navbar');
  if (nav) nav.classList.toggle('scrolled', window.scrollY > 50);
});

function updateNavUser() {
  const btnLogin       = document.getElementById('btn-login');
  const userContainer  = document.getElementById('user-menu-container');
  const btnUpgrade     = document.getElementById('btn-upgrade-nav');

  if (DB.currentUser) {
    if (btnLogin) btnLogin.style.display = 'none';
    if (userContainer) {
      userContainer.style.display = 'block';
      const nameEl = document.getElementById('user-name-display');
      const roleEl = document.getElementById('user-role-display');
      if (nameEl) nameEl.textContent = DB.currentUser.ho_ten;
      if (roleEl) {
        const isPremium = DB.canWatchPremium(DB.currentUser);
        // Clear existing dynamic links to avoid duplication
        const drp = userContainer.querySelector('.user-dropdown-content');
        if (drp) {
          drp.querySelectorAll('.dynamic-link').forEach(l => l.remove());
          
          if (DB.currentUser.loai === 'admin') {
            roleEl.innerHTML = 'Quyền: <span style="color:var(--accent);font-weight:700">Admin</span>';
            if (btnUpgrade) btnUpgrade.style.display = 'none';
            drp.insertAdjacentHTML('beforeend',
              `<a class="dropdown-item dynamic-link" href="admin.html" style="color:var(--accent);font-weight:bold;">⚙️ Bảng Điều Khiển Admin</a>`);
          } else {
            if (isPremium) {
              roleEl.innerHTML = 'Gói: <span style="color:var(--gold);font-weight:700">Premium 👑</span>';
              if (btnUpgrade) btnUpgrade.style.display = 'none';
            } else {
              roleEl.textContent = 'Gói: Miễn phí';
              if (btnUpgrade) btnUpgrade.style.display = 'inline-block';
            }
            // Add user links
            drp.insertAdjacentHTML('afterbegin', `
              <div class="dynamic-link">
                <a class="dropdown-item" href="index.html#continue-section">🕒 Tiếp tục xem</a>
                <a class="dropdown-item" href="index.html#mylist-section">🔖 Danh sách lưu</a>
                <div style="border-top:1px solid var(--border); margin:5px 0;"></div>
              </div>`);
          }
        }
      }
    }
  } else {
    if (btnLogin) btnLogin.style.display = 'block';
    if (userContainer) userContainer.style.display = 'none';
    if (btnUpgrade) btnUpgrade.style.display = 'inline-block';
  }
}
