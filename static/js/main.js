document.addEventListener("DOMContentLoaded", () => {
  initCatalog();
  initEstimate();
});

/* ================== Catalog ================== */
function initCatalog() {
  const modal = document.getElementById("roomModal");
  if (!modal) return;

  const images = document.getElementById("modalImages");

  document.querySelectorAll(".color-item").forEach((item) => {
    item.addEventListener("click", async () => {
      document.getElementById("modalCircle").style.background = item.dataset.hex;
      document.getElementById("modalTitle").textContent = item.dataset.name;
      document.getElementById("modalSub").textContent =
        item.dataset.ral + " | " + item.dataset.hex;
      images.innerHTML = "<p>" + t("loading") + "</p>";
      modal.classList.remove("hidden");

      const img = document.createElement("img");
      img.className = "room-single";
      img.alt = t("room_in_color") + " " + item.dataset.name;

      // Color-specific room image (e.g., colors/ral-1015.jpg)
      const slug = item.dataset.ral.toLowerCase().replace(/\s+/g, "-");
      img.src = window.IMAGES_BASE + "colors/" + slug + ".jpg";

      // Fallback to category image if no color-specific image exists
      img.onerror = async () => {
        img.onerror = null;
        try {
          const res = await fetch("/api/rooms/" + item.dataset.category);
          const paths = await res.json();
          if (paths.length) img.src = window.IMAGES_BASE + paths[0];
          else images.innerHTML = "<p>" + t("no_image") + "</p>";
        } catch (e) {
          images.innerHTML = "<p>" + t("img_error") + "</p>";
        }
      };
      img.onload = () => { images.innerHTML = ""; images.appendChild(img); };
    });
  });

  const close = () => modal.classList.add("hidden");
  document.getElementById("closeModal").addEventListener("click", close);
  modal.addEventListener("click", (e) => { if (e.target === modal) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
}

/* ================== Estimate Page ================== */
function initEstimate() {
  const form = document.getElementById("estimateForm");
  if (!form) return;

  const resultBox = document.getElementById("resultBox");
  const hint = document.getElementById("resultHint");
  const errorBox = document.getElementById("formError");
  const successBox = document.getElementById("successBox");
  const submitBtn = document.getElementById("submitBtn");

  const fmt = (n) => Number(n).toLocaleString("en-US", { maximumFractionDigits: 2 });
  const setText = (id, v) => { document.getElementById(id).textContent = fmt(v); };

  // Display hint using either a translation key or a server message
  function setHint(text, isKey) {
    hint.classList.remove("hidden");
    resultBox.classList.add("hidden");
    if (isKey) {
      hint.dataset.i18n = text;
      hint.textContent = t(text);
    } else {
      delete hint.dataset.i18n;
      hint.textContent = trMsg(text);
    }
  }

  // ---------- Build Room Row ----------
  function roomRow(withWalls, index) {
    const row = document.createElement("div");
    row.className = "room-row";
    let html =
      '<div class="room-row-head"><strong><span data-i18n="room">غرفة</span> <span class="rn">' +
      index + '</span></strong><button type="button" class="remove-room" title="x">✕</button></div>' +
      '<div class="form-row">' +
      '<label><span data-i18n="length_m">الطول (م)</span><input type="number" class="f-length" step="0.01" min="0.1"></label>' +
      '<label><span data-i18n="width_m">العرض (م)</span><input type="number" class="f-width" step="0.01" min="0.1"></label>';
    if (withWalls) {
      html +=
        '<label><span data-i18n="height_m">الارتفاع (م)</span><input type="number" class="f-height" step="0.01" min="0.1" value="3"></label>' +
        '<label><span data-i18n="doors">أبواب</span><input type="number" class="f-doors" min="0" value="1"></label>' +
        '<label><span data-i18n="windows">شبابيك</span><input type="number" class="f-windows" min="0" value="1"></label>';
    }
    html += "</div>";
    row.innerHTML = html;
    applyLang(row);
    return row;
  }

  function renumber(list) {
    list.querySelectorAll(".room-row").forEach((r, i) => {
      r.querySelector(".rn").textContent = i + 1;
    });
  }

  function addRoom(typeEl) {
    const list = typeEl.querySelector(".rooms-list");
    const withWalls = typeEl.dataset.walls === "1";
    list.appendChild(roomRow(withWalls, list.children.length + 1));
  }

  // ---------- Room Type Cards ----------
  document.querySelectorAll(".room-type").forEach((typeEl) => {
    const check = typeEl.querySelector(".type-check");
    const body = typeEl.querySelector(".room-type-body");
    const list = typeEl.querySelector(".rooms-list");

    check.addEventListener("change", () => {
      if (check.checked) {
        body.classList.remove("hidden");
        if (!list.children.length) addRoom(typeEl);
      } else {
        body.classList.add("hidden");
        list.innerHTML = "";
      }
      schedule();
    });

    typeEl.querySelector(".add-room").addEventListener("click", () => {
      addRoom(typeEl);
      schedule();
    });

    list.addEventListener("click", (e) => {
      if (!e.target.classList.contains("remove-room")) return;
      e.target.closest(".room-row").remove();
      if (!list.children.length) {
        check.checked = false;
        body.classList.add("hidden");
      } else {
        renumber(list);
      }
      schedule();
    });
  });

  // ---------- Collect Form Data ----------
  function collect() {
    const rooms = [];
    document.querySelectorAll(".room-type").forEach((typeEl) => {
      const type = typeEl.dataset.type;
      typeEl.querySelectorAll(".room-row").forEach((row) => {
        const num = (sel) => {
          const el = row.querySelector(sel);
          return el ? parseFloat(el.value) || 0 : 0;
        };
        rooms.push({
          type: type,
          length: num(".f-length"),
          width: num(".f-width"),
          height: num(".f-height"),
          doors: num(".f-doors"),
          windows: num(".f-windows"),
        });
      });
    });
    return {
      rooms: rooms,
      work_type: form.querySelector('input[name="work_type"]:checked').value,
      paint_type: form.querySelector('input[name="paint_type"]:checked').value,
    };
  }

  // ---------- Live Calculation ----------
  let timer = null;
  let lastRequest = 0;

  async function calculate() {
    const data = collect();
    if (!data.rooms.length) {
      setHint("hint_default", true);
      return;
    }
    const id = ++lastRequest;
    try {
      const res = await fetch("/api/calculate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const out = await res.json();
      if (id !== lastRequest) return;

      if (!res.ok) {
        out.error ? setHint(out.error, false) : setHint("check_data", true);
        return;
      }
      hint.classList.add("hidden");
      resultBox.classList.remove("hidden");
      setText("r_area", out.total_area);
      setText("r_putty", out.putty_cost);
      setText("r_sealer", out.sealer_cost);
      setText("r_paint", out.paint_cost);
      setText("r_extras", out.extras_cost);
      setText("r_material", out.material_cost);
      setText("r_labor", out.labor_cost);
      setText("r_total", out.total_cost);
    } catch (e) {
      setHint("server_down", true);
    }
  }

  function schedule() {
    successBox.classList.add("hidden");
    clearTimeout(timer);
    timer = setTimeout(calculate, 300);
  }

  form.addEventListener("input", schedule);
  form.addEventListener("change", schedule);

  // Recalculate on language switch to update translated messages
  document.addEventListener("langchange", () => {
    errorBox.classList.add("hidden");
    calculate();
  });

  // ---------- Submit Request ----------
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.classList.add("hidden");
    submitBtn.disabled = true;
    submitBtn.textContent = t("sending");

    const payload = collect();
    payload.customer_name = form.querySelector('[name="customer_name"]').value;
    payload.phone = form.querySelector('[name="phone"]').value;

    try {
      const res = await fetch("/api/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const out = await res.json();

      if (!res.ok) {
        errorBox.textContent = trMsg(out.error || t("generic_err"));
        errorBox.classList.remove("hidden");
        return;
      }
      document.getElementById("pdfLink").href = out.pdf_url;
      successBox.classList.remove("hidden");
      successBox.scrollIntoView({ behavior: "smooth", block: "center" });
    } catch (err) {
      errorBox.textContent = t("server_down");
      errorBox.classList.remove("hidden");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = t("submit");
    }
  });
}
