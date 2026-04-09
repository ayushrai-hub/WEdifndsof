import "./assets/styles/variables.css";
import "bootstrap/dist/css/bootstrap.min.css";

import { createPinia } from "pinia";
import { createApp } from "vue";

import App from "./App.vue";
import { getToken, apiGet } from "./lib/api";
import { getAdminToken, adminGet } from "./lib/adminApi";
import { router } from "./router";
import { hydrateSession, saveUserSession, saveAdminSession } from "./session";

hydrateSession();

const app = createApp(App);
const pinia = createPinia();
app.use(pinia);
app.use(router);
app.mount("#app");

(async () => {
  try {
    if (getToken()) {
      const me = await apiGet("/api/me");
      if (me?.ok && me?.data?.user) saveUserSession(me.data.user);
    }
    if (getAdminToken()) {
      const am = await adminGet("/api/admin/me");
      if (am?.ok && am?.data?.admin) saveAdminSession(am.data.admin);
    }
  } catch {
    /* offline / CORS — ignore */
  }
})();
