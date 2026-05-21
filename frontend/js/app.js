/**
 * 宿舍报修管理系统 - 主应用逻辑
 */

// ========== 全局状态 ==========
let currentUser = null;
let currentPage = 'dashboard';
let currentOrderId = null;
let myRepairsPage = 1;
let allRepairsPage = 1;
let maintainersList = [];

// ========== 常量映射 ==========
const CATEGORY_MAP = {
  electrical: '⚡ 电路问题',
  plumbing: '🚰 水管问题',
  furniture: '🪑 家具损坏',
  door_lock: '🔐 门锁问题',
  network: '🌐 网络故障',
  air_condition: '❄️ 空调问题',
  other: '📦 其他',
};

const STATUS_MAP = {
  pending: '待处理',
  assigned: '已分配',
  in_progress: '维修中',
  completed: '已完成',
  cancelled: '已取消',
  rejected: '已驳回',
};

const URGENCY_MAP = {
  low: '一般',
  medium: '较紧急',
  high: '紧急',
  urgent: '非常紧急',
};

const ROLE_MAP = {
  student: '学生',
  admin: '管理员',
  maintainer: '维修人员',
};

// ========== 初始化 ==========
document.addEventListener('DOMContentLoaded', async () => {
  // 检查登录状态
  if (!API.isLoggedIn()) {
    window.location.href = '/index.html';
    return;
  }

  try {
    currentUser = await API.getMe();
    API.setUserInfo(currentUser);
    initUI();

    // 根据角色决定默认页面
    if (currentUser.role === 'admin') {
      switchPage('dashboard');
    } else if (currentUser.role === 'maintainer') {
      switchPage('all-repairs');
    } else {
      switchPage('my-repairs');
    }
  } catch (err) {
    API.clearAuth();
    window.location.href = '/index.html';
  }
});

// ========== UI 初始化 ==========
function initUI() {
  // 更新用户信息
  document.getElementById('userName').textContent = currentUser.real_name;
  document.getElementById('userRole').textContent = ROLE_MAP[currentUser.role] || currentUser.role;
  document.getElementById('userAvatar').textContent = currentUser.real_name.charAt(0);

  // 角色权限控制
  const isAdmin = currentUser.role === 'admin';
  const isMaintainer = currentUser.role === 'maintainer';

  // 管理员和维修员可见"所有工单"
  if (isAdmin || isMaintainer) {
    const allRepairsNav = document.getElementById('navAllRepairs');
    allRepairsNav.style.display = '';
    // 维修人员改为"我的工单"
    if (isMaintainer) {
      allRepairsNav.childNodes[2].textContent = '我的工单'; // 替换文本节点
    }
  }

  // 仅管理员可见: 用户管理、数据概览
  if (isAdmin) {
    document.getElementById('navAdminSection').style.display = '';
  }

  // 非管理员隐藏工作台导航
  if (!isAdmin) {
    // 找到data-page="dashboard"的元素并隐藏
    document.querySelector('.nav-item[data-page="dashboard"]').parentElement.style.display = 'none';
    document.getElementById('statsGrid').style.display = 'none';
  }

  // 管理员不需要"提交报修"和"我的报修"
  if (isAdmin) {
    document.getElementById('navCreateRepair').style.display = 'none';
    document.getElementById('topCreateBtn').style.display = 'none';
    document.getElementById('navMyRepairs').style.display = 'none';
  }

  // 维修员不显示"提交报修"和"我的报修"
  if (isMaintainer) {
    document.getElementById('navCreateRepair').style.display = 'none';
    document.getElementById('topCreateBtn').style.display = 'none';
    document.getElementById('navMyRepairs').style.display = 'none';
  }

  // 非管理员隐藏数据概览统计卡片
  if (!isAdmin) {
    document.getElementById('statsGrid').style.display = 'none';
  }

  // 初始化提交报修表单
  initCreateRepairForm();

  // 初始化个人设置表单
  initProfileForm();

  // 自动填充报修地点
  const locationInput = document.getElementById('repairLocation');
  if (locationInput && currentUser.dorm_building && currentUser.dorm_room) {
    locationInput.value = `${currentUser.dorm_building}${currentUser.dorm_room}室`;
  }
}

// ========== 页面切换 ==========
function switchPage(page) {
  // 隐藏所有页面
  document.querySelectorAll('.page-content > section').forEach(s => s.style.display = 'none');

  // 更新导航高亮
  document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
  const navItem = document.querySelector(`.nav-item[data-page="${page}"]`);
  if (navItem) navItem.classList.add('active');

  // 显示目标页面
  const pageEl = document.getElementById(`page-${page}`);
  if (pageEl) pageEl.style.display = '';

  // 更新标题
  const titles = {
    dashboard: '工作台',
    'my-repairs': '我的报修',
    'create-repair': '提交报修',
    'all-repairs': '所有工单',
    users: '用户管理',
    profile: '个人设置',
  };
  document.getElementById('pageTitle').textContent = titles[page] || page;

  currentPage = page;

  // 关闭移动端侧边栏
  closeSidebar();

  // 加载对应数据
  switch (page) {
    case 'dashboard': loadDashboard(); break;
    case 'my-repairs': loadMyRepairs(); break;
    case 'all-repairs': loadAllRepairs(); break;
    case 'users': loadUsers(); break;
    case 'profile': loadProfile(); break;
  }
}

// ========== 侧边栏 ==========
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebarBackdrop').classList.toggle('show');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebarBackdrop').classList.remove('show');
}
document.getElementById('sidebarBackdrop').addEventListener('click', closeSidebar);

// ========== 工作台 ==========
async function loadDashboard() {
  try {
    const isAdmin = currentUser.role === 'admin';

    // 只有管理员加载统计数据
    if (isAdmin) {
      const stats = await API.getRepairStats();
      document.getElementById('statTotal').textContent = stats.total_orders;
      document.getElementById('statPending').textContent = stats.pending_count;
      document.getElementById('statCompleted').textContent = stats.completed_count;
      document.getElementById('statToday').textContent = stats.today_count;
    }

    // 加载最近工单
    const repairs = await API.getRepairs({ page: 1, page_size: 5 });
    renderRecentOrders(repairs.items);
  } catch (err) {
    Toast.error('加载失败', err.message);
  }
}

function renderRecentOrders(orders) {
  const container = document.getElementById('recentOrdersBody');
  if (!orders || orders.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">📭</div>
        <div class="empty-state-text">暂无报修工单</div>
      </div>
    `;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>工单编号</th>
          <th>报修标题</th>
          <th>类别</th>
          <th>紧急程度</th>
          <th>状态</th>
          <th>提交时间</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        ${orders.map(o => `
          <tr>
            <td style="font-family:monospace;font-size:0.8125rem;color:var(--gray-500);">${o.order_no}</td>
            <td style="font-weight:500;">${escapeHtml(o.title)}</td>
            <td>${CATEGORY_MAP[o.category] || o.category}</td>
            <td><span class="badge badge-urgency-${o.urgency}">${URGENCY_MAP[o.urgency] || o.urgency}</span></td>
            <td><span class="badge badge-${o.status}">${STATUS_MAP[o.status] || o.status}</span></td>
            <td style="font-size:0.8125rem;color:var(--gray-500);">${formatDate(o.created_at)}</td>
            <td>
              <button class="btn btn-ghost btn-sm" onclick="viewOrderDetail(${o.id})">查看</button>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

// ========== 我的报修 ==========
async function loadMyRepairs() {
  const status = document.getElementById('myRepairStatusFilter').value;
  const container = document.getElementById('myRepairsBody');

  // 骨架屏
  container.innerHTML = `
    <div style="padding: 40px 20px;">
      <div class="skeleton skeleton-text" style="width: 90%;"></div>
      <div class="skeleton skeleton-text" style="width: 70%;"></div>
      <div class="skeleton skeleton-text" style="width: 80%;"></div>
    </div>
  `;

  try {
    const result = await API.getRepairs({
      status: status || undefined,
      page: myRepairsPage,
      page_size: 10,
    });
    renderOrdersTable(container, result, false);
  } catch (err) {
    container.innerHTML = `<div class="empty-state"><div class="empty-state-text">加载失败: ${escapeHtml(err.message)}</div></div>`;
  }
}

// ========== 所有工单 (管理员) ==========
async function loadAllRepairs() {
  const status = document.getElementById('allRepairStatusFilter').value;
  const category = document.getElementById('allRepairCategoryFilter').value;
  const container = document.getElementById('allRepairsBody');

  container.innerHTML = `
    <div style="padding: 40px 20px;">
      <div class="skeleton skeleton-text" style="width: 90%;"></div>
      <div class="skeleton skeleton-text" style="width: 70%;"></div>
      <div class="skeleton skeleton-text" style="width: 80%;"></div>
    </div>
  `;

  try {
    const result = await API.getRepairs({
      status: status || undefined,
      category: category || undefined,
      page: allRepairsPage,
      page_size: 10,
    });
    renderOrdersTable(container, result, true);
  } catch (err) {
    container.innerHTML = `<div class="empty-state"><div class="empty-state-text">加载失败: ${escapeHtml(err.message)}</div></div>`;
  }
}

function renderOrdersTable(container, result, showUser) {
  if (!result.items || result.items.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">📭</div>
        <div class="empty-state-text">暂无符合条件的工单</div>
      </div>
    `;
    return;
  }

  const isAdmin = currentUser.role === 'admin';
  const isMaintainer = currentUser.role === 'maintainer';

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>工单编号</th>
          ${showUser ? '<th>报修人</th>' : ''}
          <th>报修标题</th>
          <th>类别</th>
          <th>紧急程度</th>
          <th>状态</th>
          <th>提交时间</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        ${result.items.map(o => `
          <tr>
            <td style="font-family:monospace;font-size:0.8125rem;color:var(--gray-500);">${o.order_no}</td>
            ${showUser ? `<td style="font-weight:500;">${escapeHtml(o.user_name || '-')}</td>` : ''}
            <td style="font-weight:500;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${escapeHtml(o.title)}</td>
            <td>${CATEGORY_MAP[o.category] || o.category}</td>
            <td><span class="badge badge-urgency-${o.urgency}">${URGENCY_MAP[o.urgency] || o.urgency}</span></td>
            <td><span class="badge badge-${o.status}">${STATUS_MAP[o.status] || o.status}</span></td>
            <td style="font-size:0.8125rem;color:var(--gray-500);">${formatDate(o.created_at)}</td>
            <td>
              <div style="display:flex;gap:4px;">
                <button class="btn btn-ghost btn-sm" onclick="viewOrderDetail(${o.id})">查看</button>
                ${(isAdmin || isMaintainer) && o.status !== 'completed' && o.status !== 'cancelled' ?
      `<button class="btn btn-outline btn-sm" onclick="openProcessModal(${o.id})">处理</button>` : ''}
                ${!showUser && o.status === 'pending' ?
      `<button class="btn btn-ghost btn-sm" style="color:var(--danger);" onclick="cancelOrder(${o.id})">取消</button>` : ''}
              </div>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
    ${renderPagination(result.total, result.page, result.page_size, showUser ? 'allRepairs' : 'myRepairs')}
  `;
}

// ========== 分页 ==========
function renderPagination(total, page, pageSize, type) {
  const totalPages = Math.ceil(total / pageSize);
  if (totalPages <= 1) return '';

  let html = '<div class="pagination">';
  html += `<button class="page-btn" ${page <= 1 ? 'disabled' : ''} onclick="changePage('${type}', ${page - 1})">‹</button>`;

  for (let i = 1; i <= totalPages; i++) {
    if (i === 1 || i === totalPages || (i >= page - 2 && i <= page + 2)) {
      html += `<button class="page-btn ${i === page ? 'active' : ''}" onclick="changePage('${type}', ${i})">${i}</button>`;
    } else if (i === page - 3 || i === page + 3) {
      html += '<span style="padding:0 4px;color:var(--gray-400);">...</span>';
    }
  }

  html += `<button class="page-btn" ${page >= totalPages ? 'disabled' : ''} onclick="changePage('${type}', ${page + 1})">›</button>`;
  html += '</div>';
  return html;
}

function changePage(type, page) {
  if (type === 'myRepairs') {
    myRepairsPage = page;
    loadMyRepairs();
  } else {
    allRepairsPage = page;
    loadAllRepairs();
  }
}

// ========== 工单详情 ==========
async function viewOrderDetail(id) {
  try {
    const order = await API.getRepairDetail(id);
    currentOrderId = id;

    document.getElementById('detailModalTitle').textContent = `工单详情 - ${order.order_no}`;
    document.getElementById('detailModalBody').innerHTML = `
      <div class="detail-grid">
        <div class="detail-item">
          <div class="detail-label">报修标题</div>
          <div class="detail-value">${escapeHtml(order.title)}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">工单编号</div>
          <div class="detail-value" style="font-family:monospace;">${order.order_no}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">报修类别</div>
          <div class="detail-value">${CATEGORY_MAP[order.category] || order.category}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">紧急程度</div>
          <div class="detail-value"><span class="badge badge-urgency-${order.urgency}">${URGENCY_MAP[order.urgency] || order.urgency}</span></div>
        </div>
        <div class="detail-item">
          <div class="detail-label">当前状态</div>
          <div class="detail-value"><span class="badge badge-${order.status}">${STATUS_MAP[order.status] || order.status}</span></div>
        </div>
        <div class="detail-item">
          <div class="detail-label">报修地点</div>
          <div class="detail-value">${escapeHtml(order.location)}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">报修人</div>
          <div class="detail-value">${escapeHtml(order.user_name || '-')}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">维修人员</div>
          <div class="detail-value">${escapeHtml(order.assignee_name || '未指派')}</div>
        </div>
        <div class="detail-item detail-full">
          <div class="detail-label">问题描述</div>
          <div class="detail-value" style="line-height:1.7;">${escapeHtml(order.description)}</div>
        </div>
        ${order.admin_remark ? `
        <div class="detail-item detail-full">
          <div class="detail-label">备注</div>
          <div class="detail-value" style="color:var(--info);">${escapeHtml(order.admin_remark)}</div>
        </div>` : ''}
        ${order.feedback ? `
        <div class="detail-item detail-full">
          <div class="detail-label">用户反馈</div>
          <div class="detail-value" style="color:var(--success);">${escapeHtml(order.feedback)}</div>
        </div>` : ''}
        <div class="detail-item">
          <div class="detail-label">提交时间</div>
          <div class="detail-value" style="font-size:0.875rem;">${formatDate(order.created_at)}</div>
        </div>
        <div class="detail-item">
          <div class="detail-label">完成时间</div>
          <div class="detail-value" style="font-size:0.875rem;">${order.resolved_at ? formatDate(order.resolved_at) : '-'}</div>
        </div>
      </div>
    `;

    // 底部按钮
    let footerHtml = '';
    if (order.status === 'completed' && order.user_id === currentUser.id && !order.feedback) {
      footerHtml = `
        <div style="width:100%;">
          <div class="form-group" style="margin-bottom:12px;">
            <textarea id="feedbackInput" class="form-input" placeholder="请输入您的反馈评价" rows="2"></textarea>
          </div>
          <div style="display:flex;gap:8px;justify-content:flex-end;">
            <button class="btn btn-outline" onclick="closeModal('orderDetailModal')">关闭</button>
            <button class="btn btn-success" onclick="submitFeedback()">提交反馈</button>
          </div>
        </div>
      `;
    } else {
      footerHtml = `<button class="btn btn-outline" onclick="closeModal('orderDetailModal')">关闭</button>`;
    }
    document.getElementById('detailModalFooter').innerHTML = footerHtml;

    openModal('orderDetailModal');
  } catch (err) {
    Toast.error('加载失败', err.message);
  }
}

// ========== 提交反馈 ==========
async function submitFeedback() {
  const feedbackInput = document.getElementById('feedbackInput');
  const feedback = feedbackInput ? feedbackInput.value.trim() : '';
  if (!feedback) {
    Toast.warning('提示', '请输入反馈内容');
    return;
  }

  try {
    await API.addFeedback(currentOrderId, feedback);
    Toast.success('反馈成功', '感谢您的反馈！');
    closeModal('orderDetailModal');
    if (currentPage === 'my-repairs') loadMyRepairs();
    if (currentPage === 'dashboard') loadDashboard();
  } catch (err) {
    Toast.error('提交失败', err.message);
  }
}

// ========== 取消工单 ==========
async function cancelOrder(id) {
  const confirmed = await Confirm.show({
    title: '取消报修工单',
    message: '确定要取消这个报修工单吗？取消后将无法恢复。',
    type: 'danger',
    confirmText: '确认取消',
  });

  if (!confirmed) return;

  try {
    await API.cancelRepair(id);
    Toast.success('操作成功', '工单已取消');
    loadMyRepairs();
  } catch (err) {
    Toast.error('操作失败', err.message);
  }
}

// ========== 处理工单 (管理员/维修员) ==========
async function openProcessModal(id) {
  currentOrderId = id;
  const isMaintainer = currentUser.role === 'maintainer';

  // 维修人员隐藏指派选项
  const assigneeField = document.getElementById('processAssignee').parentElement;
  assigneeField.style.display = isMaintainer ? 'none' : '';

  // 加载维修人员列表 (仅管理员)
  if (!isMaintainer) {
    try {
      if (maintainersList.length === 0) {
        const users = await API.getUsers('maintainer');
        maintainersList = users;
      }

      const select = document.getElementById('processAssignee');
      select.innerHTML = '<option value="">不指派</option>';
      maintainersList.forEach(u => {
        select.innerHTML += `<option value="${u.id}">${u.real_name} (${u.username})</option>`;
      });
    } catch (err) {
      // 非管理员可能无权获取用户列表
    }
  }

  // 重置表单
  document.getElementById('processStatus').value = '';
  document.getElementById('processRemark').value = '';
  if (!isMaintainer) document.getElementById('processAssignee').value = '';

  openModal('processOrderModal');
}

async function submitProcessOrder() {
  const status = document.getElementById('processStatus').value;
  const assignee = document.getElementById('processAssignee').value;
  const remark = document.getElementById('processRemark').value.trim();
  const isMaintainer = currentUser.role === 'maintainer';

  // 验证逻辑调整：维修人员不需要指派
  if (!status && (!isMaintainer && !assignee) && !remark) {
    Toast.warning('提示', '请至少填写一项更新内容');
    return;
  }

  const btn = document.getElementById('processOrderBtn');
  btn.classList.add('loading');
  btn.disabled = true;

  const data = {
    status: status || null,
    admin_remark: remark || null,
  };

  // 只有管理员提交指派
  if (!isMaintainer) {
    data.assigned_to = assignee ? parseInt(assignee) : null;
  }

  try {
    await API.updateRepair(currentOrderId, data);
    Toast.success('处理成功', '工单已更新');
    closeModal('processOrderModal');

    // 更改工单状态后及时刷新当前列表
    if (currentPage === 'all-repairs') loadAllRepairs();
    else if (currentPage === 'my-repairs') loadMyRepairs();
    else if (currentPage === 'dashboard') loadDashboard();
  } catch (err) {
    Toast.error('操作失败', err.message);
  } finally {
    btn.classList.remove('loading');
    btn.disabled = false;
  }
}

// ========== 提交报修 ==========
function initCreateRepairForm() {
  const form = document.getElementById('createRepairForm');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    // 验证
    let isValid = true;
    const title = document.getElementById('repairTitle');
    const category = document.getElementById('repairCategory');
    const location = document.getElementById('repairLocation');
    const desc = document.getElementById('repairDesc');

    // 清除错误
    [title, category, location, desc].forEach(el => el.classList.remove('error'));
    document.querySelectorAll('#createRepairForm .form-error').forEach(el => el.classList.remove('show'));

    if (!title.value.trim()) {
      title.classList.add('error');
      document.getElementById('repairTitleError').textContent = '请输入报修标题';
      document.getElementById('repairTitleError').classList.add('show');
      isValid = false;
    }
    if (!category.value) {
      category.classList.add('error');
      document.getElementById('repairCategoryError').textContent = '请选择报修类别';
      document.getElementById('repairCategoryError').classList.add('show');
      isValid = false;
    }
    if (!location.value.trim()) {
      location.classList.add('error');
      document.getElementById('repairLocationError').textContent = '请输入报修地点';
      document.getElementById('repairLocationError').classList.add('show');
      isValid = false;
    }
    if (!desc.value.trim() || desc.value.trim().length < 5) {
      desc.classList.add('error');
      document.getElementById('repairDescError').textContent = '请详细描述问题（至少5个字）';
      document.getElementById('repairDescError').classList.add('show');
      isValid = false;
    }

    if (!isValid) return;

    const btn = document.getElementById('submitRepairBtn');
    btn.classList.add('loading');
    btn.disabled = true;

    try {
      await API.createRepair({
        title: title.value.trim(),
        description: desc.value.trim(),
        category: category.value,
        location: location.value.trim(),
        urgency: document.getElementById('repairUrgency').value,
      });

      Toast.success('提交成功', '报修工单已提交，我们会尽快处理');
      form.reset();

      // 自动填充默认地点
      if (currentUser.dorm_building && currentUser.dorm_room) {
        document.getElementById('repairLocation').value = `${currentUser.dorm_building}${currentUser.dorm_room}室`;
      }

      setTimeout(() => switchPage('my-repairs'), 1000);
    } catch (err) {
      Toast.error('提交失败', err.message);
    } finally {
      btn.classList.remove('loading');
      btn.disabled = false;
    }
  });

  // 输入时清除错误
  document.querySelectorAll('#createRepairForm .form-input').forEach(input => {
    input.addEventListener('input', () => {
      input.classList.remove('error');
      const errorEl = document.getElementById(input.id + 'Error');
      if (errorEl) errorEl.classList.remove('show');
    });
  });
}

// ========== 用户管理 ==========
async function loadUsers() {
  const role = document.getElementById('userRoleFilter').value;
  const container = document.getElementById('usersBody');

  container.innerHTML = `
    <div style="padding: 40px 20px;">
      <div class="skeleton skeleton-text" style="width: 90%;"></div>
      <div class="skeleton skeleton-text" style="width: 70%;"></div>
    </div>
  `;

  try {
    const users = await API.getUsers(role || undefined);

    if (!users || users.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">👤</div>
          <div class="empty-state-text">暂无用户</div>
        </div>
      `;
      return;
    }

    container.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>用户名</th>
            <th>姓名</th>
            <th>角色</th>
            <th>宿舍</th>
            <th>联系电话</th>
            <th>注册时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          ${users.map(u => `
            <tr>
              <td>${u.id}</td>
              <td style="font-weight:500;">${escapeHtml(u.username)}</td>
              <td>${escapeHtml(u.real_name)}</td>
              <td><span class="badge badge-${u.role === 'admin' ? 'in-progress' : u.role === 'maintainer' ? 'assigned' : 'completed'}">${ROLE_MAP[u.role] || u.role}</span></td>
              <td>${u.dorm_building ? escapeHtml(u.dorm_building + (u.dorm_room || '')) : '-'}</td>
              <td>${u.phone || '-'}</td>
              <td style="font-size:0.8125rem;color:var(--gray-500);">${formatDate(u.created_at)}</td>
              <td>
                <div style="display:flex;gap:4px;">
                  <button class="btn btn-outline btn-sm" onclick="editUser(${u.id}, '${escapeHtml(u.username)}', '${escapeHtml(u.real_name)}', '${u.role}', '${escapeHtml(u.dorm_building || '')}', '${escapeHtml(u.dorm_room || '')}', '${escapeHtml(u.phone || '')}')">编辑</button>
                  ${u.id !== currentUser.id ? `<button class="btn btn-ghost btn-sm" style="color:var(--danger);" onclick="deleteUser(${u.id}, '${escapeHtml(u.username)}')">删除</button>` : ''}
                </div>
              </td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    `;
  } catch (err) {
    container.innerHTML = `<div class="empty-state"><div class="empty-state-text">加载失败: ${escapeHtml(err.message)}</div></div>`;
  }
}

// ========== 用户新增/编辑 ==========
function openUserModal(isEdit = false) {
  document.getElementById('userFormTitle').textContent = isEdit ? '编辑用户' : '新增用户';
  document.getElementById('editUserId').value = '';
  document.getElementById('userFormUsername').value = '';
  document.getElementById('userFormUsername').disabled = false;
  document.getElementById('userFormPassword').value = '';
  document.getElementById('userFormRealName').value = '';
  document.getElementById('userFormRole').value = 'student';
  document.getElementById('userFormDormBuilding').value = '';
  document.getElementById('userFormDormRoom').value = '';
  document.getElementById('userFormPhone').value = '';

  // 新增时密码必填
  document.getElementById('pwdRequired').style.display = isEdit ? 'none' : '';
  document.getElementById('userFormPassword').placeholder = isEdit ? '留空则不修改密码' : '请输入密码（6位以上）';

  openModal('userFormModal');
}

function editUser(id, username, realName, role, dormBuilding, dormRoom, phone) {
  openUserModal(true);
  document.getElementById('editUserId').value = id;
  document.getElementById('userFormUsername').value = username;
  document.getElementById('userFormUsername').disabled = true;
  document.getElementById('userFormRealName').value = realName;
  document.getElementById('userFormRole').value = role;
  document.getElementById('userFormDormBuilding').value = dormBuilding;
  document.getElementById('userFormDormRoom').value = dormRoom;
  document.getElementById('userFormPhone').value = phone;
}

async function submitUserForm() {
  const editId = document.getElementById('editUserId').value;
  const isEdit = !!editId;

  const username = document.getElementById('userFormUsername').value.trim();
  const password = document.getElementById('userFormPassword').value;
  const realName = document.getElementById('userFormRealName').value.trim();
  const role = document.getElementById('userFormRole').value;
  const dormBuilding = document.getElementById('userFormDormBuilding').value;
  const dormRoom = document.getElementById('userFormDormRoom').value.trim();
  const phone = document.getElementById('userFormPhone').value.trim();

  // 验证
  if (!isEdit && !username) {
    Toast.warning('提示', '请输入用户名');
    return;
  }
  if (!isEdit && (!password || password.length < 6)) {
    Toast.warning('提示', '密码至少6位');
    return;
  }
  if (!realName) {
    Toast.warning('提示', '请输入真实姓名');
    return;
  }

  const btn = document.getElementById('saveUserBtn');
  btn.classList.add('loading');
  btn.disabled = true;

  try {
    if (isEdit) {
      const data = {
        real_name: realName,
        role: role,
        dorm_building: dormBuilding || null,
        dorm_room: dormRoom || null,
        phone: phone || null,
      };
      if (password) data.password = password;
      await API.updateUser(editId, data);
      Toast.success('编辑成功', '用户信息已更新');
    } else {
      await API.createUser({
        username,
        password,
        real_name: realName,
        role,
        dorm_building: dormBuilding || null,
        dorm_room: dormRoom || null,
        phone: phone || null,
      });
      Toast.success('新增成功', `用户 ${username} 已创建`);
    }
    closeModal('userFormModal');
    loadUsers();
    // 刷新维修人员缓存
    maintainersList = [];
  } catch (err) {
    Toast.error(isEdit ? '编辑失败' : '新增失败', err.message);
  } finally {
    btn.classList.remove('loading');
    btn.disabled = false;
  }
}

async function deleteUser(id, username) {
  const confirmed = await Confirm.show({
    title: '删除用户',
    message: `确定要删除用户「${username}」吗？此操作不可撤销。`,
    type: 'danger',
    confirmText: '确认删除',
  });

  if (!confirmed) return;

  try {
    await API.deleteUser(id);
    Toast.success('删除成功', `用户 ${username} 已删除`);
    loadUsers();
    // 刷新维修人员缓存
    maintainersList = [];
  } catch (err) {
    Toast.error('删除失败', err.message);
  }
}

// ========== 个人设置 ==========
function loadProfile() {
  document.getElementById('profileUsername').value = currentUser.username;
  document.getElementById('profileRole').value = ROLE_MAP[currentUser.role] || currentUser.role;
  document.getElementById('profileRealName').value = currentUser.real_name || '';
  document.getElementById('profileDormBuilding').value = currentUser.dorm_building || '';
  document.getElementById('profileDormRoom').value = currentUser.dorm_room || '';
  document.getElementById('profilePhone').value = currentUser.phone || '';
}

function initProfileForm() {
  const form = document.getElementById('profileForm');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const btn = document.getElementById('saveProfileBtn');
    btn.classList.add('loading');
    btn.disabled = true;

    try {
      const data = {
        real_name: document.getElementById('profileRealName').value.trim(),
        dorm_building: document.getElementById('profileDormBuilding').value || null,
        dorm_room: document.getElementById('profileDormRoom').value.trim() || null,
        phone: document.getElementById('profilePhone').value.trim() || null,
      };

      currentUser = await API.updateMe(data);
      API.setUserInfo(currentUser);

      // 更新侧边栏信息
      document.getElementById('userName').textContent = currentUser.real_name;
      document.getElementById('userAvatar').textContent = currentUser.real_name.charAt(0);

      Toast.success('保存成功', '个人信息已更新');
    } catch (err) {
      Toast.error('保存失败', err.message);
    } finally {
      btn.classList.remove('loading');
      btn.disabled = false;
    }
  });
}

// ========== 退出登录 ==========
async function handleLogout() {
  const confirmed = await Confirm.show({
    title: '退出登录',
    message: '确定要退出当前账户吗？',
    type: 'warning',
    confirmText: '退出',
  });

  if (confirmed) {
    API.clearAuth();
    Toast.info('已退出', '正在返回登录页面...');
    setTimeout(() => {
      window.location.href = '/index.html';
    }, 800);
  }
}

// ========== 模态框 ==========
function openModal(id) {
  document.getElementById(id).classList.add('show');
  document.body.style.overflow = 'hidden';
}

function closeModal(id) {
  document.getElementById(id).classList.remove('show');
  document.body.style.overflow = '';
}

// 点击遮罩关闭
document.querySelectorAll('.modal-overlay').forEach(overlay => {
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) {
      overlay.classList.remove('show');
      document.body.style.overflow = '';
    }
  });
});

// ========== 工具函数 ==========
function escapeHtml(str) {
  if (!str) return '';
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function formatDate(dateStr) {
  if (!dateStr) return '-';
  try {
    const date = new Date(dateStr);
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    const h = String(date.getHours()).padStart(2, '0');
    const min = String(date.getMinutes()).padStart(2, '0');
    return `${y}-${m}-${d} ${h}:${min}`;
  } catch {
    return dateStr;
  }
}
