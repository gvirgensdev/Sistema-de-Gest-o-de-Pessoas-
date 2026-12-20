
const menuToggle = document.getElementById("menuToggle");
const sidebar = document.getElementById("sidebar");
const menuOverlay = document.getElementById("menuOverlay");

if (menuToggle && sidebar && menuOverlay) {

    function alternarMenu(aberto) {

        sidebar.classList.toggle("open", aberto);
        menuOverlay.classList.toggle("active", aberto);

        menuToggle.setAttribute("aria-expanded", String(aberto));

    }

    menuToggle.addEventListener("click", function () {

        alternarMenu(!sidebar.classList.contains("open"));

    });

    menuOverlay.addEventListener("click", function () {

        alternarMenu(false);

    });

    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {

            alternarMenu(false);

        }

    });

    window.addEventListener("resize", function () {

        if (window.innerWidth > 768) {

            alternarMenu(false);

        }

    });

}
