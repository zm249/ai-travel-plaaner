<template>
  <div id="app">
    <header>
      <h1>AI 旅行规划助手</h1>
      <div class="user-info" v-if="user">
        <span>欢迎，{{ user.username }}</span>
        <button @click="handleLogout" class="logout-btn">登出</button>
      </div>
      <nav v-if="user" class="nav-links">
        <router-link to="/">首页</router-link>
        <router-link to="/itineraries">我的行程</router-link>
      </nav>
    </header>
    <main>
      <router-view />
    </main>
  </div>
</template>

<script>
import { getUser, logout, isAuthenticated } from './utils/auth.js'

export default {
  name: 'App',
  data() {
    return {
      user: null
    };
  },
  mounted() {
    this.updateUserInfo();
    // 监听路由变化，更新用户信息
    this.$router.afterEach(() => {
      this.updateUserInfo();
    });
  },
  methods: {
    updateUserInfo() {
      if (isAuthenticated()) {
        this.user = getUser();
      } else {
        this.user = null;
      }
    },
    handleLogout() {
      logout();
      this.user = null;
      this.$router.push({ name: 'login' });
    }
  }
};
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
}

header {
  background-color: #42b983;
  color: white;
  padding: 1.5rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

header h1 {
  margin: 0 0 1rem 0;
  font-size: 1.8rem;
  text-align: center;
}

.user-info {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.logout-btn {
  padding: 0.5rem 1rem;
  background-color: rgba(255,255,255,0.2);
  color: white;
  border: 1px solid white;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.logout-btn:hover {
  background-color: rgba(255,255,255,0.3);
}

.nav-links {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin-top: 1rem;
}

.nav-links a {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.nav-links a:hover,
.nav-links a.router-link-active {
  background-color: rgba(255,255,255,0.2);
}

main {
  padding: 2rem 0;
  min-height: calc(100vh - 150px);
}
</style>
