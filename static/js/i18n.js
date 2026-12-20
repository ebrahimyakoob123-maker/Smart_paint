(function () {
  var D = {
    ar: {
      nav_home: "الرئيسية", nav_catalog: "كتالوج الألوان", nav_estimate: "احسب التكلفة",
      footer: "Smart Paint © 2026 - تقدير تكلفة الدهانات واختيار الألوان",
      hero_title: "تقدير ذكي لتكلفة دهان شقتك",
      hero_text: "احسب كميات الخامات والعمالة بدقة بناءً على أبعاد الغرف ودرجات RAL، مع إمكانية تصدير عرض سعر منظم بصيغة PDF.",
      btn_start: "ابدأ حساب التكلفة", btn_ral: "استعراض ألوان RAL",
      f1_t: "حساب دقيق", f1_d: "تقدير للخامات والعمالة حسب المساحات الفعلية ومعدلات السوق.",
      f2_t: "كتالوج ألوان RAL", f2_d: "استعراض الدرجات الدافئة والباردة والمحايدة ومعاينتها على غرف نموذجية.",
      f3_t: "تقرير PDF", f3_d: "إصدار ملخص واضح للتكاليف والكميات جاهز للمراجعة أو المشاركة.",
      est_title: "حساب تكلفة دهان الشقة",
      step_work: "نوع الشغل", work_renov: "تجديد", work_plast: "تأسيس وتشطيب",
      per_sqm_labor: "جنيه/م² عمالة",
      step_tier: "فئة الخامات", tier_economic: "اقتصادي", tier_standard: "متوسط", tier_luxury: "عالي",
      step_rooms: "الغرف", rooms_hint: "حدد تفاصيل شقتك وادخل الأبعاد بالمتر.",
      room_bedroom: "غرف النوم", room_reception: "الريسبشن", room_bathroom: "الحمامات", room_kitchen: "المطبخ",
      add_bedroom: "+ إضافة غرفة", add_reception: "+ إضافة ريسبشن",
      add_bathroom: "+ إضافة حمام", add_kitchen: "+ إضافة مطبخ",
      step_contact: "بيانات التواصل", name: "الاسم", phone: "رقم الهاتف",
      ph_name: "اسمك", ph_phone: "01xxxxxxxxx",
      submit: "إرسال الطلب واستلام عرض السعر", sending: "جاري الإرسال...",
      result_title: "التقدير",
      hint_default: "علّم على غرفة وادخل أبعادها وهتظهر النتيجة هنا فوراً.",
      check_data: "تأكد من البيانات المدخلة",
      l_area: "إجمالي المساحة", l_putty: "المعجون", l_sealer: "السيلر", l_paint: "الدهان",
      l_extras: "سنفرة وتيب", l_material: "إجمالي الخامات", l_labor: "العمالة", l_total: "الإجمالي",
      sqm: "م²", egp: "جنيه",
      success_msg: "تم إرسال طلبك بنجاح. هنتواصل معاك قريباً لتأكيد الموعد.",
      pdf_btn: "📄 تحميل عرض السعر PDF",
      room: "غرفة", length_m: "الطول (م)", width_m: "العرض (م)", height_m: "الارتفاع (م)",
      doors: "أبواب", windows: "شبابيك",
      server_down: "تعذّر الاتصال بالسيرفر", generic_err: "حصل خطأ، حاول مرة تانية",
      catalog_title: "كتالوج الألوان",
      f_all: "الكل", f_warm: "دافئة", f_cool: "باردة", f_neutral: "محايدة",
      no_colors: "لا توجد ألوان في هذه الفئة.",
      modal_note: "صورة غرفة بألوان من نفس الفئة :",
      loading: "جاري التحميل...", no_image: "لا توجد صورة لهذه الفئة.",
      img_error: "حصل خطأ في تحميل الصورة.", room_in_color: "غرفة بلون"
    },
    en: {
      nav_home: "Home", nav_catalog: "Color Catalog", nav_estimate: "Estimate Cost",
      footer: "Smart Paint © 2026 - Paint cost estimation and color selection",
      hero_title: "Smart Paint Cost Estimation for Your Apartment",
      hero_text: "Calculate material quantities and labor accurately from room dimensions and RAL shades, and export a clean PDF quotation.",
      btn_start: "Start Cost Estimate", btn_ral: "Browse RAL Colors",
      f1_t: "Accurate Estimate", f1_d: "Materials and labor estimated from actual areas and market rates.",
      f2_t: "RAL Color Catalog", f2_d: "Browse warm, cool and neutral shades and preview them in sample rooms.",
      f3_t: "PDF Report", f3_d: "A clear summary of costs and quantities, ready to review or share.",
      est_title: "Apartment Painting Cost Estimate",
      step_work: "Type of Work", work_renov: "Renovation", work_plast: "New Plastering & Finishing",
      per_sqm_labor: "EGP/m² labor",
      step_tier: "Material Grade", tier_economic: "Economy", tier_standard: "Standard", tier_luxury: "Premium",
      step_rooms: "Rooms", rooms_hint: "Select your apartment details and enter dimensions in meters.",
      room_bedroom: "Bedrooms", room_reception: "Reception", room_bathroom: "Bathrooms", room_kitchen: "Kitchen",
      add_bedroom: "+ Add bedroom", add_reception: "+ Add reception",
      add_bathroom: "+ Add bathroom", add_kitchen: "+ Add kitchen",
      step_contact: "Contact Details", name: "Name", phone: "Phone number",
      ph_name: "Your name", ph_phone: "01xxxxxxxxx",
      submit: "Submit Request & Get Quotation", sending: "Sending...",
      result_title: "Estimate",
      hint_default: "Select a room and enter its dimensions to see the result instantly.",
      check_data: "Please check the entered data",
      l_area: "Total area", l_putty: "Putty", l_sealer: "Sealer", l_paint: "Paint",
      l_extras: "Sanding & tape", l_material: "Total materials", l_labor: "Labor", l_total: "Total",
      sqm: "m²", egp: "EGP",
      success_msg: "Your request was sent successfully. We will contact you soon to confirm the appointment.",
      pdf_btn: "📄 Download PDF Quotation",
      room: "Room", length_m: "Length (m)", width_m: "Width (m)", height_m: "Height (m)",
      doors: "Doors", windows: "Windows",
      server_down: "Could not reach the server", generic_err: "Something went wrong, please try again",
      catalog_title: "Color Catalog",
      f_all: "All", f_warm: "Warm", f_cool: "Cool", f_neutral: "Neutral",
      no_colors: "No colors in this category.",
      modal_note: "A room photo in the same color family (not necessarily the exact shade):",
      loading: "Loading...", no_image: "No image for this category.",
      img_error: "Error loading the image.", room_in_color: "Room in color"
    }
  };

  // Server error messages (Arabic) and their English translations
  var ERR = {
    "اختار غرفة واحدة على الأقل": "Select at least one room",
    "الاسم ورقم الهاتف مطلوبين": "Name and phone number are required",
    "رقم الهاتف غير صحيح": "Invalid phone number",
    "أبعاد الغرفة لازم تكون أكبر من صفر": "Room dimensions must be greater than zero",
    "ارتفاع الغرفة لازم يكون أكبر من صفر": "Room height must be greater than zero",
    "عدد الأبواب والشبابيك لا يمكن أن يكون سالباً": "Doors and windows cannot be negative",
    "مساحة الأبواب والشبابيك أكبر من مساحة الحيطان": "Doors and windows area exceeds the wall area",
    "برجاء إدخال أرقام صحيحة في كل الحقول": "Please enter valid numbers in all fields",
    "نوع الشغل غير صحيح": "Invalid type of work",
    "فئة الدهان غير صحيحة": "Invalid material grade",
    "عدد الغرف كبير جداً": "Too many rooms",
    "الاسم طويل جداً": "Name is too long",
    "بيانات غير صحيحة": "Invalid data"
  };

  function lang() {
    try { return localStorage.getItem("lang") === "en" ? "en" : "ar"; }
    catch (e) { return "ar"; }
  }

  window.t = function (key) {
    var d = D[lang()];
    return d[key] !== undefined ? d[key] : (D.ar[key] || key);
  };

  window.trMsg = function (msg) {
    return lang() === "en" && ERR[msg] ? ERR[msg] : msg;
  };

  window.applyLang = function (root) {
    root = root || document;
    root.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = window.t(el.dataset.i18n);
    });
    root.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      el.placeholder = window.t(el.dataset.i18nPh);
    });
  };

  function setPage() {
    var l = lang();
    document.documentElement.lang = l;
    document.documentElement.dir = l === "ar" ? "rtl" : "ltr";
    var btn = document.getElementById("langToggle");
    if (btn) btn.textContent = l === "ar" ? "EN" : "عربي";
    window.applyLang(document);
  }

  document.addEventListener("DOMContentLoaded", function () {
    setPage();
    var btn = document.getElementById("langToggle");
    if (btn) {
      btn.addEventListener("click", function () {
        try { localStorage.setItem("lang", lang() === "ar" ? "en" : "ar"); } catch (e) {}
        setPage();
        document.dispatchEvent(new Event("langchange"));
      });
    }
  });
})();
