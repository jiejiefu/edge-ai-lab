const base = document.body.dataset.base;
const root = document.documentElement;

document.getElementById("theme").addEventListener("click", () => {
  const dark = root.dataset.theme
    ? root.dataset.theme === "dark"
    : matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dark ? "light" : "dark";
  try {
    localStorage.setItem("theme", root.dataset.theme);
  } catch (error) {}
});

const menu = document.getElementById("menu");
if (menu) menu.addEventListener("click", () => document.body.classList.toggle("menu-open"));

const side = document.querySelector(".side");
const current = side && side.querySelector("[aria-current]");
if (current) side.scrollTop = current.offsetTop - side.offsetTop - 120;

document.querySelectorAll(".copy").forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(button.nextElementSibling.textContent);
      button.textContent = "已複製";
    } catch (error) {
      button.textContent = "請手動選取";
    }
    setTimeout(() => (button.textContent = "複製"), 1500);
  });
});

if (window.katex) {
  document.querySelectorAll(".tex").forEach((node) => {
    katex.render(node.textContent, node, {
      displayMode: node.classList.contains("display"),
      throwOnError: false,
    });
  });
}

const filter = document.getElementById("filter");
if (filter) {
  filter.addEventListener("input", () => {
    const query = filter.value.trim().toLowerCase();
    document.querySelectorAll("div.unit, a.unit, tbody tr").forEach((node) => {
      node.hidden = !node.textContent.toLowerCase().includes(query);
    });
    document.querySelectorAll(".chapter").forEach((chapter) => {
      chapter.hidden = !chapter.querySelector(".unit:not([hidden])");
    });
  });
}

const search = document.getElementById("search");
if (search) {
  const results = document.getElementById("results");
  let units;
  search.addEventListener("input", async () => {
    units = units || (await (await fetch(base + "static/search.json")).json());
    const query = search.value.trim().toLowerCase();
    const found = query
      ? units.filter((u) => `${u.id} ${u.title} ${u.text}`.toLowerCase().includes(query)).slice(0, 8)
      : [];
    results.replaceChildren(
      ...found.map((u) => {
        const link = document.createElement("a");
        link.href = base + u.url;
        const picture = document.createElement(u.thumb ? "img" : "span");
        picture.className = u.thumb ? "thumb" : "thumb empty";
        if (u.thumb) {
          picture.src = base + u.thumb;
          picture.alt = "";
        } else {
          picture.textContent = u.id.replace(/\d+/g, "");
        }
        link.append(picture, `${u.id}　${u.title}`);
        return link;
      })
    );
    if (query && !found.length) results.textContent = "找不到符合的單元";
  });
}
