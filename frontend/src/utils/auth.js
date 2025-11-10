/**
 * 认证工具函数
 * 用于管理用户 Token 和认证状态
 */

/**
 * 设置 Token
 */
export const setToken = (token) => {
  localStorage.setItem('token', token);
};

/**
 * 获取 Token
 */
export const getToken = () => {
  return localStorage.getItem('token');
};

/**
 * 删除 Token
 */
export const removeToken = () => {
  localStorage.removeItem('token');
};

/**
 * 设置用户信息
 */
export const setUser = (user) => {
  localStorage.setItem('user', JSON.stringify(user));
};

/**
 * 获取用户信息
 */
export const getUser = () => {
  const userStr = localStorage.getItem('user');
  if (userStr) {
    try {
      return JSON.parse(userStr);
    } catch (e) {
      return null;
    }
  }
  return null;
};

/**
 * 删除用户信息
 */
export const removeUser = () => {
  localStorage.removeItem('user');
};

/**
 * 检查是否已登录
 */
export const isAuthenticated = () => {
  return !!getToken();
};

/**
 * 登出
 */
export const logout = () => {
  removeToken();
  removeUser();
};

/**
 * 获取认证头
 */
export const getAuthHeaders = () => {
  const token = getToken();
  return token ? {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  } : {
    'Content-Type': 'application/json'
  };
};

