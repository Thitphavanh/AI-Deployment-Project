// เปิด/ปิดเมนูบนมือถือ
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector("[data-menu-toggle]");
  const menu = document.getElementById("main-menu");
  if (!toggle || !menu) return;

  toggle.addEventListener("click", () => {
    const open = menu.classList.toggle("hidden") === false;
    menu.classList.toggle("flex", open);
    toggle.setAttribute("aria-expanded", String(open));
  });
});
