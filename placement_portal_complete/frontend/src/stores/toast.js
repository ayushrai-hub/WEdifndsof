import { defineStore } from "pinia";

export const useToastStore = defineStore("toast", {
  state: () => ({
    items: [],
  }),
  actions: {
    show(message, type = "success") {
      const id = crypto.randomUUID?.() || String(Date.now());
      this.items.push({ id, message, type });
      setTimeout(() => this.dismiss(id), 3000);
    },
    dismiss(id) {
      this.items = this.items.filter((t) => t.id !== id);
    },
  },
});
