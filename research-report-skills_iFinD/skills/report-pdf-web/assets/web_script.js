(() => {
  const body = document.body;
  const menuButton = document.querySelector("[data-sidebar-toggle]");
  const searchInput = document.querySelector("[data-report-search]");
  const reportContent = document.querySelector(".report-content");
  const navLinks = [...document.querySelectorAll(".nav-link[data-section]")];

  document.querySelectorAll(".report-content table").forEach((table) => {
    if (!table.parentElement.classList.contains("table-wrap")) {
      const wrapper = document.createElement("div");
      wrapper.className = "table-wrap";
      table.parentNode.insertBefore(wrapper, table);
      wrapper.appendChild(table);
    }
  });

  menuButton?.addEventListener("click", () => body.classList.toggle("sidebar-open"));
  navLinks.forEach((link) => {
    link.addEventListener("click", () => body.classList.remove("sidebar-open"));
  });

  const setActive = (id) => {
    navLinks.forEach((link) => {
      link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
    });
  };

  const observed = navLinks
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) setActive(visible[0].target.id);
      },
      { rootMargin: "-74px 0px -70% 0px", threshold: [0, 0.05, 0.2] }
    );
    observed.forEach((section) => observer.observe(section));
  }

  searchInput?.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    const query = searchInput.value.trim();
    if (!query) return;
    window.find(query, false, false, true, false, true, false);
  });

  document.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      searchInput?.focus();
    }
  });

  document.querySelector("[data-print]")?.addEventListener("click", () => window.print());
  document.querySelector("[data-scroll-report]")?.addEventListener("click", () => {
    document.querySelector("#report")?.scrollIntoView({ behavior: "smooth" });
  });

  if (reportContent) {
    reportContent.querySelectorAll("h2").forEach((heading) => {
      heading.dataset.reportHeading = "true";
    });
  }
})();
